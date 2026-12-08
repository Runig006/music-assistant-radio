<script setup>
import { computed } from 'vue';
import backgroundImage from '../assets/background.jpg';
import { getRadioColor } from '../formatting.js';
import { useRadioStore } from '../stores/radios.js';

//Where the four lights sit, in % of the screen, and their size in vmax
const LIGHT_SPOTS = [
    { x: 18, y: 22, size: 70 },
    { x: 84, y: 16, size: 60 },
    { x: 70, y: 88, size: 76 },
    { x: 28, y: 94, size: 56 }
];
//The colours of the lights while no radio plays
const CALM_COLORS = ['#f5a524', '#2dd4bf', '#ff7a6b', '#a78bfa'];
//Furthest a light drifts from its spot, in vw and vh
const DRIFT_RANGE_X = 18;
const DRIFT_RANGE_Y = 14;
const RING_COUNT = 5;

const radios = useRadioStore();
//Each light gets its own path once, so they do not move in step
const lightDrifts = createLightDrifts();

const playingColors = computed(function () {
    const colors = [];
    for (const radio of radios.radios) {
        if (radio.state === 'playing') {
            colors.push(getRadioColor(radio.id));
        }
    }
    return colors;
});

const lights = computed(function () {
    const result = [];
    for (let index = 0; index < LIGHT_SPOTS.length; index++) {
        result.push({ index: index, style: getLightStyle(index) });
    }
    return result;
});

const ringColor = computed(function () {
    if (playingColors.value.length === 0) {
        return '#ffffff';
    } else {
        return playingColors.value[0];
    }
});

function createLightDrifts() {
    const drifts = [];
    for (let index = 0; index < LIGHT_SPOTS.length; index++) {
        drifts.push({
            '--drift-1': getRandomDrift(),
            '--drift-2': getRandomDrift(),
            '--drift-3': getRandomDrift(),
            animationDuration: (38 + index * 7) + 's',
            animationDelay: (-index * 9) + 's'
        });
    }
    return drifts;
}

function getRandomDrift() {
    const x = (Math.random() * 2 - 1) * DRIFT_RANGE_X;
    const y = (Math.random() * 2 - 1) * DRIFT_RANGE_Y;
    const scale = 0.85 + Math.random() * 0.35;
    return 'translate(' + x.toFixed(1) + 'vw, ' + y.toFixed(1) + 'vh) scale(' + scale.toFixed(2) + ')';
}

//The lights take the colours of the radios that play; when none plays everything calms down
function getLightStyle(index) {
    const spot = LIGHT_SPOTS[index];
    const isPlaying = playingColors.value.length > 0;
    let color;
    if (isPlaying) {
        color = playingColors.value[index % playingColors.value.length];
    } else {
        color = CALM_COLORS[index];
    }
    const style = Object.assign({}, lightDrifts[index]);
    style.left = 'calc(' + spot.x + '% - ' + spot.size / 2 + 'vmax)';
    style.top = 'calc(' + spot.y + '% - ' + spot.size / 2 + 'vmax)';
    style.width = spot.size + 'vmax';
    style.height = spot.size + 'vmax';
    style.background = 'radial-gradient(circle, ' + color + ' 0%, transparent 62%)';
    style.opacity = isPlaying ? 0.42 : 0.14;
    return style;
}

function getRingStyle(ringNumber) {
    return { animationDelay: (-(ringNumber - 1) * 1.4) + 's' };
}
</script>

<template>
    <div class="background" aria-hidden="true">
        <img class="background__image" :src="backgroundImage" alt="">
        <div v-for="light in lights" :key="light.index" class="background__light" :style="light.style"></div>
        <div class="background__rings" :class="{ 'background__rings--visible': playingColors.length > 0 }" :style="{ '--ring-color': ringColor }">
            <div v-for="ringNumber in RING_COUNT" :key="ringNumber" class="background__ring" :style="getRingStyle(ringNumber)"></div>
        </div>
    </div>
</template>

<style scoped>
.background {
    position: fixed;
    inset: 0;
    z-index: -1;
    overflow: hidden;
    pointer-events: none;
    background: #090a10;
}

.background__image {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    object-fit: cover;
}

.background__light {
    position: absolute;
    border-radius: 50%;
    transition: opacity 2.5s ease;
    animation-name: light-drift;
    animation-iteration-count: infinite;
    animation-direction: alternate;
    animation-timing-function: ease-in-out;
}

.background__rings {
    position: absolute;
    left: -6vmax;
    bottom: -6vmax;
    opacity: 0;
    transition: opacity 2s ease;
}

.background__rings--visible {
    opacity: 1;
}

.background__ring {
    position: absolute;
    left: -12vmax;
    top: -12vmax;
    width: 24vmax;
    height: 24vmax;
    border-radius: 50%;
    border: 2px solid color-mix(in srgb, var(--ring-color) 40%, transparent);
    opacity: 0;
    animation: ring-wave 7s cubic-bezier(0.2, 0.6, 0.4, 1) infinite;
}

@keyframes light-drift {
    0% {
        transform: translate(0, 0) scale(1);
    }
    33% {
        transform: var(--drift-1);
    }
    66% {
        transform: var(--drift-2);
    }
    100% {
        transform: var(--drift-3);
    }
}

@keyframes ring-wave {
    0% {
        transform: scale(0.3);
        opacity: 0;
    }
    12% {
        transform: scale(1.2);
        opacity: 0.55;
    }
    100% {
        transform: scale(7);
        opacity: 0;
    }
}
</style>
