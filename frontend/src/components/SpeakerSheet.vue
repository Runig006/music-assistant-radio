<template>
    <BaseDialog v-if="speaker !== undefined" :title="name" @close="closeSheet">
        <p class="speaker-sheet__meta">
            {{ getSpeakerMeta(speaker) }} ·
            {{ currentRadio === undefined ? t('speakerSheet.free') : t('speakerSheet.inRadio', { radio: currentRadio.name }) }}
        </p>
        <p v-if="!speaker.available" class="speaker-sheet__unavailable">{{ t('speakerSheet.unavailable') }}</p>
        <template v-else>
            <div v-if="speaker.powered !== null" class="speaker-sheet__row">
                <span>{{ t('speakerSheet.power') }}</span>
                <ToggleSwitch :is-on="speaker.powered" :label="t('speaker.power', { name: name })" @toggle="togglePower" />
            </div>
            <div class="speaker-sheet__row">
                <span>{{ t('speakerSheet.volume') }}</span>
                <VolumeSlider class="speaker-sheet__volume" :volume="speaker.volume_level" :label="t('speaker.volume', { name: name })" :send-volume="sendVolume" />
            </div>
        </template>
        <button v-if="currentRadio !== undefined" type="button" class="button" @click="removeFromRadio">
            {{ t('speakerSheet.remove', { radio: currentRadio.name }) }}
        </button>
        <div class="speaker-sheet__move">
            <h3 class="speaker-sheet__move-title">{{ currentRadio === undefined ? t('speakerSheet.addTo') : t('speakerSheet.moveTo') }}</h3>
            <button v-for="radio in otherRadios" :key="radio.id" type="button" class="button speaker-sheet__target" @click="moveToRadio(radio.id)">
                {{ radio.name }}
            </button>
            <p v-if="otherRadios.length === 0" class="muted">{{ t('speakerSheet.noRadios') }}</p>
        </div>
    </BaseDialog>
</template>

<script setup>
import { computed, watch } from 'vue';
import { useI18n } from 'vue-i18n';
import { getSpeakerMeta, getSpeakerName } from '../formatting.js';
import { useRadioStore } from '../stores/radios.js';
import { useSpeakerStore } from '../stores/speakers.js';
import BaseDialog from './BaseDialog.vue';
import ToggleSwitch from './ToggleSwitch.vue';
import VolumeSlider from './VolumeSlider.vue';

const props = defineProps({
    speakerId: { type: String, required: true }
});

const emit = defineEmits(['close']);
const radios = useRadioStore();
const speakers = useSpeakerStore();
const { t } = useI18n();

//undefined once the speaker is unregistered from another page or device
const speaker = computed(function () {
    return speakers.findSpeaker(props.speakerId);
});

const currentRadio = computed(function () {
    if (speaker.value.radio_id === null) {
        return undefined;
    } else {
        return radios.findRadio(speaker.value.radio_id);
    }
});

const otherRadios = computed(function () {
    return radios.radios.filter(function (radio) {
        return radio.id !== speaker.value.radio_id;
    });
});

const name = computed(function () {
    return getSpeakerName(speaker.value);
});

watch(speaker, closeWhenGone);

function closeWhenGone(newSpeaker) {
    if (newSpeaker === undefined) {
        closeSheet();
    }
}

function closeSheet() {
    emit('close');
}

function togglePower() {
    return speakers.setSpeakerPower(props.speakerId, !speaker.value.powered);
}

function sendVolume(volumeLevel) {
    return speakers.setSpeakerVolume(props.speakerId, volumeLevel);
}

async function removeFromRadio() {
    await speakers.removeSpeakerFromRadio(props.speakerId);
    closeSheet();
}

async function moveToRadio(radioId) {
    await speakers.moveSpeakerToRadio(props.speakerId, radioId);
    closeSheet();
}
</script>
