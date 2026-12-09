<template>
    <div class="background" aria-hidden="true" :class="{ 'background--playing': playingThemes.length > 0 }">
        <img class="background__image" :src="backgroundImage" alt="">
        <div v-for="light in lights" :key="light.index" class="background__light" :class="light.themeClass" :style="light.style"></div>
        <div class="background__rings" :class="ringTheme">
            <div v-for="ringNumber in RING_COUNT" :key="ringNumber" class="background__ring" :style="getRingStyle(ringNumber)"></div>
        </div>
    </div>
</template>

<script setup>
import { computed } from 'vue';
import backgroundImage from '../assets/background.jpg';
import { RADIO_THEMES, getRadioTheme } from '../formatting.js';
import { useRadioStore } from '../stores/radios.js';

//Where the four lights sit, in % of the screen, and their size in vmax
const LIGHT_SPOTS = [
    { x: 18, y: 22, size: 70 },
    { x: 84, y: 16, size: 60 },
    { x: 70, y: 88, size: 76 },
    { x: 28, y: 94, size: 56 }
];
//Furthest a light drifts from its spot, in vw and vh
const DRIFT_RANGE_X = 18;
const DRIFT_RANGE_Y = 14;
const RING_COUNT = 5;

const radios = useRadioStore();
//Each light gets its own path once, so they do not move in step
const lightDrifts = createLightDrifts();

const playingThemes = computed(function () {
    const themes = [];
    for (const radio of radios.radios) {
        if (radio.state === 'playing') {
            themes.push(getRadioTheme(radio.id));
        }
    }
    return themes;
});

const lights = computed(function () {
    const result = [];
    for (let index = 0; index < LIGHT_SPOTS.length; index++) {
        result.push({ index: index, themeClass: getLightTheme(index), style: getLightStyle(index) });
    }
    return result;
});

const ringTheme = computed(function () {
    if (playingThemes.value.length === 0) {
        return '';
    } else {
        return playingThemes.value[0];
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

//The lights take the themes of the radios that play; while none plays they show the first themes, calmed down
function getLightTheme(index) {
    if (playingThemes.value.length > 0) {
        return playingThemes.value[index % playingThemes.value.length];
    } else {
        return RADIO_THEMES[index];
    }
}

function getLightStyle(index) {
    const spot = LIGHT_SPOTS[index];
    const style = Object.assign({}, lightDrifts[index]);
    style.left = 'calc(' + spot.x + '% - ' + spot.size / 2 + 'vmax)';
    style.top = 'calc(' + spot.y + '% - ' + spot.size / 2 + 'vmax)';
    style.width = spot.size + 'vmax';
    style.height = spot.size + 'vmax';
    return style;
}

function getRingStyle(ringNumber) {
    return { animationDelay: (-(ringNumber - 1) * 1.4) + 's' };
}
</script>
