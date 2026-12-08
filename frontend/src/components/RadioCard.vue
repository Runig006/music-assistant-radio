<script setup>
import { computed } from 'vue';
import { useI18n } from 'vue-i18n';
import { getRadioColor } from '../formatting.js';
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

const emit = defineEmits(['open-speaker', 'delete']);
const drag = useSpeakerDragStore();
const radios = useRadioStore();
const speakers = useSpeakerStore();
const { t } = useI18n();

const color = computed(function () {
    return getRadioColor(props.radio.id);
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

function askToDelete(radioId) {
    emit('delete', radioId);
}

function commitVolume(volumeLevel) {
    return radios.setRadioVolume(props.radio.id, volumeLevel);
}
</script>

<template>
    <article
        class="radio-card panel"
        :class="{
            'radio-card--playing': radio.state === 'playing',
            'radio-card--droppable': drag.isValidZone(zone),
            'radio-card--over': drag.isOverValidZone(zone)
        }"
        :style="{ '--radio-color': color }"
        :data-drop="zone"
    >
        <SoundBars :color="color" :is-playing="radio.state === 'playing'" :has-song="radio.current_item !== null" />
        <RadioCardHeader :radio="radio" @delete="askToDelete" />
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
            <NowPlaying :radio="radio" />
            <SeekBar :radio="radio" :color="color" />
            <div class="radio-card__controls">
                <TransportControls :radio="radio" :color="color" />
                <VolumeSlider
                    class="radio-card__volume"
                    :volume="radio.volume_level"
                    :color="color"
                    :label="t('radio.volume', { name: radio.name })"
                    :commit-volume="commitVolume"
                />
            </div>
            <div class="radio-card__speakers">
                <h3 class="radio-card__speakers-title">{{ t('radio.speakers') }}</h3>
                <SpeakerRow v-for="speaker in radioSpeakers" :key="speaker.id" :speaker="speaker" :color="color" @open="openSpeaker" />
                <p v-if="radioSpeakers.length === 0" class="radio-card__empty">{{ t('radio.dropSpeakerHere') }}</p>
            </div>
        </template>
    </article>
</template>

<style scoped>
.radio-card {
    position: relative;
    isolation: isolate;
    min-width: 0;
    overflow: hidden;
    padding: 18px;
    display: flex;
    flex-direction: column;
    gap: 14px;
    border-radius: 20px;
    transition: transform 0.18s ease, border-color 0.3s ease;
    animation: radio-card-in 0.42s cubic-bezier(0.2, 0.8, 0.2, 1);
}

.radio-card--playing {
    border-color: color-mix(in srgb, var(--radio-color) 40%, transparent);
}

.radio-card--droppable {
    border-style: dashed;
    border-color: var(--color-muted);
}

.radio-card--over {
    border-style: solid;
    border-color: var(--color-accent);
    transform: scale(1.015);
}

.radio-card__drop-hint {
    margin-top: -6px;
    font-size: 13px;
    color: var(--color-muted);
}

.radio-card__notice {
    padding: 10px 12px;
    display: flex;
    align-items: flex-start;
    gap: 10px;
    border-radius: 12px;
    background: var(--color-warning-bg);
    color: var(--color-warning-fg);
    font-size: 13px;
}

.radio-card__notice--danger {
    background: var(--color-danger-soft);
    color: var(--color-danger);
}

.radio-card__controls {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px;
}

.radio-card__volume {
    flex: 1 1 140px;
}

.radio-card__speakers {
    padding-top: 12px;
    display: flex;
    flex-direction: column;
    gap: 8px;
    border-top: 1px solid var(--color-border);
}

.radio-card__speakers-title {
    margin: 0;
    font-size: 12px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: var(--color-muted);
}

.radio-card__empty {
    padding: 10px;
    border-radius: 12px;
    border: 1px dashed var(--color-border);
    font-size: 13px;
    text-align: center;
    color: var(--color-muted);
}

@keyframes radio-card-in {
    from {
        opacity: 0;
        transform: translateY(14px);
    }
}
</style>
