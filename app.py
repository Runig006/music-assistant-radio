"""Radio: paste a YouTube link and Music Assistant plays it on the house group.

The page talks to Music Assistant through /api/ma with a fixed list of commands.
The only logic here is turning a link into tracks and downloading them a few at a
time into the radio inbox. The librarian puts each song in the library and leaves
a receipt; once Navidrome has the song, Music Assistant plays it from there.
"""
import asyncio
import contextlib
import hashlib
import json
import logging
import os
import re
import secrets
import time
import unicodedata
import uuid
from pathlib import Path
from urllib.parse import quote

import httpx
import yt_dlp
from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from ytmusicapi import YTMusic

MA_URL = os.environ.get('MA_URL', 'http://192.168.1.96:8095').rstrip('/')
MA_TOKEN_FILE = Path(os.environ.get('MA_TOKEN_FILE', '/data/ma_token'))
MA_GROUP = os.environ.get('MA_GROUP', 'Toda la casa')
# Music Assistant plays the songs through its Navidrome provider
MA_PROVIDER = os.environ.get('MA_PROVIDER', 'opensubsonic--JoA3Tfix')
NAVIDROME_URL = os.environ.get('NAVIDROME_URL', 'http://navidrome:4533').rstrip('/')
NAVIDROME_AUTH_FILE = Path(os.environ.get('NAVIDROME_AUTH_FILE', '/data/navidrome_auth'))
# The radio folder of the librarian inbox: downloads are built in .partial and renamed in when finished
INBOX_DIR = Path(os.environ.get('INBOX_DIR', '/inbox'))
PARTIAL_DIR = INBOX_DIR / '.partial'
RECEIPTS_DIR = INBOX_DIR / '.receipts'
# Requests for the librarian to take every radio song out of the library, answered with a .done file
REQUESTS_DIR = INBOX_DIR / '.requests'
IMPORT_TIMEOUT = int(os.environ.get('IMPORT_TIMEOUT', '900'))
NAVIDROME_TIMEOUT = int(os.environ.get('NAVIDROME_TIMEOUT', '180'))
TRACK_LIMIT = int(os.environ.get('TRACK_LIMIT', '50'))
DOWNLOAD_AHEAD = int(os.environ.get('DOWNLOAD_AHEAD', '3'))
POT_PROVIDER_URL = os.environ.get('POT_PROVIDER_URL', '')
STATIC_DIR = Path(__file__).parent / 'static'

# Music Assistant commands the page may send through /api/ma, nothing else
MA_COMMANDS = {
    'players/all',
    'players/get',
    'players/cmd/volume_set',
    'players/cmd/volume_mute',
    'players/cmd/power',
    'players/cmd/group_volume',
    'player_queues/get',
    'player_queues/items',
    'player_queues/play_pause',
    'player_queues/next',
    'player_queues/previous',
    'player_queues/play_index',
    'player_queues/delete_item',
    'player_queues/move_item',
    'player_queues/clear',
    'player_queues/stop',
    'player_queues/seek',
}

VIDEO_RE = re.compile(r'(?:[?&]v=|youtu\.be/|/shorts/|/live/)([A-Za-z0-9_-]{11})')
LIST_RE = re.compile(r'[?&]list=([A-Za-z0-9_-]+)')
URL_RE = re.compile(r'https?://\S+')
BAD_NAME_RE = re.compile(r'[\\/:*?"<>|\x00-\x1f]')

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
log = logging.getLogger('radio')
# httpx logs every request URL at INFO, and the Navidrome ones carry the login token and salt
logging.getLogger('httpx').setLevel(logging.WARNING)


class MAError(Exception):
    pass


async def ma(command, **args):
    try:
        token = MA_TOKEN_FILE.read_text().strip()
    except FileNotFoundError:
        raise MAError('Falta el token de Music Assistant en {}'.format(MA_TOKEN_FILE)) from None
    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.post(
            MA_URL + '/api',
            headers={'Authorization': 'Bearer ' + token},
            json={'command': command, 'args': args, 'message_id': uuid.uuid4().hex},
        )
    if resp.status_code != 200:
        raise MAError('{}: HTTP {} {}'.format(command, resp.status_code, resp.text[:300]))
    return resp.json() if resp.content else None


class NavidromeError(Exception):
    pass


