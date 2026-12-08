<script setup>
import { computed } from 'vue';
import { useI18n } from 'vue-i18n';
import { getSpeakerMeta, getSpeakerName } from '../formatting.js';
import { useRadioStore } from '../stores/radios.js';
import { useSpeakerStore } from '../stores/speakers.js';
import ToggleSwitch from './ToggleSwitch.vue';

//A speaker as GET /api/speakers/all gives it: registered or not, and maybe gone from Music Assistant
const props = defineProps({
    speaker: { type: Object, required: true }
});

const radios = useRadioStore();
const speakers = useSpeakerStore();
const { t } = useI18n();

const name = computed(function () {
    return getSpeakerName(props.speaker);
});

//The radio of a registered speaker; undefined when it is in none
const radio = computed(function () {
    const registeredSpeaker = speakers.findSpeaker(props.speaker.id);
    if (registeredSpeaker === undefined || registeredSpeaker.radio_id === null) {
        return undefined;
    } else {
        return radios.findRadio(registeredSpeaker.radio_id);
    }
});

function toggleRegistration() {
    if (props.speaker.registered) {
        return speakers.unregisterSpeaker(props.speaker.id);
    } else {
        return speakers.registerSpeaker(props.speaker.id);
    }
}

function unregister() {
    return speakers.unregisterSpeaker(props.speaker.id);
}
</script>

<template>
    <li class="settings-speaker" :class="{ 'settings-speaker--unavailable': !speaker.available }">
        <div class="settings-speaker__text">
            <div class="settings-speaker__name">
                <strong>{{ name }}</strong>
                <span v-if="radio !== undefined" class="badge settings-speaker__badge--radio">{{ t('settings.inRadio', { radio: radio.name }) }}</span>
                <span v-if="speaker.in_music_assistant && !speaker.available" class="badge settings-speaker__badge--muted">{{ t('settings.unavailable') }}</span>
            </div>
            <span class="settings-speaker__meta">{{ getSpeakerMeta(speaker) }} · {{ speaker.id }}</span>
        </div>
        <template v-if="speaker.in_music_assistant">
            <ToggleSwitch :is-on="speaker.registered" color="var(--color-accent)" :label="t('settings.register', { name: name })" @toggle="toggleRegistration" />
        </template>
        <template v-else>
            <span class="badge settings-speaker__badge--gone">{{ t('settings.gone') }}</span>
            <button type="button" class="button settings-speaker__remove" @click="unregister">{{ t('settings.unregister') }}</button>
        </template>
    </li>
</template>

<style scoped>
.settings-speaker {
    min-height: 60px;
    padding: 10px 14px;
    display: flex;
    align-items: center;
    gap: 12px;
    border-top: 1px solid var(--color-border);
}

.settings-speaker:first-child {
    border-top: 0;
}

.settings-speaker--unavailable .settings-speaker__text {
    opacity: 0.5;
}

.settings-speaker__text {
    flex-grow: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
}

.settings-speaker__name {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px;
}

.settings-speaker__meta {
    font-size: 13px;
    color: var(--color-muted);
    overflow-wrap: anywhere;
}

.settings-speaker__badge--radio {
    background: var(--color-warning-bg);
    color: var(--color-warning-fg);
}

.settings-speaker__badge--muted {
    background: var(--color-surface-2);
    color: var(--color-muted);
}

.settings-speaker__badge--gone {
    background: var(--color-danger-soft);
    color: var(--color-danger);
}

.settings-speaker__remove {
    border-color: var(--color-danger-border);
    color: var(--color-danger);
}
</style>
