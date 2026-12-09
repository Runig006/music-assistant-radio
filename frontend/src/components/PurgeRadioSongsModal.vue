<template>
    <BaseDialog :title="t('purgeSongs.title')" @close="closeModal">
        <p>{{ t('purgeSongs.consequence') }}</p>
        <div class="purge-songs__buttons">
            <button type="button" class="button" @click="closeModal">{{ t('purgeSongs.cancel') }}</button>
            <button type="button" class="button button--danger" @click="purgeRadioSongs">{{ t('purgeSongs.confirm') }}</button>
        </div>
    </BaseDialog>
</template>

<script setup>
import { useI18n } from 'vue-i18n';
import { useRadioStore } from '../stores/radios.js';
import BaseDialog from './BaseDialog.vue';

const emit = defineEmits(['close', 'requested']);
const radios = useRadioStore();
const { t } = useI18n();

function closeModal() {
    emit('close');
}

async function purgeRadioSongs() {
    await radios.requestRadioSongsPurge();
    emit('requested');
    closeModal();
}
</script>
