<template>
    <li class="queue-row" :class="{ 'queue-row--current': isCurrent }" :aria-current="isCurrent">
        <button type="button" class="queue-row__play" :aria-label="t('queue.play', { name: title })" @click="playItem">
            <span class="queue-row__position mono">
                <AppIcon v-if="isCurrent" name="play" :size="14" />
                <template v-else>{{ item.index + 1 }}</template>
            </span>
            <span class="queue-row__text">
                <span class="queue-row__title">{{ title }}</span>
                <span class="queue-row__artists">{{ getQueueItemArtists(item) }}</span>
            </span>
            <span class="queue-row__duration mono">{{ formatDuration(item.duration) }}</span>
        </button>
        <button type="button" class="queue-row__remove" :aria-label="t('queue.remove', { name: title })" @click="removeItem">
            <AppIcon name="close" :size="16" />
        </button>
    </li>
</template>

<script setup>
import { computed } from 'vue';
import { useI18n } from 'vue-i18n';
import { formatDuration, getQueueItemArtists, getQueueItemTitle } from '../formatting.js';
import AppIcon from './AppIcon.vue';

const props = defineProps({
    item: { type: Object, required: true },
    isCurrent: { type: Boolean, required: true }
});

const emit = defineEmits(['play', 'remove']);
const { t } = useI18n();

const title = computed(function () {
    return getQueueItemTitle(props.item);
});

function playItem() {
    emit('play', props.item.index);
}

function removeItem() {
    emit('remove', props.item.queue_item_id);
}
</script>
