<template>
    <div class="transport">
        <button
            type="button"
            class="transport__toggle"
            :class="{ 'transport__toggle--on': radio.shuffle_enabled }"
            :aria-label="t('transport.shuffle')"
            :aria-pressed="radio.shuffle_enabled"
            :disabled="!radio.available"
            @click="toggleShuffle"
        >
            <AppIcon name="shuffle" :size="18" />
        </button>
        <button type="button" class="transport__skip" :aria-label="t('transport.previous')" :disabled="!hasSong" @click="playPrevious">
            <AppIcon name="previous" :size="22" />
        </button>
        <button type="button" class="transport__play" :aria-label="isPlaying ? t('transport.pause') : t('transport.play')" :disabled="!hasSong" @click="playPause">
            <AppIcon :name="isPlaying ? 'pause' : 'play'" :size="22" />
        </button>
        <button type="button" class="transport__skip" :aria-label="t('transport.next')" :disabled="!hasSong" @click="playNext">
            <AppIcon name="next" :size="22" />
        </button>
        <button
            type="button"
            class="transport__toggle"
            :class="{ 'transport__toggle--on': radio.repeat_mode === 'all' || radio.repeat_mode === 'one' }"
            :aria-label="t(REPEAT_LABEL_KEYS[radio.repeat_mode])"
            :disabled="!radio.available"
            @click="changeRepeat"
        >
            <AppIcon name="repeat" :size="18" />
            <span v-if="radio.repeat_mode === 'one'" class="transport__repeat-one">1</span>
        </button>
    </div>
</template>

<script setup>
import { computed } from 'vue';
import { useI18n } from 'vue-i18n';
import { useRadioStore } from '../stores/radios.js';
import AppIcon from './AppIcon.vue';

//The repeat button goes round: off, the whole queue, this song. Music Assistant may report "unknown"
const NEXT_REPEAT_MODES = {
    off: 'all',
    all: 'one',
    one: 'off',
    unknown: 'off'
};
const REPEAT_LABEL_KEYS = {
    off: 'transport.repeat.off',
    all: 'transport.repeat.all',
    one: 'transport.repeat.one',
    unknown: 'transport.repeat.off'
};

const props = defineProps({
    radio: { type: Object, required: true }
});

const radios = useRadioStore();
const { t } = useI18n();

const isPlaying = computed(function () {
    return props.radio.state === 'playing';
});

const hasSong = computed(function () {
    return props.radio.current_item !== null;
});

function playPause() {
    return radios.playPauseRadio(props.radio.id);
}

function playPrevious() {
    return radios.playPreviousOnRadio(props.radio.id);
}

function playNext() {
    return radios.playNextOnRadio(props.radio.id);
}

function toggleShuffle() {
    return radios.setRadioShuffle(props.radio.id, !props.radio.shuffle_enabled);
}

function changeRepeat() {
    return radios.setRadioRepeat(props.radio.id, NEXT_REPEAT_MODES[props.radio.repeat_mode]);
}
</script>