async def navidrome(method, **params):
    try:
        user, _, password = NAVIDROME_AUTH_FILE.read_text().strip().partition(':')
    except FileNotFoundError:
        raise NavidromeError('Faltan el usuario y la contraseña de Navidrome en {}'.format(NAVIDROME_AUTH_FILE)) from None
    salt = secrets.token_hex(6)
    params.update(u=user, t=hashlib.md5((password + salt).encode()).hexdigest(), s=salt, v='1.16.1', c='radio', f='json')
    async with httpx.AsyncClient(timeout=20) as client:
        resp = await client.get(NAVIDROME_URL + '/rest/' + method, params=params)
    if resp.status_code != 200:
        raise NavidromeError('{}: HTTP {} {}'.format(method, resp.status_code, resp.text[:300]))
    answer = resp.json().get('subsonic-response', {})
    if answer.get('status') != 'ok':
        raise NavidromeError('{}: {}'.format(method, answer.get('error', {}).get('message', answer)))
    return answer


async def find_group():
    for player in await ma('players/all'):
        if MA_GROUP in (player.get('name'), player.get('display_name')):
            return player
    raise MAError('No encuentro el grupo «{}» en Music Assistant'.format(MA_GROUP))


def resolve(url):
    """Turn a YouTube link into a list of tracks: a Mix, a playlist or one video."""
    url = url.strip()
    list_match, video_match = LIST_RE.search(url), VIDEO_RE.search(url)
    list_id = list_match.group(1) if list_match else None
    video_id = video_match.group(1) if video_match else None

    if list_id and list_id.startswith('RD'):
        # A Mix: yt-dlp would give the video Mix of www.youtube, ytmusicapi gives the YouTube Music one
        seed = video_id or (list_id[6:] if list_id.startswith('RDAMVM') else list_id[2:])[:11]
        watch = YTMusic(language='es', location='ES').get_watch_playlist(
            videoId=seed, playlistId=list_id, limit=TRACK_LIMIT)
        tracks = [{
            'id': t['videoId'],
            'title': t.get('title'),
            'artist': ', '.join(a['name'] for a in t.get('artists') or []),
        } for t in watch.get('tracks', []) if t.get('videoId')]
    elif list_id:
        options = {'quiet': True, 'no_warnings': True, 'extract_flat': True, 'playlistend': TRACK_LIMIT * 2}
        with yt_dlp.YoutubeDL(options) as ydl:
            info = ydl.extract_info('https://www.youtube.com/playlist?list=' + list_id, download=False)
        tracks = [{'id': e['id'], 'title': e.get('title'), 'artist': None}
                  for e in info.get('entries') or [] if e and e.get('id')]
    elif video_id:
        tracks = [{'id': video_id, 'title': None, 'artist': None}]
    else:
        raise ValueError('No reconozco el enlace: tiene que ser un vídeo, una lista o una Mix de YouTube')

    seen, unique = set(), []
    for track in tracks:
        if track['id'] not in seen:
            seen.add(track['id'])
            unique.append(track)
    return unique[:TRACK_LIMIT]


def ydl_options():
    options = {
        'format': 'bestaudio/best',
        'outtmpl': str(PARTIAL_DIR / '%(id)s.%(ext)s'),
        'quiet': True,
        'no_warnings': True,
        'noplaylist': True,
        'writethumbnail': True,
        'postprocessors': [
            {'key': 'FFmpegExtractAudio', 'preferredcodec': 'mp3'},
            {'key': 'FFmpegMetadata', 'add_metadata': True},
            {'key': 'EmbedThumbnail'},
        ],
    }
    if POT_PROVIDER_URL:
        options['extractor_args'] = {'youtubepot-bgutilhttp': {'base_url': [POT_PROVIDER_URL]}}
    return options


def normalize(text):
    text = unicodedata.normalize('NFKD', text or '').casefold()
    return ''.join(char for char in text if char.isalnum())


def remove_partials(video):
    for path in PARTIAL_DIR.glob(glob_escape(video) + '.*'):
        path.unlink(missing_ok=True)


def glob_escape(text):
    return re.sub(r'([*?\[])', r'[\1]', text)


