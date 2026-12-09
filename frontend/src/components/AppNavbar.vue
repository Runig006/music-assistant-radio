<template>
    <header class="navbar">
        <div class="navbar__content">
            <button type="button" class="icon-button" :aria-label="t('menu.open')" :aria-expanded="isMenuOpen" @click="openMenu">
                <AppIcon name="menu" />
            </button>
            <span class="navbar__logo">
                <AppIcon name="radio" :size="18" />
            </span>
            <span class="navbar__title">{{ t('app.title') }}</span>
        </div>
    </header>
</template>

<script setup>
import { useI18n } from 'vue-i18n';
import AppIcon from './AppIcon.vue';

defineProps({
    isMenuOpen: { type: Boolean, required: true }
});

const emit = defineEmits(['open-menu']);
const { t } = useI18n();

function openMenu() {
    emit('open-menu');
}
</script>
