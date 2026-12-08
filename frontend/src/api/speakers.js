import { callApi } from './client.js';

export function getRegisteredSpeakers() {
    return callApi('GET', '/api/speakers');
}

export function getMusicAssistantSpeakers() {
    return callApi('GET', '/api/speakers/all');
}

export function registerSpeaker(speakerId) {
    return callApi('POST', '/api/speakers/' + encodeURIComponent(speakerId));
}

export function unregisterSpeaker(speakerId) {
    return callApi('DELETE', '/api/speakers/' + encodeURIComponent(speakerId));
}

export function moveSpeakerToRadio(speakerId, radioId) {
    return callApi('PUT', '/api/speakers/' + encodeURIComponent(speakerId) + '/radio', { radio_id: radioId });
}

export function removeSpeakerFromRadio(speakerId) {
    return callApi('DELETE', '/api/speakers/' + encodeURIComponent(speakerId) + '/radio');
}

export function setSpeakerPower(speakerId, powered) {
    return callApi('POST', '/api/speakers/' + encodeURIComponent(speakerId) + '/power', { powered: powered });
}

export function setSpeakerVolume(speakerId, volumeLevel) {
    return callApi('POST', '/api/speakers/' + encodeURIComponent(speakerId) + '/volume', { volume_level: volumeLevel });
}
