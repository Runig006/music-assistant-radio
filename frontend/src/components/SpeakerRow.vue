<script setup>
import { computed } from 'vue';
import { useI18n } from 'vue-i18n';
import { getSpeakerMeta, getSpeakerName } from '../formatting.js';
import { useSpeakerDragStore } from '../stores/speakerDrag.js';
import { useSpeakerStore } from '../stores/speakers.js';
import AppIcon from './AppIcon.vue';
import ToggleSwitch from './ToggleSwitch.vue';
import VolumeSlider from './VolumeSlider.vue';

const props = defineProps({
    speaker: { type: Object, required: true },
    color: { type: String, required: true }
});

const emit = defineEmits(['open']);
const drag = useSpeakerDragStore();
const speakers = useSpeakerStore();
const { t } = useI18n();

const name = computed(function () {
    return getSpeakerName(props.speaker);
});

const isDragged = computed(function () {
    return drag.draggedSpeaker !== null && drag.draggedSpeaker.id === props.speaker.id;
});

function startDrag(event) {
    drag.startSpeakerDrag(props.speaker, event);
}

function openSpeaker() {
    emit('open', props.speaker.id);
}

function togglePower() {
    return speakers.setSpeakerPower(props.speaker.id, !props.speaker.powered);
}

function commitVolume(volumeLevel) {
    return speakers.setSpeakerVolume(props.speaker.id, volumeLevel);
}
</script>

<template>
    <div class="speaker-row panel" :class="{ 'speaker-row--dragged': isDragged, 'speaker-row--unavailable': !speaker.available }">
        <button type="button" class="speaker-row__handle" :aria-label="t('speaker.drag', { name: name })" @pointerdown="startDrag">
            <AppIcon name="grip" :size="18" />
        </button>
        <div class="speaker-row__body">
            <div class="speaker-row__top">
                <button type="button" class="speaker-row__name" @click="openSpeaker">
                    <span class="speaker-row__title">{{ name }}</span>
                    <span class="speaker-row__meta">{{ getSpeakerMeta(speaker) }}</span>
                </button>
                <span v-if="!speaker.in_music_assistant" class="badge speaker-row__badge--gone">{{ t('speaker.gone') }}</span>
                <span v-else-if="!speaker.available" class="badge speaker-row__badge--unavailable">{{ t('speaker.unavailable') }}</span>
                <!-- powered is null for a speaker without power control, which is always on -->
                <ToggleSwitch v-else-if="speaker.powered !== null" :is-on="speaker.powered" :label="t('speaker.power', { name: name })" @toggle="togglePower" />
            </div>
            <VolumeSlider v-if="speaker.available" :volume="speaker.volume_level" :color="color" :label="t('speaker.volume', { name: name })" :commit-volume="commitVolume" />
        </div>
    </div>
</template>

<style scoped>
.speaker-row {
    min-width: 0;
    padding: 6px 10px 8px 2px;
    display: flex;
    gap: 4px;
    border-radius: 12px;
}

.speaker-row--dragged {
    opacity: 0.35;
}

.speaker-row--unavailable {
    opacity: 0.6;
}

.speaker-row__handle {
    width: 28px;
    min-height: 44px;
    flex-shrink: 0;
    align-self: stretch;
    display: flex;
    align-items: center;
    justify-content: center;
    border: 0;
    border-radius: 8px;
    background: transparent;
    color: var(--color-muted);
    cursor: grab;
    touch-action: none;
}

.speaker-row__body {
    flex-grow: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 2px;
}

.speaker-row__top {
    min-height: 44px;
    display: flex;
    align-items: center;
    gap: 8px;
}

.speaker-row__name {
    flex-grow: 1;
    min-width: 0;
    padding: 4px 0;
    display: flex;
    flex-direction: column;
    border: 0;
    background: transparent;
    text-align: left;
}

.speaker-row__title,
.speaker-row__meta {
    overflow: hidden;
    white-space: nowrap;
    text-overflow: ellipsis;
}

.speaker-row__title {
    font-weight: 600;
}

.speaker-row__meta {
    font-size: 12px;
    color: var(--color-muted);
}

.speaker-row__badge--gone {
    background: var(--color-danger-soft);
    color: var(--color-danger);
}

.speaker-row__badge--unavailable {
    border: 1px solid var(--color-border);
    color: var(--color-muted);
}
</style>
