<template>
    <div v-if="problem !== null" class="offline-banner panel" role="status">
        <AppIcon name="offline" :size="18" />
        <span>
            <strong>{{ problem }}</strong>
            {{ t('connection.outdated') }}
        </span>
    </div>
</template>

<script setup>
import { computed } from 'vue';
import { useI18n } from 'vue-i18n';
import { NO_CONNECTION_STATUS } from '../api/client.js';
import { formatErrorDetail } from '../formatting.js';
import { useConnectionStore } from '../stores/connection.js';
import AppIcon from './AppIcon.vue';

const connection = useConnectionStore();
const { t } = useI18n();

//null while everything works
const problem = computed(function () {
    const error = connection.refreshError;
    if (connection.isLost) {
        return t('connection.lost');
    } else if (error === null) {
        return null;
    } else if (error.statusCode === NO_CONNECTION_STATUS) {
        return t('connection.offline');
    } else {
        return t('connection.failing', { statusCode: error.statusCode, detail: formatErrorDetail(error.detail) });
    }
});
</script>
