<script setup>
//A text that does not fit slides back and forth, like the display of a radio. The distance comes from
//the container width (cqw) minus the text width, so nothing is measured
defineProps({
    text: { type: String, required: true }
});
</script>

<template>
    <div class="marquee">
        <span class="marquee__text">{{ text }}</span>
    </div>
</template>

<style scoped>
.marquee {
    min-width: 0;
    overflow: hidden;
    white-space: nowrap;
    container-type: inline-size;
}

.marquee__text {
    display: inline-block;
    padding-right: 2px;
    animation: marquee-slide 12s linear infinite alternate;
}

@keyframes marquee-slide {
    0%,
    20% {
        transform: translateX(0);
    }
    80%,
    100% {
        transform: translateX(min(0px, calc(100cqw - 100%)));
    }
}
</style>
