<script setup>
import { useI18n } from 'vue-i18n';
import AppIcon from './AppIcon.vue';

const emit = defineEmits(['close']);
const { t } = useI18n();

function closeMenu() {
    emit('close');
}
</script>

<template>
    <div class="menu" @keydown.esc="closeMenu">
        <div class="menu__overlay" @click="closeMenu"></div>
        <nav class="menu__drawer">
            <div class="menu__header">
                <span class="menu__title">{{ t('app.title') }}</span>
                <button type="button" class="icon-button" :aria-label="t('menu.close')" @click="closeMenu">
                    <AppIcon name="close" />
                </button>
            </div>
            <RouterLink :to="{ name: 'home' }" class="menu__link" exact-active-class="menu__link--active" @click="closeMenu">
                <AppIcon name="home" :size="18" />{{ t('menu.home') }}
            </RouterLink>
            <RouterLink :to="{ name: 'settings' }" class="menu__link" exact-active-class="menu__link--active" @click="closeMenu">
                <AppIcon name="settings" :size="18" />{{ t('menu.settings') }}
            </RouterLink>
        </nav>
    </div>
</template>

<style scoped>
.menu {
    position: fixed;
    inset: 0;
    z-index: 40;
}

.menu__overlay {
    position: absolute;
    inset: 0;
    background: rgba(0, 0, 0, 0.55);
}

.menu__drawer {
    position: absolute;
    top: 0;
    bottom: 0;
    left: 0;
    width: min(300px, 85vw);
    padding: 12px;
    display: flex;
    flex-direction: column;
    gap: 6px;
    background: var(--color-surface);
    border-right: 1px solid var(--color-border);
    animation: menu-slide-in 0.26s cubic-bezier(0.2, 0.8, 0.2, 1);
}

.menu__header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 8px;
}

.menu__title {
    font-family: var(--font-display);
    font-size: 17px;
}

.menu__link {
    min-height: 48px;
    padding: 0 14px;
    display: flex;
    align-items: center;
    gap: 10px;
    border-radius: 12px;
    color: var(--color-text);
    font-weight: 600;
    text-decoration: none;
}

.menu__link--active {
    background: var(--color-accent);
    color: var(--color-on-accent);
}

@keyframes menu-slide-in {
    from {
        transform: translateX(-100%);
    }
}
</style>
