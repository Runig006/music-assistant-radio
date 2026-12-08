<script setup>
import { computed, ref } from 'vue';
import { useI18n } from 'vue-i18n';
import { formatDuration, getElapsedTime } from '../formatting.js';
import { useClockStore } from '../stores/clock.js';
import { useRadioStore } from '../stores/radios.js';

const props = defineProps({
    radio: { type: Object, required: true },
    color: { type: String, required: true }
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

<template>
    <div class="seek-bar" :class="{ 'seek-bar--dragging': draftPosition !== null }" :style="{ '--seek-color': color, '--seek-percent': percent + '%' }">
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

<style scoped>
.seek-bar__track {
    position: relative;
    height: 18px;
    display: flex;
    align-items: center;
}

.seek-bar__track::before {
    content: '';
    position: absolute;
    left: 0;
    right: 0;
    height: 7px;
    border-radius: 99px;
    background: var(--color-surface-2);
}

.seek-bar__fill {
    position: relative;
    width: var(--seek-percent);
    height: 7px;
    border-radius: 99px;
    background: var(--seek-color);
    transition: width 1s linear;
}

.seek-bar__knob {
    position: absolute;
    top: 2px;
    left: calc(var(--seek-percent) - 7px);
    width: 14px;
    height: 14px;
    border-radius: 50%;
    background: #ffffff;
    transition: left 1s linear;
}

.seek-bar--dragging .seek-bar__fill,
.seek-bar--dragging .seek-bar__knob {
    transition: none;
}

.seek-bar__input {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    margin: 0;
    opacity: 0;
    cursor: pointer;
}

.seek-bar__input:disabled {
    cursor: default;
}

.seek-bar__times {
    margin-top: 4px;
    display: flex;
    justify-content: space-between;
    font-size: 12px;
    color: var(--color-muted);
}
</style>
