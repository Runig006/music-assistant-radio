const $ = (selector) => document.querySelector(selector);
let groupName = '';
let group = null;
let queue = null;
let players = {};
let busy = false;
let lastCurrent = null;

async function ma(command, args = {}) {
  const resp = await fetch('api/ma', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ command, args }),
  });
  const body = await resp.json().catch(() => ({}));
  if (!resp.ok) throw new Error(body.detail || 'HTTP ' + resp.status);
  return body.result;
}

function showError(message) {
  const el = $('#error');
  el.textContent = message || '';
  el.hidden = !message;
}

async function act(command, args) {
  try {
    await ma(command, args);
    showError('');
    setTimeout(refresh, 300);
  } catch (err) {
    showError(err.message);
  }
}

function playerName(player) {
  return player ? player.display_name || player.name : '?';
}

function renderNow() {
  const item = queue && queue.current_item;
  const title = $('#now-title');
  title.textContent = '';
  if (!item) {
    title.textContent = 'Nada sonando';
  } else {
    const media = item.media_item || {};
    title.append(media.name || item.name);
    const artists = (media.artists || []).map((a) => a.name).join(', ');
    if (artists) {
      const span = document.createElement('span');
      span.className = 'artist';
      span.textContent = artists;
      title.append(span);
    }
  }
  const state = queue ? queue.state : 'idle';
  $('#playpause').textContent = state === 'playing' ? '⏸' : '▶';
  window.capriPlaying(state === 'playing');
}

function setSlider(input, value) {
  // never fight the finger that is moving the slider
  if (document.activeElement !== input && value !== null && value !== undefined) input.value = value;
}

function renderSpeakers() {
  const list = $('#speakers');
  const members = (group.static_group_members && group.static_group_members.length)
    ? group.static_group_members : group.group_members || [];
  $('#group-name').textContent = 'Altavoces · ' + playerName(group);
  setSlider($('#group-volume'), group.group_volume ?? group.volume_level);

  const seen = new Set();
  for (const id of members) {
    seen.add(id);
    const player = players[id];
    let li = list.querySelector('li[data-id="' + CSS.escape(id) + '"]');
    if (!li) {
      li = document.createElement('li');
      li.dataset.id = id;
      li.innerHTML = '<button type="button" class="toggle" aria-label="Encender o parar"></button>' +
        '<label class="volume"><span></span><input type="range" min="0" max="100"></label>' +
        '<span class="state"></span>';
      li.querySelector('.toggle').addEventListener('click', () => {
        const p = players[id];
        act('players/cmd/power', { player_id: id, powered: !(p && p.powered !== false) });
      });
      li.querySelector('input').addEventListener('change', (e) => {
        act('players/cmd/volume_set', { player_id: id, volume_level: Number(e.target.value) });
        e.target.blur();
      });
      list.append(li);
    }
    const available = player && player.available;
    const on = available && player.powered !== false;
    li.classList.toggle('off', !on);
    li.querySelector('.toggle').classList.toggle('on', !!on);
    li.querySelector('.toggle').disabled = !available;
    li.querySelector('span').textContent = playerName(player) || id;
    li.querySelector('.state').textContent = !player ? 'no existe' : !available ? 'apagado' : on ? '' : 'parado';
    setSlider(li.querySelector('input'), player && player.volume_level);
  }
  for (const li of list.querySelectorAll('li')) if (!seen.has(li.dataset.id)) li.remove();
  if (!members.length) list.innerHTML = '<li class="empty">El grupo no tiene altavoces</li>';
}

function trackLabel(track) {
  return (track.artist ? track.artist + ' — ' : '') + (track.title || track.id);
}

function addWaiting(list, track, className, note) {
  // songs the radio has not handed to Music Assistant yet: downloading, waiting or failed
  const li = document.createElement('li');
  li.className = className;
  const name = document.createElement('span');
  name.className = 'name';
  name.textContent = trackLabel(track);
  if (note) name.title = note;
  const state = document.createElement('span');
  state.className = 'tag';
  state.textContent = { downloading: 'bajando', waiting: 'en espera', failed: 'falló' }[className];
  li.append(name, state);
  list.append(li);
}

function renderQueue(items, offset, status) {
  const list = $('#queue');
  const scroll = list.scrollTop;
  list.innerHTML = '';
  const job = status && status.job;
  const pending = job ? job.pending || [] : [];
  const failed = job ? job.failed || [] : [];
  if (!items.length && !(job && job.current) && !pending.length && !failed.length) {
    list.innerHTML = '<li class="empty">La cola está vacía</li>';
    return;
  }
  const current = queue ? queue.current_index ?? -1 : -1;
  let currentLi = null;
  items.forEach((item, i) => {
    const index = offset + i;
    const li = document.createElement('li');
    if (index === current) { li.className = 'current'; currentLi = li; }
    else if (index < current) li.className = 'past';
    const name = document.createElement('span');
    name.className = 'name';
    const media = item.media_item || {};
    const artists = (media.artists || []).map((a) => a.name).join(', ');
    name.textContent = (artists ? artists + ' — ' : '') + (media.name || item.name);
    name.addEventListener('click', () => act('player_queues/play_index', { queue_id: queue.queue_id, index }));
    const remove = document.createElement('button');
    remove.type = 'button';
    remove.className = 'remove';
    remove.textContent = '×';
    remove.setAttribute('aria-label', 'Quitar de la cola');
    remove.addEventListener('click', () => act('player_queues/delete_item', { queue_id: queue.queue_id, item_id_or_index: item.queue_item_id }));
    li.append(name, remove);
    list.append(li);
  });
  if (job && job.running && job.current) addWaiting(list, job.current, 'downloading');
  if (job && job.running) pending.forEach((track) => addWaiting(list, track, 'waiting'));
  failed.forEach((track) => addWaiting(list, track, 'failed', track.error));
  list.scrollTop = scroll;
  // follow the song that is playing, inside the list, only when it changes
  if (currentLi && current !== lastCurrent) list.scrollTop = currentLi.offsetTop - 40;
  lastCurrent = current;
}

