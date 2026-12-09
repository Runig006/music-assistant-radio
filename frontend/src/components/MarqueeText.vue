<template>
    <div class="marquee">
        <span class="marquee__text">{{ text }}</span>
    </div>
</template>

<script setup>
//A text that does not fit slides back and forth, like the display of a radio. The distance comes from
//the container width (cqw) minus the text width, so nothing is measured
defineProps({
    text: { type: String, required: true }
});
</script>
