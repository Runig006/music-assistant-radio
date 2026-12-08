<script setup>
//Behind the radio card. Simulated: Music Assistant gives no audio levels
const BAR_COUNT = 40;
//Each bar picks one of these movements and a speed of its own, so they never move in step
const BAR_ANIMATIONS = ['sound-bar-a', 'sound-bar-b', 'sound-bar-c'];
const bars = createBars();

defineProps({
    color: { type: String, required: true },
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

<template>
    <div
        class="sound-bars"
        :class="{ 'sound-bars--playing': isPlaying, 'sound-bars--idle': !hasSong }"
        :style="{ '--bar-color': color }"
        aria-hidden="true"
    >
        <span v-for="bar in bars" :key="bar.index" class="sound-bars__bar" :style="bar.style"></span>
    </div>
</template>

<style scoped>
.sound-bars {
    position: absolute;
    inset: 0;
    z-index: -1;
    padding: 0 12px;
    display: flex;
    align-items: flex-end;
    gap: 3px;
    opacity: 0.07;
    transition: opacity 0.6s ease;
    pointer-events: none;
}

.sound-bars--playing {
    opacity: 0.2;
}

.sound-bars--idle {
    opacity: 0;
}

.sound-bars__bar {
    flex: 1 1 0;
    border-radius: 3px 3px 0 0;
    background: var(--bar-color);
    transform-origin: bottom;
    animation-iteration-count: infinite;
    animation-direction: alternate;
    animation-timing-function: ease-in-out;
    animation-play-state: paused;
}

.sound-bars--playing .sound-bars__bar {
    animation-play-state: running;
}

@keyframes sound-bar-a {
    0% {
        transform: scaleY(0.25);
    }
    40% {
        transform: scaleY(1);
    }
    70% {
        transform: scaleY(0.45);
    }
    100% {
        transform: scaleY(0.8);
    }
}

@keyframes sound-bar-b {
    0% {
        transform: scaleY(0.9);
    }
    30% {
        transform: scaleY(0.2);
    }
    65% {
        transform: scaleY(0.7);
    }
    100% {
        transform: scaleY(0.35);
    }
}

@keyframes sound-bar-c {
    0% {
        transform: scaleY(0.5);
    }
    25% {
        transform: scaleY(0.85);
    }
    60% {
        transform: scaleY(0.15);
    }
    100% {
        transform: scaleY(1);
    }
}
</style>
