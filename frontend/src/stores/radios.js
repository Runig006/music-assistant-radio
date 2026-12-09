import { defineStore } from 'pinia';
import { ref } from 'vue';
import * as radiosApi from '../api/radios.js';
import { useSpeakerStore } from './speakers.js';

//Every action asks the API and then reads the radios again: what Music Assistant does is the truth
export const useRadioStore = defineStore('radios', function () {
    const radios = ref([]);
    //When the list arrived: what plays has gone on since then
    const fetchedAt = ref(0);
    //Reads can overlap when changes come one after another: only the answer to the last one is kept
    let lastReadNumber = 0;

    async function fetchRadios() {
        lastReadNumber += 1;
        const readNumber = lastReadNumber;
        const list = await radiosApi.getAllRadios();
        if (readNumber !== lastReadNumber) {
            return;
        }
        radios.value = list;
        fetchedAt.value = Date.now();
    }

    //undefined when there is no such radio, for example one just deleted
    function findRadio(radioId) {
        return radios.value.find(function (radio) {
            return radio.id === radioId;
        });
    }

    async function createRadio() {
        await radiosApi.createRadio();
        await fetchRadios();
    }

    async function addLinkToRadio(radioId, url) {
        await radiosApi.addLinkToRadio(radioId, url);
        await fetchRadios();
    }

    //Every queue is empty after it, so the radios are read again
    async function requestRadioSongsPurge() {
        await radiosApi.requestRadioSongsPurge();
        await fetchRadios();
    }

    function getRadioSongsPurgeStatus() {
        return radiosApi.getRadioSongsPurgeStatus();
    }

    async function renameRadio(radioId, name) {
        await radiosApi.renameRadio(radioId, name);
        await fetchRadios();
    }

    async function deleteRadio(radioId) {
        const speakers = useSpeakerStore();
        await radiosApi.deleteRadio(radioId);
        //Its speakers stay, free
        await Promise.all([fetchRadios(), speakers.fetchRegisteredSpeakers()]);
    }

    async function syncRadio(radioId) {
        await radiosApi.syncRadio(radioId);
        await fetchRadios();
    }

    async function syncAllRadios() {
        const result = await radiosApi.syncAllRadios();
        await fetchRadios();
        return result.failed;
    }

    //Called many times while a slider moves: the live connection brings the new volume, nothing is read here
    async function setRadioVolume(radioId, volumeLevel) {
        await radiosApi.setRadioVolume(radioId, volumeLevel);
    }

    async function playMediaOnRadio(radioId, uri) {
        await radiosApi.playMediaOnRadio(radioId, uri);
        await fetchRadios();
    }

    async function playPauseRadio(radioId) {
        await radiosApi.playPauseRadio(radioId);
        await fetchRadios();
    }

    async function playNextOnRadio(radioId) {
        await radiosApi.playNextOnRadio(radioId);
        await fetchRadios();
    }

    async function playPreviousOnRadio(radioId) {
        await radiosApi.playPreviousOnRadio(radioId);
        await fetchRadios();
    }

    async function seekRadio(radioId, position) {
        await radiosApi.seekRadio(radioId, position);
        await fetchRadios();
    }

    async function setRadioShuffle(radioId, shuffleEnabled) {
        await radiosApi.setRadioShuffle(radioId, shuffleEnabled);
        await fetchRadios();
    }

    async function setRadioRepeat(radioId, repeatMode) {
        await radiosApi.setRadioRepeat(radioId, repeatMode);
        await fetchRadios();
    }

    return {
        radios,
        fetchedAt,
        fetchRadios,
        findRadio,
        createRadio,
        addLinkToRadio,
        requestRadioSongsPurge,
        getRadioSongsPurgeStatus,
        renameRadio,
        deleteRadio,
        syncRadio,
        syncAllRadios,
        setRadioVolume,
        playMediaOnRadio,
        playPauseRadio,
        playNextOnRadio,
        playPreviousOnRadio,
        seekRadio,
        setRadioShuffle,
        setRadioRepeat
    };
});
