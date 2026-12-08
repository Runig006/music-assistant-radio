<script setup>
defineProps({
    color: { type: String, required: true },
    isSpinning: { type: Boolean, required: true }
});
</script>

<template>
    <div class="vinyl" :style="{ '--vinyl-color': color }">
        <svg class="vinyl__disc" :class="{ 'vinyl__disc--spinning': isSpinning }" width="66" height="66" viewBox="0 0 64 64" aria-hidden="true">
            <circle cx="32" cy="32" r="31" fill="#121318"></circle>
            <circle cx="32" cy="32" r="26" fill="none" stroke="#2a2c36" stroke-width="1"></circle>
            <circle cx="32" cy="32" r="21" fill="none" stroke="#2a2c36" stroke-width="1"></circle>
            <circle cx="32" cy="32" r="16" fill="none" stroke="#2a2c36" stroke-width="1"></circle>
            <path d="M14 20a22 22 0 0 1 10-8" fill="none" stroke="#ffffff" stroke-opacity="0.18" stroke-width="2.5" stroke-linecap="round"></path>
            <circle cx="32" cy="32" r="11" :fill="color"></circle>
            <circle cx="32" cy="32" r="2.5" fill="#121318"></circle>
        </svg>
    </div>
</template>

<style scoped>
.vinyl {
    width: 80px;
    height: 80px;
    flex-shrink: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 16px;
    background: color-mix(in srgb, var(--vinyl-color) 17%, transparent);
}

.vinyl__disc {
    animation: vinyl-spin 3.6s linear infinite;
    animation-play-state: paused;
}

.vinyl__disc--spinning {
    animation-play-state: running;
}

@keyframes vinyl-spin {
    to {
        transform: rotate(360deg);
    }
}
</style>
