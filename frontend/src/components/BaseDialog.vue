<script setup>
import { onMounted, ref, useId } from 'vue';
import { useI18n } from 'vue-i18n';
import AppIcon from './AppIcon.vue';

//A window over the page: centred on wide screens, a sheet from the bottom on phones
defineProps({
    title: { type: String, required: true }
});

const emit = defineEmits(['close']);
const { t } = useI18n();
const panelElement = ref(null);
const titleId = useId();

onMounted(focusPanel);

function focusPanel() {
    panelElement.value.focus();
}

function closeDialog() {
    emit('close');
}
</script>

<template>
    <div class="dialog" @keydown.esc="closeDialog">
        <div class="dialog__overlay" @click="closeDialog"></div>
        <div ref="panelElement" class="dialog__panel" role="dialog" aria-modal="true" :aria-labelledby="titleId" tabindex="-1">
            <div class="dialog__header">
                <h2 :id="titleId" class="dialog__title">{{ title }}</h2>
                <button type="button" class="icon-button icon-button--small" :aria-label="t('speakerSheet.close')" @click="closeDialog">
                    <AppIcon name="close" :size="18" />
                </button>
            </div>
            <slot></slot>
        </div>
    </div>
</template>

<style scoped>
.dialog {
    position: fixed;
    inset: 0;
    z-index: 50;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 16px;
}

.dialog__overlay {
    position: absolute;
    inset: 0;
    background: rgba(0, 0, 0, 0.6);
}

.dialog__panel {
    position: relative;
    width: min(440px, 100%);
    max-height: calc(100vh - 32px);
    overflow-y: auto;
    padding: 18px;
    display: flex;
    flex-direction: column;
    gap: 14px;
    border-radius: 20px;
    border: 1px solid var(--color-border);
    background: var(--color-surface);
    outline: none;
    animation: dialog-pop 0.22s cubic-bezier(0.2, 0.8, 0.2, 1);
}

.dialog__header {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 12px;
}

.dialog__title {
    font-size: 18px;
    overflow-wrap: anywhere;
}

@keyframes dialog-pop {
    from {
        opacity: 0;
        transform: scale(0.94);
    }
}

@media (max-width: 699px) {
    .dialog {
        align-items: flex-end;
        padding: 0;
    }

    .dialog__panel {
        width: 100%;
        border-radius: 20px 20px 0 0;
        animation-name: dialog-slide-up;
    }
}

@keyframes dialog-slide-up {
    from {
        transform: translateY(100%);
    }
}
</style>
