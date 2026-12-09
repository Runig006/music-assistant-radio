<template>
    <div class="pagination">
        <button type="button" class="button" :disabled="!hasPrevious" @click="showPrevious">{{ t('queue.previousPage') }}</button>
        <span class="pagination__label mono">{{ label }}</span>
        <button type="button" class="button" :disabled="!hasNext" @click="showNext">{{ t('queue.nextPage') }}</button>
    </div>
</template>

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
