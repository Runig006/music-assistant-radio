<script setup>
import { computed, watch } from 'vue';
import { useI18n } from 'vue-i18n';
import { getSpeakerName } from '../formatting.js';
import { useRadioStore } from '../stores/radios.js';
import { useSpeakerStore } from '../stores/speakers.js';
import BaseDialog from './BaseDialog.vue';

const props = defineProps({
    radioId: { type: Number, required: true }
});

const emit = defineEmits(['close']);
const radios = useRadioStore();
const speakers = useSpeakerStore();
const { t } = useI18n();

//undefined once the radio is deleted from another device
const radio = computed(function () {
    return radios.findRadio(props.radioId);
});

const consequence = computed(function () {
    const names = [];
    for (const speaker of speakers.getRadioSpeakers(props.radioId)) {
        names.push(getSpeakerName(speaker));
    }
    if (names.length === 0) {
        return t('deleteRadio.noSpeakers');
    } else {
        return t('deleteRadio.freed', { names: names.join(', ') });
    }
});

watch(radio, closeWhenGone);

function closeWhenGone(newRadio) {
    if (newRadio === undefined) {
        closeModal();
    }
}

function closeModal() {
    emit('close');
}

async function deleteRadio() {
    await radios.deleteRadio(props.radioId);
    closeModal();
}
</script>

<template>
    <BaseDialog v-if="radio !== undefined" :title="t('deleteRadio.title', { name: radio.name })" @close="closeModal">
        <p>{{ consequence }}</p>
        <div class="delete-radio__buttons">
            <button type="button" class="button" @click="closeModal">{{ t('deleteRadio.cancel') }}</button>
            <button type="button" class="button button--danger" @click="deleteRadio">{{ t('deleteRadio.confirm') }}</button>
        </div>
    </BaseDialog>
</template>

<style scoped>
.delete-radio__buttons {
    display: flex;
    justify-content: flex-end;
    gap: 8px;
}
</style>
