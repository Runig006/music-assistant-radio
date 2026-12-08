<script setup>
import { computed, ref } from 'vue';
import AppIcon from './AppIcon.vue';

const props = defineProps({
    //null while Music Assistant does not know it
    volume: { type: Number, default: null },
    label: { type: String, required: true },
    color: { type: String, required: true },
    //Sends the volume once the finger lets go; until it answers, the slider shows where it was left
    commitVolume: { type: Function, required: true }
});

const draftVolume = ref(null);

const shownVolume = computed(function () {
    if (draftVolume.value !== null) {
        return draftVolume.value;
    } else {
        return props.volume;
    }
});

function showDraft(event) {
    draftVolume.value = Number(event.target.value);
}

async function commitDraft(event) {
    try {
        await props.commitVolume(Number(event.target.value));
    } finally {
        draftVolume.value = null;
    }
}
</script>

<template>
    <label class="volume-slider" :style="{ '--slider-color': color }">
        <AppIcon name="volume" :size="16" />
        <span class="visually-hidden">{{ label }}</span>
        <input
            type="range"
            min="0"
            max="100"
            :value="shownVolume === null ? 0 : shownVolume"
            :disabled="shownVolume === null"
            @input="showDraft"
            @change="commitDraft"
        >
        <span class="volume-slider__value mono">{{ shownVolume === null ? '–' : shownVolume }}</span>
    </label>
</template>

<style scoped>
.volume-slider {
    min-width: 0;
    display: flex;
    align-items: center;
    gap: 8px;
    color: var(--color-muted);
}

.volume-slider input {
    flex-grow: 1;
    min-width: 0;
    accent-color: var(--slider-color);
}

.volume-slider__value {
    width: 30px;
    text-align: right;
    font-size: 13px;
}
</style>
