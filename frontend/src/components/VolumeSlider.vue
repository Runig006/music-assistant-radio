<template>
    <label class="volume-slider">
        <AppIcon name="volume" :size="16" />
        <span class="visually-hidden">{{ label }}</span>
        <input
            type="range"
            min="0"
            max="100"
            :value="shownVolume === null ? 0 : shownVolume"
            :disabled="shownVolume === null"
            @input="moveVolume"
            @change="releaseVolume"
        >
        <span class="volume-slider__value mono">{{ shownVolume === null ? '–' : shownVolume }}</span>
    </label>
</template>

<script setup>
import { computed, ref, watch } from 'vue';
import AppIcon from './AppIcon.vue';

const props = defineProps({
    //null while Music Assistant does not know it
    volume: { type: Number, default: null },
    label: { type: String, required: true },
    //Sends a volume to the API. Called while the finger moves, so the speakers follow it, but never twice
    //at the same time: what was moved meanwhile goes in the next call, only the last value
    sendVolume: { type: Function, required: true }
});

//Where the finger is or left the slider, shown until Music Assistant reports the volume back; null when there is none
const draftVolume = ref(null);
let isDragging = false;
let isSending = false;
//The last value moved to while a call was on its way; null when there is none
let pendingVolume = null;
let lastSentVolume = null;
//The last call is done and the volume Music Assistant reports back is still to come
let isWaitingForEcho = false;

const shownVolume = computed(function () {
    if (draftVolume.value !== null) {
        return draftVolume.value;
    } else {
        return props.volume;
    }
});

watch(function () {
    return props.volume;
}, showReportedVolume);

function moveVolume(event) {
    isDragging = true;
    isWaitingForEcho = false;
    draftVolume.value = Number(event.target.value);
    return queueVolume(draftVolume.value);
}

function releaseVolume(event) {
    isDragging = false;
    draftVolume.value = Number(event.target.value);
    return queueVolume(draftVolume.value);
}

async function queueVolume(volumeLevel) {
    pendingVolume = volumeLevel;
    if (isSending) {
        return;
    }
    isSending = true;
    try {
        while (pendingVolume !== null) {
            const nextVolume = pendingVolume;
            pendingVolume = null;
            if (nextVolume !== lastSentVolume) {
                lastSentVolume = nextVolume;
                await props.sendVolume(nextVolume);
            }
        }
    } catch (error) {
        //What Music Assistant has is shown again
        pendingVolume = null;
        lastSentVolume = null;
        draftVolume.value = null;
        throw error;
    } finally {
        isSending = false;
    }
    if (!isDragging) {
        finishDraft();
    }
}

function finishDraft() {
    lastSentVolume = null;
    if (props.volume === draftVolume.value) {
        draftVolume.value = null;
    } else {
        isWaitingForEcho = true;
    }
}

//What arrives while the finger moves is an old step of the same drag: the draft stays until the last one
function showReportedVolume() {
    if (isWaitingForEcho) {
        isWaitingForEcho = false;
        draftVolume.value = null;
    }
}
</script>
