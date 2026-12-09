<template>
    <div class="seek-bar" :class="{ 'seek-bar--dragging': draftPosition !== null }" :style="{ '--seek-percent': percent + '%' }">
        <div class="seek-bar__track">
            <div class="seek-bar__fill"></div>
            <span v-if="duration !== null" class="seek-bar__knob" aria-hidden="true"></span>
            <input
                class="seek-bar__input"
                type="range"
                min="0"
                :max="duration === null ? 0 : duration"
                step="1"
                :value="position === null ? 0 : position"
                :disabled="duration === null"
                :aria-label="t('transport.seek')"
                :aria-valuetext="t('transport.seekValue', { elapsed: formatDuration(position), duration: formatDuration(duration) })"
                @input="showDraft"
                @change="commitDraft"
            >
        </div>
        <div class="seek-bar__times mono">
            <span>{{ formatDuration(position) }}</span>
            <span>{{ formatDuration(duration) }}</span>
        </div>
    </div>
</template>

<script setup>
import { computed, ref } from 'vue';
import { useI18n } from 'vue-i18n';
import { formatDuration, getElapsedTime } from '../formatting.js';
import { useClockStore } from '../stores/clock.js';
import { useRadioStore } from '../stores/radios.js';

const props = defineProps({
    radio: { type: Object, required: true }
});

const clock = useClockStore();
const radios = useRadioStore();
const { t } = useI18n();
//Where the finger is while it drags the knob; it is sent when it lets go
const draftPosition = ref(null);

//null for a song of unknown length, a stream for example: it cannot be sought
const duration = computed(function () {
    const currentItem = props.radio.current_item;
    if (currentItem === null || !currentItem.duration) {
        return null;
    } else {
        return currentItem.duration;
    }
});

const position = computed(function () {
    if (draftPosition.value !== null) {
        return draftPosition.value;
    }
    const elapsedTime = getElapsedTime(props.radio, clock.now, radios.fetchedAt);
    if (elapsedTime === null || duration.value === null) {
        return elapsedTime;
    } else {
        return Math.min(elapsedTime, duration.value);
    }
});

const percent = computed(function () {
    if (position.value === null || duration.value === null) {
        return 0;
    } else {
        return position.value / duration.value * 100;
    }
});

function showDraft(event) {
    draftPosition.value = Number(event.target.value);
}

async function commitDraft(event) {
    try {
        await radios.seekRadio(props.radio.id, Math.round(Number(event.target.value)));
    } finally {
        draftPosition.value = null;
    }
}
</script>
