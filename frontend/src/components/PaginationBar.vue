<script setup>
import { useI18n } from 'vue-i18n';

defineProps({
    label: { type: String, required: true },
    hasPrevious: { type: Boolean, required: true },
    hasNext: { type: Boolean, required: true }
});

const emit = defineEmits(['previous', 'next']);
const { t } = useI18n();

function showPrevious() {
    emit('previous');
}

function showNext() {
    emit('next');
}
</script>

<template>
    <div class="pagination">
        <button type="button" class="button" :disabled="!hasPrevious" @click="showPrevious">{{ t('queue.previousPage') }}</button>
        <span class="pagination__label mono">{{ label }}</span>
        <button type="button" class="button" :disabled="!hasNext" @click="showNext">{{ t('queue.nextPage') }}</button>
    </div>
</template>

<style scoped>
.pagination {
    padding: 10px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    border-top: 1px solid var(--color-border);
}

.pagination__label {
    font-size: 13px;
    color: var(--color-muted);
}
</style>
