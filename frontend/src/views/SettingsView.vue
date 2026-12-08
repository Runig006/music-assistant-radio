<script setup>
import { onMounted, ref } from 'vue';
import { useI18n } from 'vue-i18n';
import AppIcon from '../components/AppIcon.vue';
import SettingsSpeakerRow from '../components/SettingsSpeakerRow.vue';
import SyncAllResult from '../components/SyncAllResult.vue';
import { handleAppError } from '../errors.js';
import { useRadioStore } from '../stores/radios.js';
import { useSpeakerStore } from '../stores/speakers.js';

const radios = useRadioStore();
const speakers = useSpeakerStore();
const { t } = useI18n();
//The radios that failed in the last "sync all"; null until it is pressed
const syncFailures = ref(null);

onMounted(loadSpeakers);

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
</script>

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
            </div>
        </div>
    </section>
</template>

<style scoped>
.settings {
    display: flex;
    flex-direction: column;
    gap: 16px;
}

.settings__layout {
    display: flex;
    flex-wrap: wrap;
    align-items: flex-start;
    gap: 18px;
}

.settings__nav {
    flex: 0 1 245px;
}

.settings__nav-item {
    min-height: 44px;
    padding: 0 12px;
    display: flex;
    align-items: center;
    gap: 10px;
    border-radius: 10px;
    background: var(--color-surface-2);
    font-weight: 600;
}

.settings__content {
    flex: 1 1 480px;
    min-width: 0;
    max-width: 770px;
    display: flex;
    flex-direction: column;
    gap: 14px;
}

.settings__header {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
}

.settings__title {
    font-size: 18px;
}

.settings__speakers {
    margin: 0;
    padding: 0;
    list-style: none;
    border-radius: 14px;
    overflow: hidden;
}

.settings__note {
    font-size: 13px;
    color: var(--color-muted);
}
</style>
