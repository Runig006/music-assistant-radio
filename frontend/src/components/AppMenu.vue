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

<script setup>
import { useI18n } from 'vue-i18n';
import AppIcon from './AppIcon.vue';

const emit = defineEmits(['close']);
const { t } = useI18n();

function closeMenu() {
    emit('close');
}
</script>
