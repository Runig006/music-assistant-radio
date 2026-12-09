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
