<script setup>
import { computed } from 'vue';
import { useI18n } from 'vue-i18n';
import { NO_CONNECTION_STATUS } from '../api/client.js';
import { formatErrorDetail } from '../formatting.js';
import { REFRESH_INTERVAL_SECONDS, useConnectionStore } from '../stores/connection.js';
import AppIcon from './AppIcon.vue';

const connection = useConnectionStore();
const { t } = useI18n();

const problem = computed(function () {
    const error = connection.refreshError;
    if (error.statusCode === NO_CONNECTION_STATUS) {
        return t('connection.offline');
    } else {
        return t('connection.failing', { statusCode: error.statusCode, detail: formatErrorDetail(error.detail) });
    }
});
</script>

<template>
    <div v-if="connection.refreshError !== null" class="offline-banner panel" role="status">
        <AppIcon name="offline" :size="18" />
        <span>
            <strong>{{ problem }}</strong>
            {{ t('connection.retrying', { seconds: REFRESH_INTERVAL_SECONDS }) }}
        </span>
    </div>
</template>

<style scoped>
.offline-banner {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-bottom: 16px;
    padding: 12px 14px;
    border-radius: 14px;
    border-color: var(--color-danger-border);
    color: var(--color-danger);
    font-size: 14px;
}
</style>
