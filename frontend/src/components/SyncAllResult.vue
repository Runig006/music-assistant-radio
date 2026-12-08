<script setup>
import { computed } from 'vue';
import { useI18n } from 'vue-i18n';
import { formatErrorDetail } from '../formatting.js';

const props = defineProps({
    //What POST /api/radios/sync lists: {radio_id, name, status_code, detail} for each radio that failed
    failures: { type: Array, required: true },
    radioCount: { type: Number, required: true }
});

const { t } = useI18n();

const title = computed(function () {
    if (props.failures.length === 0) {
        return t('settings.allSynced');
    } else {
        return t('settings.someFailed', { failed: props.failures.length, total: props.radioCount });
    }
});
</script>

<template>
    <div class="sync-result" :class="{ 'sync-result--failed': failures.length > 0 }" role="status">
        <strong>{{ title }}</strong>
        <p v-for="failure in failures" :key="failure.radio_id">{{ failure.name }}: {{ formatErrorDetail(failure.detail) }}</p>
    </div>
</template>

<style scoped>
.sync-result {
    padding: 12px 14px;
    display: flex;
    flex-direction: column;
    gap: 4px;
    border-radius: 14px;
    background: var(--color-success-bg);
    color: var(--color-success-fg);
    font-size: 14px;
}

.sync-result--failed {
    background: var(--color-danger-soft);
    color: var(--color-danger);
}
</style>
