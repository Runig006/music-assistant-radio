<template>
    <div v-if="drag.draggedSpeaker !== null" class="drag-ghost" :style="{ left: drag.pointerX + 'px', top: drag.pointerY + 'px' }">
        <strong>{{ getSpeakerName(drag.draggedSpeaker) }}</strong>
        <span v-if="targetLabel !== ''" class="drag-ghost__target">{{ targetLabel }}</span>
    </div>
</template>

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
