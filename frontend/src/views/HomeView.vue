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
                    @add-link="openAddLink"
                    @delete="askToDeleteRadio"
                />
            </div>
        </div>
        <SpeakerSheet v-if="openedSpeakerId !== null" :speaker-id="openedSpeakerId" @close="closeSpeaker" />
        <AddLinkDialog v-if="radioToAddLinkId !== null" :radio-id="radioToAddLinkId" @close="closeAddLink" />
        <DeleteRadioModal v-if="radioToDeleteId !== null" :radio-id="radioToDeleteId" @close="closeDeleteModal" />
    </section>
</template>

<script setup>
import { ref } from 'vue';
import { useI18n } from 'vue-i18n';
import AddLinkDialog from '../components/AddLinkDialog.vue';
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
//The radio getting a YouTube list; null while none is
const radioToAddLinkId = ref(null);

function createRadio() {
    return radios.createRadio();
}

function openAddLink(radioId) {
    radioToAddLinkId.value = radioId;
}

function closeAddLink() {
    radioToAddLinkId.value = null;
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
