<script setup>
defineProps({
    isOn: { type: Boolean, required: true },
    label: { type: String, required: true },
    color: { type: String, default: '#2fb67a' }
});

const emit = defineEmits(['toggle']);

function toggle() {
    emit('toggle');
}
</script>

<template>
    <button
        type="button"
        role="switch"
        class="toggle-switch"
        :class="{ 'toggle-switch--on': isOn }"
        :style="{ '--switch-color': color }"
        :aria-checked="isOn"
        :aria-label="label"
        @click="toggle"
    >
        <span class="toggle-switch__knob"></span>
    </button>
</template>

<style scoped>
.toggle-switch {
    width: 48px;
    height: 28px;
    flex-shrink: 0;
    padding: 3px;
    display: flex;
    border: 0;
    border-radius: 99px;
    background: var(--color-track-off);
    transition: background 0.2s ease;
}

.toggle-switch--on {
    background: var(--switch-color);
}

.toggle-switch__knob {
    width: 22px;
    height: 22px;
    border-radius: 50%;
    background: #ffffff;
    transition: transform 0.2s ease;
}

.toggle-switch--on .toggle-switch__knob {
    transform: translateX(20px);
}
</style>
