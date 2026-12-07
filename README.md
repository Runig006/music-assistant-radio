# radio

Paste a YouTube link (video, playlist or YouTube Music Mix) and Music Assistant
plays it on the house group. Phones can share links straight to it once the page
is installed (PWA share target).

- Mix lists come from `ytmusicapi` without an account; songs are downloaded with
  yt-dlp a few ahead of what is playing (`DOWNLOAD_AHEAD`) into `.partial` and
  renamed into the radio folder of the music-librarian inbox when finished.
- The librarian puts each song in the library (or `_Sin verificar`) and answers
  with a receipt in `.receipts/<video id>.json`. Radio then looks the song up in
  Navidrome (by MusicBrainz recording, or by title and duration when unverified)
  and Music Assistant plays it through its Navidrome provider.
- The speaker and queue controls call the Music Assistant API through `/api/ma`,
  limited to the commands listed in `MA_COMMANDS`.
- There is one flow for music: nothing is played from a temporary copy.

## Configuration

| Variable | Default |
|---|---|
| `MA_URL` | `http://192.168.1.96:8095` |
| `MA_TOKEN_FILE` | `/data/ma_token` (long-lived token of the `radio` user) |
| `MA_GROUP` | `Toda la casa` |
| `MA_PROVIDER` | `opensubsonic--JoA3Tfix` (Navidrome provider in Music Assistant) |
| `NAVIDROME_URL` | `http://navidrome:4533` |
| `NAVIDROME_AUTH_FILE` | `/data/navidrome_auth` (`user:password`, one line) |
| `INBOX_DIR` | `/inbox` (radio folder of the librarian inbox) |
| `IMPORT_TIMEOUT` | `900` |
| `NAVIDROME_TIMEOUT` | `180` |
| `TRACK_LIMIT` | `50` |
| `DOWNLOAD_AHEAD` | `3` |
| `POT_PROVIDER_URL` | empty (bgutil PO token provider) |

## Build

    docker build -t radio:latest /home/alex/projects/radio

## Credits

The headphones drawings and notes in `static/assets` and the motion in
`static/capri.js` come from CapriCore (https://github.com/CapriChooms/CapriCore),
`assets/default/capri-music-v1` and `apps/desktop/renderer/music-animation.mjs`,
GPL-3.0.
