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

<style scoped>
.queue-row {
    display: flex;
    align-items: center;
    border-radius: 10px;
}

.queue-row--current {
    background: color-mix(in srgb, var(--radio-color) 14%, transparent);
}

.queue-row__play {
    flex-grow: 1;
    min-width: 0;
    min-height: 48px;
    padding: 6px 10px;
    display: flex;
    align-items: center;
    gap: 12px;
    border: 0;
    background: transparent;
    text-align: left;
}

.queue-row__position {
    width: 22px;
    flex-shrink: 0;
    font-size: 13px;
    color: var(--color-muted);
}

.queue-row--current .queue-row__position,
.queue-row--current .queue-row__title {
    color: var(--radio-color);
}

.queue-row__text {
    flex-grow: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
}

.queue-row__title,
.queue-row__artists {
    overflow: hidden;
    white-space: nowrap;
    text-overflow: ellipsis;
}

.queue-row__title {
    font-weight: 500;
}

.queue-row--current .queue-row__title {
    font-weight: 700;
}

.queue-row__artists,
.queue-row__duration {
    font-size: 13px;
    color: var(--color-muted);
}

.queue-row__remove {
    width: 44px;
    height: 44px;
    flex-shrink: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    border: 0;
    border-radius: 10px;
    background: transparent;
    color: var(--color-muted);
}
</style>
