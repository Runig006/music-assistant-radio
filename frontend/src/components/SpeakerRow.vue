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
            <VolumeSlider v-if="speaker.available" :volume="speaker.volume_level" :label="t('speaker.volume', { name: name })" :send-volume="sendVolume" />
        </div>
    </div>
</template>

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
    speaker: { type: Object, required: true }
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

function sendVolume(volumeLevel) {
    return speakers.setSpeakerVolume(props.speaker.id, volumeLevel);
}
</script>
