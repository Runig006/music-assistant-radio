import { defineStore } from 'pinia';
import { computed, ref } from 'vue';
import * as speakersApi from '../api/speakers.js';
import { useRadioStore } from './radios.js';

export const useSpeakerStore = defineStore('speakers', function () {
    //The speakers the app can put in a radio, with the radio each one is in
    const registeredSpeakers = ref([]);
    //Every speaker Music Assistant has, registered or not, for the settings page
    const musicAssistantSpeakers = ref([]);

    const freeSpeakers = computed(function () {
        return registeredSpeakers.value.filter(function (speaker) {
            return speaker.radio_id === null;
        });
    });

    async function fetchRegisteredSpeakers() {
        const list = await speakersApi.getRegisteredSpeakers();
        registeredSpeakers.value = list;
    }

    async function fetchMusicAssistantSpeakers() {
        const list = await speakersApi.getMusicAssistantSpeakers();
        musicAssistantSpeakers.value = list;
    }

    function getRadioSpeakers(radioId) {
        return registeredSpeakers.value.filter(function (speaker) {
            return speaker.radio_id === radioId;
        });
    }

    //undefined when the speaker is not registered, for example one just unregistered
    function findSpeaker(speakerId) {
        return registeredSpeakers.value.find(function (speaker) {
            return speaker.id === speakerId;
        });
    }

    async function moveSpeakerToRadio(speakerId, radioId) {
        await speakersApi.moveSpeakerToRadio(speakerId, radioId);
        await refreshSpeakersAndRadios();
    }

    async function removeSpeakerFromRadio(speakerId) {
        await speakersApi.removeSpeakerFromRadio(speakerId);
        await refreshSpeakersAndRadios();
    }

    async function setSpeakerPower(speakerId, powered) {
        await speakersApi.setSpeakerPower(speakerId, powered);
        await fetchRegisteredSpeakers();
    }

    async function setSpeakerVolume(speakerId, volumeLevel) {
        await speakersApi.setSpeakerVolume(speakerId, volumeLevel);
        await fetchRegisteredSpeakers();
    }

    async function registerSpeaker(speakerId) {
        await speakersApi.registerSpeaker(speakerId);
        await Promise.all([fetchRegisteredSpeakers(), fetchMusicAssistantSpeakers()]);
    }

    async function unregisterSpeaker(speakerId) {
        const radios = useRadioStore();
        await speakersApi.unregisterSpeaker(speakerId);
        //It also leaves the radio it was in
        await Promise.all([fetchRegisteredSpeakers(), fetchMusicAssistantSpeakers(), radios.fetchRadios()]);
    }

    async function refreshSpeakersAndRadios() {
        //A radio that loses its last speaker pauses, and one that gets a speaker back resumes
        const radios = useRadioStore();
        await Promise.all([fetchRegisteredSpeakers(), radios.fetchRadios()]);
    }

    return {
        registeredSpeakers,
        musicAssistantSpeakers,
        freeSpeakers,
        fetchRegisteredSpeakers,
        fetchMusicAssistantSpeakers,
        getRadioSpeakers,
        findSpeaker,
        moveSpeakerToRadio,
        removeSpeakerFromRadio,
        setSpeakerPower,
        setSpeakerVolume,
        registerSpeaker,
        unregisterSpeaker
    };
});
