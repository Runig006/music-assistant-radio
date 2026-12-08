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

<style scoped>
.navbar {
    position: sticky;
    top: 0;
    z-index: 10;
    background: var(--panel-bg);
    backdrop-filter: var(--panel-blur);
    -webkit-backdrop-filter: var(--panel-blur);
    border-bottom: 1px solid var(--color-border);
}

.navbar__content {
    max-width: 1320px;
    margin: 0 auto;
    padding: 10px 16px;
    display: flex;
    align-items: center;
    gap: 10px;
}

.navbar__logo {
    width: 32px;
    height: 32px;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 9px;
    background: var(--color-accent);
    color: var(--color-on-accent);
}

.navbar__title {
    font-family: var(--font-display);
    font-size: 19px;
}
</style>
