<template>
    <div class="song-search">
        <label for="song-search" class="song-search__label">{{ t('songSearch.label') }}</label>
        <div class="song-search__field">
            <AppIcon name="search" :size="18" />
            <input
                id="song-search"
                v-model="query"
                class="song-search__input"
                type="search"
                :placeholder="t('songSearch.placeholder')"
                maxlength="200"
                @input="scheduleSearch"
            >
        </div>
        <p class="song-search__hint">{{ t('songSearch.hint') }}</p>
        <div v-if="searchedQuery !== ''" class="song-search__results">
            <button
                v-for="track in tracks"
                :key="track.uri"
                type="button"
                class="song-search__result"
                :aria-label="t('songSearch.play', { name: track.name })"
                @click="playTrack(track)"
            >
                <span class="song-search__play">
                    <AppIcon name="play" :size="14" />
                </span>
                <span class="song-search__text">
                    <span class="song-search__name">{{ track.name }}</span>
                    <span class="song-search__subtitle">{{ getTrackSubtitle(track) }}</span>
                </span>
                <span class="song-search__duration mono">{{ formatDuration(track.duration) }}</span>
            </button>
            <p v-if="tracks.length === 0" class="song-search__none">{{ t('songSearch.noResults') }}</p>
        </div>
    </div>
</template>

<script setup>
import { computed, ref } from 'vue';
import { useI18n } from 'vue-i18n';
import { searchSongs } from '../api/songs.js';
import { handleAppError } from '../errors.js';
import { formatDuration, getTrackAlbum, getTrackArtists } from '../formatting.js';
import { useQueueStore } from '../stores/queue.js';
import AppIcon from './AppIcon.vue';

//Fewer characters find too much; the API refuses them too
const MIN_QUERY_LENGTH = 2;
//The search leaves when the typing stops this long
const SEARCH_DELAY_MS = 300;

const queue = useQueueStore();
const { t } = useI18n();
const query = ref('');
const tracks = ref([]);
//The query the shown tracks belong to; empty while nothing has been searched
const searchedQuery = ref('');
let searchTimer = 0;

const trimmedQuery = computed(function () {
    return query.value.trim();
});

function scheduleSearch() {
    clearTimeout(searchTimer);
    if (trimmedQuery.value.length < MIN_QUERY_LENGTH) {
        tracks.value = [];
        searchedQuery.value = '';
        return;
    }
    searchTimer = setTimeout(searchTypedQuery, SEARCH_DELAY_MS);
}

async function searchTypedQuery() {
    const typedQuery = trimmedQuery.value;
    //Started by a timer, not by a click: Vue does not catch what fails here
    try {
        const foundTracks = await searchSongs(typedQuery);
        //Something else was typed while this one was searched: the newer search shows its own
        if (typedQuery !== trimmedQuery.value) {
            return;
        }
        tracks.value = foundTracks;
        searchedQuery.value = typedQuery;
    } catch (error) {
        handleAppError(error);
    }
}

async function playTrack(track) {
    await queue.playSong(track.uri);
    query.value = '';
    tracks.value = [];
    searchedQuery.value = '';
}

function getTrackSubtitle(track) {
    const parts = [];
    const artists = getTrackArtists(track);
    const album = getTrackAlbum(track);
    if (artists !== '') {
        parts.push(artists);
    }
    if (album !== '') {
        parts.push(album);
    }
    return parts.join(' · ');
}
</script>
