<template>
    <article
        class="radio-card panel"
        :class="[themeClass, {
            'radio-card--playing': radio.state === 'playing',
            'radio-card--droppable': drag.isValidZone(zone),
            'radio-card--over': drag.isOverValidZone(zone)
        }]"
        :data-drop="zone"
    >
        <SoundBars :is-playing="radio.state === 'playing'" :has-song="radio.current_item !== null" />
        <RadioCardHeader :radio="radio" @add-link="askToAddLink" @delete="askToDelete" />
        <p v-if="drag.isCompact" class="radio-card__drop-hint">{{ dropHint }}</p>
        <template v-else>
            <div v-if="!radio.available" class="radio-card__notice radio-card__notice--danger" role="status">
                <AppIcon name="warning" :size="18" />
                <span>{{ t('radio.unavailable') }}</span>
            </div>
            <div v-else-if="radio.paused_without_speakers" class="radio-card__notice" role="status">
                <AppIcon name="warning" :size="18" />
                <span>{{ t('radio.pausedWithoutSpeakers') }}</span>
            </div>
            <p v-if="radio.download !== null && radio.download.running" class="radio-card__download">
                {{ t('radio.downloading', { done: radio.download.done, total: radio.download.total }) }}
            </p>
            <div v-if="radio.download !== null && radio.download.error !== null" class="radio-card__notice radio-card__notice--danger" role="status">
                <AppIcon name="warning" :size="18" />
                <span>{{ t('radio.downloadError', { error: radio.download.error }) }}</span>
            </div>
            <NowPlaying :radio="radio" />
            <SeekBar :radio="radio" />
            <div class="radio-card__controls">
                <TransportControls :radio="radio" />
                <VolumeSlider
                    class="radio-card__volume"
                    :volume="radio.volume_level"
                    :label="t('radio.volume', { name: radio.name })"
                    :send-volume="sendVolume"
                />
            </div>
            <div class="radio-card__speakers">
                <h3 class="radio-card__speakers-title">{{ t('radio.speakers') }}</h3>
                <SpeakerRow v-for="speaker in radioSpeakers" :key="speaker.id" :speaker="speaker" @open="openSpeaker" />
                <p v-if="radioSpeakers.length === 0" class="radio-card__empty">{{ t('radio.dropSpeakerHere') }}</p>
            </div>
        </template>
    </article>
</template>

<script setup>
import { computed } from 'vue';
import { useI18n } from 'vue-i18n';
import { getRadioTheme } from '../formatting.js';
import { useRadioStore } from '../stores/radios.js';
import { getRadioZone, useSpeakerDragStore } from '../stores/speakerDrag.js';
import { useSpeakerStore } from '../stores/speakers.js';
import AppIcon from './AppIcon.vue';
import NowPlaying from './NowPlaying.vue';
import RadioCardHeader from './RadioCardHeader.vue';
import SeekBar from './SeekBar.vue';
import SoundBars from './SoundBars.vue';
import SpeakerRow from './SpeakerRow.vue';
import TransportControls from './TransportControls.vue';
import VolumeSlider from './VolumeSlider.vue';

const props = defineProps({
    radio: { type: Object, required: true }
});

const emit = defineEmits(['open-speaker', 'add-link', 'delete']);
const drag = useSpeakerDragStore();
const radios = useRadioStore();
const speakers = useSpeakerStore();
const { t } = useI18n();

const themeClass = computed(function () {
    return getRadioTheme(props.radio.id);
});

const zone = computed(function () {
    return getRadioZone(props.radio.id);
});

const radioSpeakers = computed(function () {
    return speakers.getRadioSpeakers(props.radio.id);
});

//While a speaker is dragged on a phone, the card shrinks to its name and this line
const dropHint = computed(function () {
    if (drag.isValidZone(zone.value)) {
        return t('radio.dropHere');
    } else {
        return t('radio.alreadyHere');
    }
});

function openSpeaker(speakerId) {
    emit('open-speaker', speakerId);
}

function askToAddLink(radioId) {
    emit('add-link', radioId);
}

function askToDelete(radioId) {
    emit('delete', radioId);
}

function sendVolume(volumeLevel) {
    return radios.setRadioVolume(props.radio.id, volumeLevel);
}
</script>
