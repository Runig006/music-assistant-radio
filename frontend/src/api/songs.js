import { callApi } from './client.js';

export function searchSongs(query) {
    return callApi('GET', '/api/songs?query=' + encodeURIComponent(query));
}
