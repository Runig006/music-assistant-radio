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
    connection.connect();
    clock.startClock();
}

function openMenu() {
    isMenuOpen.value = true;
}

function closeMenu() {
    isMenuOpen.value = false;
}
</script>
