<script setup>
import { computed } from 'vue';
import { useI18n } from 'vue-i18n';
import { FREE_ZONE, useSpeakerDragStore } from '../stores/speakerDrag.js';
import { useSpeakerStore } from '../stores/speakers.js';
import SpeakerRow from './SpeakerRow.vue';

//The free speakers are not in any radio: they take the colour of the app
const FREE_SPEAKER_COLOR = '#f5a524';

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
            <SpeakerRow v-for="speaker in speakers.freeSpeakers" :key="speaker.id" :speaker="speaker" :color="FREE_SPEAKER_COLOR" @open="openSpeaker" />
            <p v-if="speakers.freeSpeakers.length === 0" class="free-speakers__none">{{ t('freeSpeakers.none') }}</p>
        </template>
    </aside>
</template>

<style scoped>
.free-speakers {
    flex: 1 1 300px;
    min-width: 0;
    padding: 14px;
    display: flex;
    flex-direction: column;
    gap: 8px;
    border-radius: 18px;
}

.free-speakers--droppable {
    border-style: dashed;
    border-color: var(--color-muted);
}

.free-speakers--over {
    border-style: solid;
    border-color: var(--color-accent);
}

.free-speakers__title {
    font-size: 17px;
}

.free-speakers__hint {
    margin: 2px 0 4px;
    font-size: 13px;
    color: var(--color-muted);
}

.free-speakers__none {
    padding: 6px 2px;
    font-size: 14px;
    color: var(--color-muted);
}
</style>
