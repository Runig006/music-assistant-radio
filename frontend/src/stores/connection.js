import { defineStore } from 'pinia';
import { ref } from 'vue';
import { ApiError } from '../api/client.js';
import { useRadioStore } from './radios.js';
import { useSpeakerStore } from './speakers.js';

//Also the wait before trying again while the API does not answer
export const REFRESH_INTERVAL_SECONDS = 5;

//Reads radios and speakers every few seconds: Music Assistant changes them on its own (a song ends, a speaker turns off)
export const useConnectionStore = defineStore('connection', function () {
    //The ApiError of the last refresh; null while the API answers
    const refreshError = ref(null);
    //Goes up on every refresh, so a page with data of its own (the queue) refreshes with the rest
    const refreshCount = ref(0);

    function startRefreshing() {
        refreshAll();
        setInterval(refreshAll, REFRESH_INTERVAL_SECONDS * 1000);
    }

    async function refreshAll() {
        const radios = useRadioStore();
        const speakers = useSpeakerStore();
        try {
            await Promise.all([radios.fetchRadios(), speakers.fetchRegisteredSpeakers()]);
            refreshError.value = null;
        } catch (error) {
            if (!(error instanceof ApiError)) {
                throw error;
            }
            refreshError.value = error;
        }
        refreshCount.value += 1;
    }

    return {
        refreshError,
        refreshCount,
        startRefreshing
    };
});
