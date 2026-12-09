import { defineStore } from 'pinia';
import { ref } from 'vue';
import * as radiosApi from '../api/radios.js';
import { useRadioStore } from './radios.js';

export const QUEUE_PAGE_SIZE = 8;

//The page of the queue the detail page shows; only that page is read, a queue can be long
export const useQueueStore = defineStore('queue', function () {
    const radioId = ref(null);
    const page = ref(0);
    const items = ref([]);
    const totalItems = ref(0);
    const currentIndex = ref(null);
    let lastReadNumber = 0;

    async function openRadioQueue(newRadioId) {
        radioId.value = newRadioId;
        page.value = 0;
        items.value = [];
        totalItems.value = 0;
        currentIndex.value = null;
        await fetchQueuePage();
    }

    async function fetchQueuePage() {
        lastReadNumber += 1;
        const readNumber = lastReadNumber;
        const result = await radiosApi.getRadioQueue(radioId.value, QUEUE_PAGE_SIZE, page.value * QUEUE_PAGE_SIZE);
        //Reads can overlap when changes come one after another: only the answer to the last one is kept
        if (readNumber !== lastReadNumber) {
            return;
        }
        const lastPage = Math.max(0, Math.ceil(result.queue.items / QUEUE_PAGE_SIZE) - 1);
        //The queue got shorter (a song removed, another list played): back to its last page
        if (page.value > lastPage) {
            page.value = lastPage;
            await fetchQueuePage();
            return;
        }
        items.value = result.items;
        totalItems.value = result.queue.items;
        currentIndex.value = result.queue.current_index;
    }

    async function showQueuePage(newPage) {
        page.value = newPage;
        await fetchQueuePage();
    }

    async function playQueueIndex(index) {
        const radios = useRadioStore();
        await radiosApi.playRadioQueueIndex(radioId.value, index);
        await Promise.all([fetchQueuePage(), radios.fetchRadios()]);
    }

    async function deleteQueueItem(queueItemId) {
        const radios = useRadioStore();
        await radiosApi.deleteRadioQueueItem(radioId.value, queueItemId);
        await Promise.all([fetchQueuePage(), radios.fetchRadios()]);
    }

    async function playSong(uri) {
        //The song replaces the queue: its first page is the one to show
        const radios = useRadioStore();
        await radios.playMediaOnRadio(radioId.value, uri);
        page.value = 0;
        await fetchQueuePage();
    }

    return {
        radioId,
        page,
        items,
        totalItems,
        currentIndex,
        openRadioQueue,
        fetchQueuePage,
        showQueuePage,
        playQueueIndex,
        deleteQueueItem,
        playSong
    };
});
