<template>
    <section class="settings">
        <h1 class="page-title">{{ t('settings.title') }}</h1>
        <div class="settings__layout">
            <nav class="settings__nav">
                <span class="settings__nav-item">
                    <AppIcon name="speaker" :size="18" />
                    {{ t('settings.speakers') }}
                </span>
            </nav>
            <div class="settings__content">
                <div class="settings__header">
                    <div>
                        <h2 class="settings__title">{{ t('settings.speakers') }}</h2>
                        <p class="muted">{{ t('settings.speakersHint') }}</p>
                    </div>
                    <button type="button" class="button" @click="syncAllRadios">
                        <AppIcon name="sync" :size="18" />
                        {{ t('settings.syncAll') }}
                    </button>
                </div>
                <SyncAllResult v-if="syncFailures !== null" :failures="syncFailures" :radio-count="radios.radios.length" />
                <ul class="settings__speakers panel">
                    <SettingsSpeakerRow v-for="speaker in speakers.musicAssistantSpeakers" :key="speaker.id" :speaker="speaker" />
                </ul>
                <p class="settings__note">{{ t('settings.note') }}</p>
                <div class="settings__header">
                    <div>
                        <h2 class="settings__title">{{ t('settings.radioSongs') }}</h2>
                        <p class="muted">{{ t('settings.radioSongsHint') }}</p>
                    </div>
                    <button type="button" class="button button--danger" @click="askToPurgeSongs">
                        <AppIcon name="trash" :size="18" />
                        {{ t('settings.purgeSongs') }}
                    </button>
                </div>
                <p v-if="purgeStatus !== null && !purgeStatus.done" class="muted" role="status">{{ t('settings.purgePending') }}</p>
                <p v-if="purgeStatus !== null && purgeStatus.done" class="muted" role="status">
                    {{ t('settings.purgeDone', { trashed: purgeStatus.trashed, kept: purgeStatus.kept }) }}
                </p>
            </div>
        </div>
        <PurgeRadioSongsModal v-if="isPurgeAsked" @close="closePurgeModal" @requested="loadPurgeStatus" />
    </section>
</template>

<script setup>
import { onBeforeUnmount, onMounted, ref } from 'vue';
import { useI18n } from 'vue-i18n';
import AppIcon from '../components/AppIcon.vue';
import PurgeRadioSongsModal from '../components/PurgeRadioSongsModal.vue';
import SettingsSpeakerRow from '../components/SettingsSpeakerRow.vue';
import SyncAllResult from '../components/SyncAllResult.vue';
import { handleAppError } from '../errors.js';
import { useConnectionStore } from '../stores/connection.js';
import { useRadioStore } from '../stores/radios.js';
import { useSpeakerStore } from '../stores/speakers.js';

const connection = useConnectionStore();
const radios = useRadioStore();
const speakers = useSpeakerStore();
const { t } = useI18n();
//The radios that failed in the last "sync all"; null until it is pressed
const syncFailures = ref(null);
//Whether the confirmation of the purge is open
const isPurgeAsked = ref(false);
//The last purge the server knows: {done, trashed, kept} once done; null when there is none
const purgeStatus = ref(null);
const stopListening = connection.listenToTopics(readChangedTopics);

onMounted(function () {
    loadSpeakers();
    loadPurgeStatus();
});

onBeforeUnmount(stopListening);

//Started on mount, not by a click: Vue does not catch what fails here
async function loadSpeakers() {
    try {
        await speakers.fetchMusicAssistantSpeakers();
    } catch (error) {
        handleAppError(error);
    }
}

async function syncAllRadios() {
    const failures = await radios.syncAllRadios();
    syncFailures.value = failures;
}

function askToPurgeSongs() {
    isPurgeAsked.value = true;
}

function closePurgeModal() {
    isPurgeAsked.value = false;
}

//Read once here; the server says when the librarian answers, with the "purge" topic
async function loadPurgeStatus() {
    try {
        await readPurgeStatus();
    } catch (error) {
        handleAppError(error);
    }
}

async function readPurgeStatus() {
    purgeStatus.value = await radios.getRadioSongsPurgeStatus();
}

//A speaker added to or removed from Music Assistant, or the purge answered; the connection keeps what fails for its banner
function readChangedTopics(topics) {
    const reads = [];
    if (topics.includes('speakers')) {
        reads.push(speakers.fetchMusicAssistantSpeakers());
    }
    if (topics.includes('purge')) {
        reads.push(readPurgeStatus());
    }
    return Promise.all(reads);
}
</script>
