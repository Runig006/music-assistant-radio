<script setup>
import { useI18n } from 'vue-i18n';
import { formatErrorDetail } from '../formatting.js';
import { useToastStore } from '../stores/toasts.js';
import AppIcon from './AppIcon.vue';

const TITLE_KEYS = {
    404: 'toast.notFound',
    409: 'toast.conflict',
    422: 'toast.invalid',
    502: 'toast.musicAssistant'
};
const BADGE_COLORS = {
    422: '#7a5af5',
    502: '#c93636'
};
const DEFAULT_BADGE_COLOR = '#c77700';
const SUCCESS_BADGE_COLOR = '#2a9d63';

const toasts = useToastStore();
const { t } = useI18n();

function getToastTitle(toast) {
    if (toast.isSuccess) {
        return t('toast.done');
    }
    const titleKey = TITLE_KEYS[toast.statusCode];
    if (titleKey === undefined) {
        return t('toast.error');
    } else {
        return t(titleKey);
    }
}

function getBadgeText(toast) {
    return toast.isSuccess ? 'OK' : String(toast.statusCode);
}

function getBadgeColor(toast) {
    if (toast.isSuccess) {
        return SUCCESS_BADGE_COLOR;
    }
    const color = BADGE_COLORS[toast.statusCode];
    if (color === undefined) {
        return DEFAULT_BADGE_COLOR;
    } else {
        return color;
    }
}
</script>

<template>
    <div class="toast-stack" aria-live="polite">
        <div v-for="toast in toasts.toasts" :key="toast.id" class="toast" role="status">
            <span class="toast__badge mono" :style="{ background: getBadgeColor(toast) }">{{ getBadgeText(toast) }}</span>
            <div class="toast__text">
                <strong>{{ getToastTitle(toast) }}</strong>
                <span class="toast__detail">{{ formatErrorDetail(toast.detail) }}</span>
            </div>
            <button type="button" class="toast__close" :aria-label="t('toast.close')" @click="toasts.dismissToast(toast.id)">
                <AppIcon name="close" :size="16" />
            </button>
        </div>
    </div>
</template>

<style scoped>
.toast-stack {
    position: fixed;
    right: 16px;
    bottom: 16px;
    left: 16px;
    z-index: 60;
    display: flex;
    flex-direction: column;
    align-items: flex-end;
    gap: 8px;
    pointer-events: none;
}

.toast {
    width: min(420px, 100%);
    padding: 12px;
    display: flex;
    align-items: flex-start;
    gap: 10px;
    border-radius: 14px;
    background: var(--color-toast-bg);
    color: var(--color-toast-fg);
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.4);
    pointer-events: auto;
    animation: toast-in 0.26s cubic-bezier(0.2, 0.8, 0.2, 1);
}

.toast__badge {
    flex-shrink: 0;
    padding: 2px 7px;
    border-radius: 6px;
    color: #ffffff;
    font-size: 13px;
}

.toast__text {
    flex-grow: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
    font-size: 14px;
}

.toast__detail {
    white-space: pre-line;
    overflow-wrap: anywhere;
}

.toast__close {
    flex-shrink: 0;
    width: 28px;
    height: 28px;
    display: flex;
    align-items: center;
    justify-content: center;
    border: 0;
    border-radius: 8px;
    background: transparent;
}

@keyframes toast-in {
    from {
        opacity: 0;
        transform: translateY(20px) scale(0.96);
    }
}
</style>
