import { defineStore } from 'pinia';
import { ref } from 'vue';
import { ApiError } from '../api/client.js';
import { useRadioStore } from './radios.js';
import { useSpeakerStore } from './speakers.js';

//Seconds before trying to connect again after the live connection drops; it doubles on every failed try
const RECONNECT_DELAY_SECONDS = 1;
const RECONNECT_MAX_DELAY_SECONDS = 30;

//The live connection with the API: it says what changed (Music Assistant moves on its own: a song ends, a
//speaker turns off) and the store reads that again. Nothing is read on a timer
export const useConnectionStore = defineStore('connection', function () {
    //Whether the live connection dropped and is not back yet; what is shown may be out of date meanwhile
    const isLost = ref(false);
    //The ApiError of the last read of everything; null while the API answers
    const refreshError = ref(null);
    //Goes up on every read of everything (on connecting), so a page with data of its own reads it too
    const refreshCount = ref(0);
    //Functions of the pages that keep data of their own (the queue, the purge), called with the topics that changed
    const topicListeners = new Set();
    let reconnectDelay = RECONNECT_DELAY_SECONDS;

    function connect() {
        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        const socket = new WebSocket(protocol + '//' + window.location.host + '/api/live');
        socket.addEventListener('open', handleOpen);
        socket.addEventListener('message', handleMessage);
        socket.addEventListener('close', handleClose);
    }

    function handleOpen() {
        isLost.value = false;
        reconnectDelay = RECONNECT_DELAY_SECONDS;
        //Whatever changed while there was no connection is unknown: everything is read again
        refreshAll();
    }

    function handleMessage(event) {
        const message = JSON.parse(event.data);
        if (message.type === 'changed') {
            refreshTopics(message.topics);
        }
    }

    function handleClose() {
        isLost.value = true;
        setTimeout(connect, reconnectDelay * 1000);
        reconnectDelay = Math.min(reconnectDelay * 2, RECONNECT_MAX_DELAY_SECONDS);
    }

    async function refreshAll() {
        const radios = useRadioStore();
        const speakers = useSpeakerStore();
        await runRefresh(Promise.all([radios.fetchRadios(), speakers.fetchRegisteredSpeakers()]));
        refreshCount.value += 1;
    }

    async function refreshTopics(topics) {
        const radios = useRadioStore();
        const speakers = useSpeakerStore();
        const reads = [];
        if (topics.includes('radios')) {
            reads.push(radios.fetchRadios());
        }
        if (topics.includes('speakers')) {
            reads.push(speakers.fetchRegisteredSpeakers());
        }
        topicListeners.forEach(function (listener) {
            reads.push(listener(topics));
        });
        await runRefresh(Promise.all(reads));
    }

    //A read started by the connection, not by a click: its error is kept for the banner instead of a toast
    async function runRefresh(reads) {
        try {
            await reads;
            refreshError.value = null;
        } catch (error) {
            if (!(error instanceof ApiError)) {
                throw error;
            }
            refreshError.value = error;
        }
    }

    //Returns the function that removes the listener, for the page to call when it goes
    function listenToTopics(listener) {
        topicListeners.add(listener);
        return function () {
            topicListeners.delete(listener);
        };
    }

    return {
        isLost,
        refreshError,
        refreshCount,
        connect,
        listenToTopics
    };
});
