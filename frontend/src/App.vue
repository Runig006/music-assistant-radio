<script setup>
import { computed, onMounted, ref } from 'vue';
import AppBackground from './components/AppBackground.vue';
import AppMenu from './components/AppMenu.vue';
import AppNavbar from './components/AppNavbar.vue';
import DragGhost from './components/DragGhost.vue';
import OfflineBanner from './components/OfflineBanner.vue';
import ToastStack from './components/ToastStack.vue';
import { useClockStore } from './stores/clock.js';
import { useConnectionStore } from './stores/connection.js';
import { useSpeakerDragStore } from './stores/speakerDrag.js';

const clock = useClockStore();
const connection = useConnectionStore();
const drag = useSpeakerDragStore();
const isMenuOpen = ref(false);

const isDragging = computed(function () {
    return drag.draggedSpeaker !== null;
});

onMounted(startApp);

function startApp() {
    connection.startRefreshing();
    clock.startClock();
}

function openMenu() {
    isMenuOpen.value = true;
}

function closeMenu() {
    isMenuOpen.value = false;
}
</script>

<template>
    <div class="app" :class="{ 'app--dragging': isDragging }">
        <AppBackground />
        <AppNavbar :is-menu-open="isMenuOpen" @open-menu="openMenu" />
        <AppMenu v-if="isMenuOpen" @close="closeMenu" />
        <main class="app__main">
            <OfflineBanner />
            <RouterView />
        </main>
        <DragGhost />
        <ToastStack />
    </div>
</template>

<style scoped>
.app {
    position: relative;
    isolation: isolate;
    min-height: 100vh;
}

.app--dragging {
    user-select: none;
    cursor: grabbing;
}

.app__main {
    max-width: 1320px;
    margin: 0 auto;
    padding: 20px 16px 120px;
}
</style>
