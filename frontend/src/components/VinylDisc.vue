<template>
    <div class="vinyl">
        <svg class="vinyl__disc" :class="{ 'vinyl__disc--spinning': isSpinning }" width="66" height="66" viewBox="0 0 64 64" aria-hidden="true">
            <circle cx="32" cy="32" r="31" class="vinyl__body"></circle>
            <circle cx="32" cy="32" r="26" class="vinyl__groove" stroke-width="1"></circle>
            <circle cx="32" cy="32" r="21" class="vinyl__groove" stroke-width="1"></circle>
            <circle cx="32" cy="32" r="16" class="vinyl__groove" stroke-width="1"></circle>
            <path d="M14 20a22 22 0 0 1 10-8" class="vinyl__shine" stroke-width="2.5" stroke-linecap="round"></path>
            <circle cx="32" cy="32" r="11" class="vinyl__label"></circle>
            <circle cx="32" cy="32" r="2.5" class="vinyl__hole"></circle>
        </svg>
    </div>
</template>

<script setup>
defineProps({
    isSpinning: { type: Boolean, required: true }
});
</script>
