<template>
    <svg
        :width="size"
        :height="size"
        viewBox="0 0 24 24"
        :fill="icon.isSolid ? 'currentColor' : 'none'"
        :stroke="icon.isSolid ? 'none' : 'currentColor'"
        stroke-width="2.2"
        stroke-linecap="round"
        stroke-linejoin="round"
        aria-hidden="true"
    >
        <path v-for="path in icon.paths" :key="path" :d="path" />
    </svg>
</template>

<script setup>
import { computed } from 'vue';

//On a 24x24 grid. Line icons are stroked, solid ones are filled
const ICONS = {
    back: { isSolid: false, paths: ['M15 6l-6 6 6 6'] },
    chevron: { isSolid: false, paths: ['M9 6l6 6-6 6'] },
    close: { isSolid: false, paths: ['M6 6l12 12M18 6L6 18'] },
    grip: {
        isSolid: true,
        paths: [
            'M9 4.3a1.7 1.7 0 1 0 0 3.4a1.7 1.7 0 1 0 0-3.4z',
            'M15 4.3a1.7 1.7 0 1 0 0 3.4a1.7 1.7 0 1 0 0-3.4z',
            'M9 10.3a1.7 1.7 0 1 0 0 3.4a1.7 1.7 0 1 0 0-3.4z',
            'M15 10.3a1.7 1.7 0 1 0 0 3.4a1.7 1.7 0 1 0 0-3.4z',
            'M9 16.3a1.7 1.7 0 1 0 0 3.4a1.7 1.7 0 1 0 0-3.4z',
            'M15 16.3a1.7 1.7 0 1 0 0 3.4a1.7 1.7 0 1 0 0-3.4z'
        ]
    },
    home: { isSolid: false, paths: ['M4 11l8-7 8 7M6 9.5V20h12V9.5'] },
    menu: { isSolid: false, paths: ['M4 7h16M4 12h16M4 17h16'] },
    next: { isSolid: true, paths: ['M16 5h2v14h-2zM4 5v14l10.5-7z'] },
    offline: { isSolid: false, paths: ['M2 2l20 20M8.5 16.5a5 5 0 0 1 7 0M5 13a10 10 0 0 1 5.2-2.8M14.7 10.3A10 10 0 0 1 19 13M2 8.8a15 15 0 0 1 4.2-2.7M12 20h.01'] },
    pause: { isSolid: true, paths: ['M6 5h4v14H6zM14 5h4v14h-4z'] },
    pencil: { isSolid: false, paths: ['M4 20h4L19 9l-4-4L4 16z', 'M13.5 6.5l4 4'] },
    play: { isSolid: true, paths: ['M8 5v14l11-7z'] },
    plus: { isSolid: false, paths: ['M12 5v14M5 12h14'] },
    previous: { isSolid: true, paths: ['M6 5h2v14H6zM20 5v14L9.5 12z'] },
    queue: { isSolid: false, paths: ['M4 6h12M4 12h12M4 18h7', 'M16 15l5 3-5 3z'] },
    radio: { isSolid: false, paths: ['M10 12a2 2 0 1 0 4 0a2 2 0 1 0-4 0', 'M16.2 7.8a6 6 0 0 1 0 8.4M7.8 16.2a6 6 0 0 1 0-8.4M19.1 4.9a10 10 0 0 1 0 14.2M4.9 19.1a10 10 0 0 1 0-14.2'] },
    repeat: { isSolid: false, paths: ['M17 2l4 4-4 4', 'M3 11V9a3 3 0 0 1 3-3h15M7 22l-4-4 4-4', 'M21 13v2a3 3 0 0 1-3 3H3'] },
    search: { isSolid: false, paths: ['M4 11a7 7 0 1 0 14 0a7 7 0 1 0-14 0', 'M20 20l-4-4'] },
    settings: {
        isSolid: false,
        paths: [
            'M9 12a3 3 0 1 0 6 0a3 3 0 1 0-6 0',
            'M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06A1.65 1.65 0 0 0 4.68 15a1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06A1.65 1.65 0 0 0 9 4.68a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06A1.65 1.65 0 0 0 19.4 9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z'
        ]
    },
    shuffle: { isSolid: false, paths: ['M16 3h5v5M4 20L21 3M21 16v5h-5M15 15l6 6M4 4l5 5'] },
    speaker: { isSolid: false, paths: ['M7 3h10v18H7z', 'M10 15a2 2 0 1 0 4 0a2 2 0 1 0-4 0', 'M12 7.5v.01'] },
    sync: { isSolid: false, paths: ['M20 11a8 8 0 0 0-14.3-4.9L4 8M4 4v4h4M4 13a8 8 0 0 0 14.3 4.9L20 16M20 20v-4h-4'] },
    trash: { isSolid: false, paths: ['M4 7h16M10 11v6M14 11v6M6 7l1 13h10l1-13M9 7V4h6v3'] },
    volume: { isSolid: false, paths: ['M4 9v6h4l5 4V5L8 9z', 'M16.5 8.5a5 5 0 0 1 0 7'] },
    warning: { isSolid: false, paths: ['M12 3l9.5 17h-19z', 'M12 10v4M12 17.5v.01'] }
};

const props = defineProps({
    name: { type: String, required: true },
    size: { type: Number, default: 20 }
});

const icon = computed(function () {
    return ICONS[props.name];
});
</script>
