<template>
    <div class="toast-stack" aria-live="polite">
        <div v-for="toast in toasts.toasts" :key="toast.id" class="toast" role="status">
            <span class="toast__badge mono" :class="getBadgeClass(toast)">{{ getBadgeText(toast) }}</span>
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
const BADGE_CLASSES = {
    422: 'toast__badge--info',
    502: 'toast__badge--danger'
};
const DEFAULT_BADGE_CLASS = 'toast__badge--warning';
const SUCCESS_BADGE_CLASS = 'toast__badge--success';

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

function getBadgeClass(toast) {
    if (toast.isSuccess) {
        return SUCCESS_BADGE_CLASS;
    }
    const badgeClass = BADGE_CLASSES[toast.statusCode];
    if (badgeClass === undefined) {
        return DEFAULT_BADGE_CLASS;
    } else {
        return badgeClass;
    }
}
</script>
