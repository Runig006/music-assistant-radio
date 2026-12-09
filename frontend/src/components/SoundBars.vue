<template>
    <div
        class="sound-bars"
        :class="{ 'sound-bars--playing': isPlaying, 'sound-bars--idle': !hasSong }"
        aria-hidden="true"
    >
        <span v-for="bar in bars" :key="bar.index" class="sound-bars__bar" :style="bar.style"></span>
    </div>
</template>

<script setup>
//Behind the radio card. Simulated: Music Assistant gives no audio levels
const BAR_COUNT = 40;
//Each bar picks one of these movements and a speed of its own, so they never move in step
const BAR_ANIMATIONS = ['sound-bar-a', 'sound-bar-b', 'sound-bar-c'];
const bars = createBars();

defineProps({
    isPlaying: { type: Boolean, required: true },
    hasSong: { type: Boolean, required: true }
});

function createBars() {
    const result = [];
    for (let index = 0; index < BAR_COUNT; index++) {
        result.push({
            index: index,
            style: {
                height: Math.round(85 - 55 * (index / (BAR_COUNT - 1)) + 10 * Math.sin(index * 1.7)) + '%',
                animationName: BAR_ANIMATIONS[index % BAR_ANIMATIONS.length],
                animationDuration: Math.round(420 + Math.random() * 680) + 'ms',
                animationDelay: -Math.round(Math.random() * 1000) + 'ms'
            }
        });
    }
    return result;
}
</script>
