<script setup>
import { ref } from 'vue';
import { useI18n } from 'vue-i18n';
import AppIcon from '../components/AppIcon.vue';
import DeleteRadioModal from '../components/DeleteRadioModal.vue';
import FreeSpeakers from '../components/FreeSpeakers.vue';
import RadioCard from '../components/RadioCard.vue';
import SpeakerSheet from '../components/SpeakerSheet.vue';
import { useRadioStore } from '../stores/radios.js';

const radios = useRadioStore();
const { t } = useI18n();
//The speaker whose sheet is open; null while none is
const openedSpeakerId = ref(null);
//The radio waiting for its deletion to be confirmed; null while none is
const radioToDeleteId = ref(null);

function createRadio() {
    return radios.createRadio();
}

function openSpeaker(speakerId) {
    openedSpeakerId.value = speakerId;
}

function closeSpeaker() {
    openedSpeakerId.value = null;
}

function askToDeleteRadio(radioId) {
    radioToDeleteId.value = radioId;
}

function closeDeleteModal() {
    radioToDeleteId.value = null;
}
</script>

<template>
    <section class="home">
        <div class="home__header">
            <h1 class="page-title">{{ t('home.title') }}</h1>
            <button type="button" class="button button--primary" @click="createRadio">
                <AppIcon name="plus" :size="18" />
                {{ t('home.newRadio') }}
            </button>
        </div>
        <div class="home__layout">
            <FreeSpeakers @open-speaker="openSpeaker" />
            <div class="home__radios">
                <RadioCard
                    v-for="radio in radios.radios"
                    :key="radio.id"
                    :radio="radio"
                    @open-speaker="openSpeaker"
                    @delete="askToDeleteRadio"
                />
            </div>
        </div>
        <SpeakerSheet v-if="openedSpeakerId !== null" :speaker-id="openedSpeakerId" @close="closeSpeaker" />
        <DeleteRadioModal v-if="radioToDeleteId !== null" :radio-id="radioToDeleteId" @close="closeDeleteModal" />
    </section>
</template>

<style scoped>
.home__header {
    margin-bottom: 16px;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
}

.home__layout {
    display: flex;
    flex-wrap: wrap;
    align-items: flex-start;
    gap: 16px;
}

.home__radios {
    flex: 999 1 560px;
    min-width: 0;
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(min(100%, 340px), 1fr));
    gap: 16px;
}
</style>
