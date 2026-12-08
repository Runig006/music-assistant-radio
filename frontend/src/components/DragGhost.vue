<script setup>
import { computed } from 'vue';
import { useI18n } from 'vue-i18n';
import { getSpeakerName } from '../formatting.js';
import { useRadioStore } from '../stores/radios.js';
import { FREE_ZONE, getRadioZone, useSpeakerDragStore } from '../stores/speakerDrag.js';

const drag = useSpeakerDragStore();
const radios = useRadioStore();
const { t } = useI18n();

//Where the speaker would go if dropped now; empty over nothing valid
const targetLabel = computed(function () {
    const zone = drag.overZone;
    if (!drag.isValidZone(zone)) {
        return '';
    }
    if (zone === FREE_ZONE) {
        return t('dragGhost.target', { name: t('dragGhost.free') });
    }
    for (const radio of radios.radios) {
        if (getRadioZone(radio.id) === zone) {
            return t('dragGhost.target', { name: radio.name });
        }
    }
    return '';
});
</script>

<template>
    <div v-if="drag.draggedSpeaker !== null" class="drag-ghost" :style="{ left: drag.pointerX + 'px', top: drag.pointerY + 'px' }">
        <strong>{{ getSpeakerName(drag.draggedSpeaker) }}</strong>
        <span v-if="targetLabel !== ''" class="drag-ghost__target">{{ targetLabel }}</span>
    </div>
</template>

<style scoped>
.drag-ghost {
    position: fixed;
    z-index: 70;
    padding: 8px 12px;
    display: flex;
    flex-direction: column;
    border-radius: 12px;
    background: var(--color-accent);
    color: var(--color-on-accent);
    font-size: 14px;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.5);
    transform: translate(12px, 12px) rotate(-2deg);
    pointer-events: none;
}

.drag-ghost__target {
    font-size: 12px;
    font-weight: 600;
}
</style>