function renderJob(status) {
  const job = status && status.job;
  let text = '';
  if (job && job.running) {
    const current = job.current ? ' «' + (job.current.title || job.current.id) + '»' : '';
    text = 'Bajando' + current + ' · ' + job.done + ' puestas, ' + job.pending.length + ' en espera';
  } else if (job && job.error) {
    text = 'Se ha parado: ' + job.error;
  }
  if (job && job.failed && job.failed.length) text += (text ? ' · ' : '') + job.failed.length + ' han fallado';
  const purge = status && status.purge;
  if (purge && !purge.done) {
    text = 'Borrando las canciones de radio…';
  } else if (purge && purge.done && !(job && job.running)) {
    text = 'Borradas ' + (purge.trashed ?? '?') + ' canciones de radio' +
      (purge.kept ? ' · ' + purge.kept + ' se quedan (en tus listas o recién tocadas)' : '');
  }
  $('#purge').disabled = !!(purge && !purge.done);
  $('#job').textContent = text;
}

async function refresh() {
  if (busy) return;
  busy = true;
  try {
    const all = await ma('players/all');
    players = Object.fromEntries(all.map((p) => [p.player_id, p]));
    group = all.find((p) => p.name === groupName || p.display_name === groupName);
    if (!group) throw new Error('No encuentro el grupo «' + groupName + '» en Music Assistant');
    queue = await ma('player_queues/get', { queue_id: group.player_id });
    const offset = 0;
    const [items, status] = await Promise.all([
      ma('player_queues/items', { queue_id: group.player_id, limit: 1000, offset }),
      fetch('api/status').then((r) => r.json()),
    ]);
    renderNow();
    renderSpeakers();
    renderQueue(items || [], offset, status);
    renderJob(status);
    showError('');
  } catch (err) {
    showError(err.message);
  } finally {
    busy = false;
  }
}

$('#load').addEventListener('submit', async (e) => {
  e.preventDefault();
  const mode = document.querySelector('input[name=mode]:checked').value;
  const button = $('#go');
  button.disabled = true;
  $('#job').textContent = 'Leyendo el enlace…';
  try {
    const resp = await fetch('api/load', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ url: $('#url').value, mode }),
    });
    const body = await resp.json().catch(() => ({}));
    if (!resp.ok) throw new Error(body.detail || 'HTTP ' + resp.status);
    $('#job').textContent = body.tracks + ' canciones en camino';
    $('#url').value = '';
    showError('');
  } catch (err) {
    $('#job').textContent = '';
    showError(err.message);
  } finally {
    button.disabled = false;
  }
});

$('#purge').addEventListener('click', async () => {
  const sure = confirm('¿Borrar todas las canciones que ha traído la radio?\n\n' +
    'Se para la descarga, se vacía la cola y van a la papelera 30 días. ' +
    'Las que estén en tus listas de YouTube se quedan.');
  if (!sure) return;
  $('#purge').disabled = true;
  try {
    const resp = await fetch('api/purge', { method: 'POST' });
    const body = await resp.json().catch(() => ({}));
    if (!resp.ok) throw new Error(body.detail || 'HTTP ' + resp.status);
    showError('');
    setTimeout(refresh, 300);
  } catch (err) {
    $('#purge').disabled = false;
    showError(err.message);
  }
});

document.querySelectorAll('[data-cmd]').forEach((button) => {
  button.addEventListener('click', () => queue && act(button.dataset.cmd, { queue_id: queue.queue_id }));
});

$('#group-volume').addEventListener('change', (e) => {
  if (group) act('players/cmd/group_volume', { player_id: group.player_id, volume_level: Number(e.target.value) });
  e.target.blur();
});

(async () => {
  const shared = new URLSearchParams(location.search).get('url');
  if (shared) {
    $('#url').value = shared;
    history.replaceState(null, '', location.pathname);
  }
  if ('serviceWorker' in navigator) navigator.serviceWorker.register('sw.js').catch(() => {});
  groupName = (await fetch('api/config').then((r) => r.json())).group;
  refresh();
  setInterval(() => { if (!document.hidden) refresh(); }, 2000);
  document.addEventListener('visibilitychange', () => { if (!document.hidden) refresh(); });
})();
