<template>
    <aside
        class="free-speakers panel"
        :class="{ 'free-speakers--droppable': canDropHere, 'free-speakers--over': drag.isOverValidZone(FREE_ZONE) }"
        :data-drop="FREE_ZONE"
    >
        <div>
            <h2 class="free-speakers__title">{{ t('freeSpeakers.title') }}</h2>
            <p class="free-speakers__hint">{{ canDropHere ? t('freeSpeakers.dropHint') : t('freeSpeakers.hint') }}</p>
        </div>
        <template v-if="!drag.isCompact">
            <SpeakerRow v-for="speaker in speakers.freeSpeakers" :key="speaker.id" :speaker="speaker" @open="openSpeaker" />
            <p v-if="speakers.freeSpeakers.length === 0" class="free-speakers__none">{{ t('freeSpeakers.none') }}</p>
        </template>
    </aside>
</template>

<script setup>
import { computed } from 'vue';
import { useI18n } from 'vue-i18n';
import { FREE_ZONE, useSpeakerDragStore } from '../stores/speakerDrag.js';
import { useSpeakerStore } from '../stores/speakers.js';
import SpeakerRow from './SpeakerRow.vue';

const emit = defineEmits(['open-speaker']);
const drag = useSpeakerDragStore();
const speakers = useSpeakerStore();
const { t } = useI18n();

const canDropHere = computed(function () {
    return drag.isValidZone(FREE_ZONE);
});

function openSpeaker(speakerId) {
    emit('open-speaker', speakerId);
}
</script>
