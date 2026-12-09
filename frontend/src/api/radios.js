import { callApi } from './client.js';

export function getAllRadios() {
    return callApi('GET', '/api/radios');
}

export function createRadio() {
    //Without a name the API makes one up
    return callApi('POST', '/api/radios', {});
}

export function addLinkToRadio(radioId, url) {
    return callApi('POST', '/api/radios/' + radioId + '/links', { url: url });
}

export function requestRadioSongsPurge() {
    return callApi('POST', '/api/radio-songs/purge');
}

export function getRadioSongsPurgeStatus() {
    return callApi('GET', '/api/radio-songs/purge');
}

export function renameRadio(radioId, name) {
    return callApi('PATCH', '/api/radios/' + radioId, { name: name });
}

export function deleteRadio(radioId) {
    return callApi('DELETE', '/api/radios/' + radioId);
}

export function syncRadio(radioId) {
    return callApi('POST', '/api/radios/' + radioId + '/sync');
}

export function syncAllRadios() {
    return callApi('POST', '/api/radios/sync');
}

export function setRadioVolume(radioId, volumeLevel) {
    return callApi('POST', '/api/radios/' + radioId + '/volume', { volume_level: volumeLevel });
}

export function playMediaOnRadio(radioId, uri) {
    return callApi('POST', '/api/radios/' + radioId + '/play', { uri: uri });
}

export function playPauseRadio(radioId) {
    return callApi('POST', '/api/radios/' + radioId + '/play-pause');
}

export function playNextOnRadio(radioId) {
    return callApi('POST', '/api/radios/' + radioId + '/next');
}

export function playPreviousOnRadio(radioId) {
    return callApi('POST', '/api/radios/' + radioId + '/previous');
}

export function seekRadio(radioId, position) {
    return callApi('POST', '/api/radios/' + radioId + '/seek', { position: position });
}

export function setRadioShuffle(radioId, shuffleEnabled) {
    return callApi('POST', '/api/radios/' + radioId + '/shuffle', { shuffle_enabled: shuffleEnabled });
}

export function setRadioRepeat(radioId, repeatMode) {
    return callApi('POST', '/api/radios/' + radioId + '/repeat', { repeat_mode: repeatMode });
}

export function getRadioQueue(radioId, limit, offset) {
    return callApi('GET', '/api/radios/' + radioId + '/queue?limit=' + limit + '&offset=' + offset);
}

export function playRadioQueueIndex(radioId, index) {
    return callApi('POST', '/api/radios/' + radioId + '/queue/' + index + '/play');
}

export function deleteRadioQueueItem(radioId, queueItemId) {
    return callApi('DELETE', '/api/radios/' + radioId + '/queue/' + encodeURIComponent(queueItemId));
}