def download(track):
    """Download into .partial and rename the finished mp3 into the inbox. Returns what Navidrome will show."""
    from mutagen.easyid3 import EasyID3
    from mutagen.mp3 import MP3
    PARTIAL_DIR.mkdir(parents=True, exist_ok=True)
    RECEIPTS_DIR.mkdir(parents=True, exist_ok=True)
    partial = PARTIAL_DIR / '{}.mp3'.format(track['id'])
    try:
        with yt_dlp.YoutubeDL(ydl_options()) as ydl:
            ydl.download(['https://www.youtube.com/watch?v=' + track['id']])
        if not partial.exists():
            raise RuntimeError('yt-dlp no ha dejado ' + partial.name)
        tags = EasyID3(partial)
        if track.get('title') and track.get('artist'):
            # YouTube Music names are cleaner than the video title
            tags['title'] = track['title']
            tags['artist'] = track['artist']
            tags.save()
        title = (tags.get('title') or [track['id']])[0]
        artist = (tags.get('artist') or [''])[0]
        duration = MP3(partial).info.length
        # A receipt left by an earlier play of this video must not answer for this one
        (RECEIPTS_DIR / '{}.json'.format(track['id'])).unlink(missing_ok=True)
        name = BAD_NAME_RE.sub('_', '{} - {}'.format(artist, title) if artist else title).strip(' .')[:120] or track['id']
        target, number = INBOX_DIR / '{}.mp3'.format(name), 2
        while target.exists():
            target = INBOX_DIR / '{} ({}).mp3'.format(name, number)
            number += 1
        os.replace(partial, target)
    finally:
        remove_partials(track['id'])
    log.info('Handed to the librarian: %s', target.name)
    return {'title': title, 'artist': artist, 'duration': duration}


async def wait_receipt(video):
    path = RECEIPTS_DIR / '{}.json'.format(video)
    deadline = time.time() + IMPORT_TIMEOUT
    while not path.exists():
        if time.time() > deadline:
            raise RuntimeError('El bibliotecario no ha contestado en {} s'.format(IMPORT_TIMEOUT))
        await asyncio.sleep(2)
    receipt = json.loads(path.read_text())
    path.unlink(missing_ok=True)
    return receipt


async def find_song(receipt, song):
    """Navidrome id of the imported song: by MusicBrainz recording when the librarian identified it, else by
    title and duration (unverified files keep the tags written here)."""
    deadline = time.time() + NAVIDROME_TIMEOUT
    # The librarian may rename the song (nightcore, unverified), so its title wins over the downloaded one
    title = receipt.get('title') or song['title']
    while True:
        if receipt.get('mbid'):
            answer = await navidrome('search3', query=receipt['mbid'], songCount=5, albumCount=0, artistCount=0)
            found = answer.get('searchResult3', {}).get('song', [])
        else:
            answer = await navidrome('search3', query=title, songCount=20, albumCount=0, artistCount=0)
            found = [item for item in answer.get('searchResult3', {}).get('song', [])
                     if normalize(item.get('title')) == normalize(title)
                     and abs(item.get('duration', 0) - song['duration']) <= 2]
        if found:
            return found[0]['id']
        if time.time() > deadline:
            raise RuntimeError('Navidrome no tiene todavía {}'.format(receipt.get('path')))
        await asyncio.sleep(3)


async def prepare(track):
    song = await asyncio.to_thread(download, track)
    receipt = await wait_receipt(track['id'])
    if receipt.get('status') == 'review':
        raise RuntimeError('El bibliotecario lo ha mandado a revisar')
    return await find_song(receipt, song)


class Job:
    def __init__(self, queue_id, tracks, mode):
        self.queue_id = queue_id
        self.pending = list(tracks)
        self.mode = mode
        self.started = False
        self.done = 0
        self.failed = []
        self.current = None
        self.error = None


job = None
job_task = None
purge_id = None


async def queue_needs_more(queue_id):
    queue = await ma('player_queues/get', queue_id=queue_id)
    if not queue:
        return True
    current = queue.get('current_index')
    current = -1 if current is None else current
    return queue.get('items', 0) - current - 1 < DOWNLOAD_AHEAD


async def run_job(current_job):
    try:
        while current_job.pending:
            if current_job.started:
                # download only a few songs ahead of what is playing
                while not await queue_needs_more(current_job.queue_id):
                    await asyncio.sleep(5)
            track = current_job.pending.pop(0)
            current_job.current = track
            try:
                song_id = await prepare(track)
            except Exception as err:
                log.warning('%s failed: %s', track['id'], err)
                current_job.failed.append({'id': track['id'], 'title': track.get('title'), 'error': str(err)[:300]})
                continue
            option = 'add' if current_job.started else current_job.mode
            await ma('player_queues/play_media', queue_id=current_job.queue_id,
                     media=['{}://track/{}'.format(MA_PROVIDER, song_id)], option=option)
            current_job.started = True
            current_job.done += 1
    except asyncio.CancelledError:
        raise
    except Exception as err:
        log.exception('Job failed')
        current_job.error = str(err)
    finally:
        current_job.current = None


