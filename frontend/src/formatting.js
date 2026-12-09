//One theme per radio, by id, so a radio keeps it when others are added or deleted. Same names as $themes in scss/variables/_colors.scss
export const RADIO_THEMES = ['theme-amber', 'theme-teal', 'theme-coral', 'theme-violet', 'theme-lime', 'theme-sky'];

export function getRadioTheme(radioId) {
    return RADIO_THEMES[(radioId - 1) % RADIO_THEMES.length];
}

//"3:07"; a dash when the duration is unknown, as for a live stream
export function formatDuration(seconds) {
    if (seconds === null) {
        return '–:––';
    }
    const wholeSeconds = Math.max(0, Math.floor(seconds));
    const minutes = Math.floor(wholeSeconds / 60);
    const restSeconds = wholeSeconds % 60;
    return minutes + ':' + String(restSeconds).padStart(2, '0');
}

//The API gives the elapsed time of when the radios were read; while the radio plays it goes on counting here
export function getElapsedTime(radio, now, fetchedAt) {
    if (radio.elapsed_time === null) {
        return null;
    }
    if (radio.state !== 'playing') {
        return radio.elapsed_time;
    } else {
        return radio.elapsed_time + (now - fetchedAt) / 1000;
    }
}

//A queue item without media_item (a stream, for example) only has its name
export function getQueueItemTitle(queueItem) {
    if (queueItem.media_item === null) {
        return queueItem.name;
    } else {
        return queueItem.media_item.name;
    }
}

export function getQueueItemArtists(queueItem) {
    if (queueItem.media_item === null) {
        return '';
    } else {
        return getTrackArtists(queueItem.media_item);
    }
}

export function getQueueItemAlbum(queueItem) {
    if (queueItem.media_item === null) {
        return '';
    } else {
        return getTrackAlbum(queueItem.media_item);
    }
}

export function getTrackArtists(track) {
    const names = [];
    for (const artist of track.artists) {
        names.push(artist.name);
    }
    return names.join(', ');
}

export function getTrackAlbum(track) {
    if (track.album === null) {
        return '';
    } else {
        return track.album.name;
    }
}

//"Google · Chromecast"; the player id when Music Assistant says neither
export function getSpeakerMeta(speaker) {
    const parts = [];
    if (speaker.manufacturer !== null) {
        parts.push(speaker.manufacturer);
    }
    if (speaker.model !== null) {
        parts.push(speaker.model);
    }
    if (parts.length === 0) {
        return speaker.id;
    } else {
        return parts.join(' · ');
    }
}

//A 422 brings the list of fields that fail: "name: String should have at least 1 character"
export function formatErrorDetail(detail) {
    if (!Array.isArray(detail)) {
        return String(detail);
    }
    const lines = [];
    for (const fieldError of detail) {
        const fieldPath = fieldError.loc.slice(1);
        lines.push(fieldPath.join('.') + ': ' + fieldError.msg);
    }
    return lines.join('\n');
}

//A speaker Music Assistant no longer has comes without a name
export function getSpeakerName(speaker) {
    if (speaker.name === null) {
        return speaker.id;
    } else {
        return speaker.name;
    }
}
