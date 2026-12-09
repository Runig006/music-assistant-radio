<template>
    <button
        type="button"
        role="switch"
        class="toggle-switch"
        :class="{ 'toggle-switch--on': isOn }"
        :aria-checked="isOn"
        :aria-label="label"
        @click="toggle"
    >
        <span class="toggle-switch__knob"></span>
    </button>
</template>

<script setup>
defineProps({
    isOn: { type: Boolean, required: true },
    label: { type: String, required: true }
});

const emit = defineEmits(['toggle']);

function toggle() {
    emit('toggle');
}
</script>