@contextlib.asynccontextmanager
async def lifespan(_app):
    # Leftovers of a previous run: half downloads, and receipts nobody waited for
    PARTIAL_DIR.mkdir(parents=True, exist_ok=True)
    RECEIPTS_DIR.mkdir(parents=True, exist_ok=True)
    for path in PARTIAL_DIR.iterdir():
        path.unlink(missing_ok=True)
    for path in RECEIPTS_DIR.glob('*.json'):
        path.unlink(missing_ok=True)
    yield


app = FastAPI(lifespan=lifespan)


class LoadRequest(BaseModel):
    url: str
    mode: str = 'replace'


class MARequest(BaseModel):
    command: str
    args: dict = {}


@app.get('/api/config')
async def config():
    return {'group': MA_GROUP}


@app.post('/api/load')
async def load(req: LoadRequest):
    global job, job_task
    if req.mode not in ('replace', 'add'):
        raise HTTPException(400, 'mode tiene que ser replace o add')
    try:
        group = await find_group()
        tracks = await asyncio.to_thread(resolve, req.url)
    except MAError as err:
        raise HTTPException(503, str(err)) from None
    except ValueError as err:
        raise HTTPException(400, str(err)) from None
    except Exception as err:
        raise HTTPException(502, 'No he podido leer el enlace: {}'.format(err)) from None
    if not tracks:
        raise HTTPException(404, 'El enlace no tiene canciones')

    running = job_task is not None and not job_task.done()
    if req.mode == 'add' and running:
        known = {t['id'] for t in job.pending}
        job.pending.extend(t for t in tracks if t['id'] not in known)
    else:
        if running:
            job_task.cancel()
        job = Job(group['player_id'], tracks, req.mode)
        job_task = asyncio.create_task(run_job(job))
    return {'tracks': len(tracks)}


def purge_status():
    if purge_id is None:
        return None
    done = REQUESTS_DIR / '{}.done'.format(purge_id)
    if not done.exists():
        return {'done': False}
    with contextlib.suppress(ValueError, OSError):
        return dict(json.loads(done.read_text()), done=True)
    return {'done': True}


@app.get('/api/status')
async def status():
    if job is None:
        return {'job': None, 'purge': purge_status()}
    return {'job': {
        'running': job_task is not None and not job_task.done(),
        'pending': job.pending,
        'done': job.done,
        'failed': job.failed,
        'current': job.current,
        'error': job.error,
    }, 'purge': purge_status()}


@app.post('/api/purge')
async def purge():
    # Stop downloading, empty the group queue (its songs are about to go) and ask the librarian to trash every
    # song the radio brought. Songs in a playlist stay; the librarian decides that, it sees the library
    global job, job_task, purge_id
    if job_task is not None and not job_task.done():
        job_task.cancel()
    job = None
    try:
        group = await find_group()
        await ma('player_queues/clear', queue_id=group['player_id'])
    except MAError as err:
        raise HTTPException(503, str(err)) from None
    REQUESTS_DIR.mkdir(parents=True, exist_ok=True)
    for old in REQUESTS_DIR.glob('*.done'):
        old.unlink(missing_ok=True)
    purge_id = uuid.uuid4().hex
    partial = REQUESTS_DIR / '.{}.tmp'.format(purge_id)
    partial.write_text(json.dumps({'requested': time.time()}))
    os.replace(partial, REQUESTS_DIR / '{}.json'.format(purge_id))
    log.info('Asked the librarian to remove the radio songs (%s)', purge_id)
    return {'id': purge_id}


@app.post('/api/ma')
async def ma_proxy(req: MARequest):
    if req.command not in MA_COMMANDS:
        raise HTTPException(403, '{} no está permitido'.format(req.command))
    try:
        return {'result': await ma(req.command, **req.args)}
    except MAError as err:
        raise HTTPException(502, str(err)) from None


@app.get('/share')
async def share(url: str = '', text: str = '', title: str = ''):
    # PWA share target: Android sends the link in url or inside text
    found = next((m.group(0) for m in map(URL_RE.search, (url, text, title)) if m), '')
    return RedirectResponse('/?url=' + quote(found, safe='') if found else '/', status_code=303)


app.mount('/', StaticFiles(directory=STATIC_DIR, html=True), name='static')
