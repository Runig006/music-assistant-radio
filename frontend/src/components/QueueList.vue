<script setup>
import { computed } from 'vue';
import { useI18n } from 'vue-i18n';
import { QUEUE_PAGE_SIZE, useQueueStore } from '../stores/queue.js';
import PaginationBar from './PaginationBar.vue';
import QueueItemRow from './QueueItemRow.vue';

const queue = useQueueStore();
const { t } = useI18n();

const pageCount = computed(function () {
    return Math.max(1, Math.ceil(queue.totalItems / QUEUE_PAGE_SIZE));
});

const rangeLabel = computed(function () {
    const first = queue.page * QUEUE_PAGE_SIZE + 1;
    const last = Math.min(queue.totalItems, first + QUEUE_PAGE_SIZE - 1);
    return t('queue.range', { first: first, last: last, total: queue.totalItems });
});

function showPreviousPage() {
    return queue.showQueuePage(queue.page - 1);
}

function showNextPage() {
    return queue.showQueuePage(queue.page + 1);
}

function playItem(index) {
    return queue.playQueueIndex(index);
}

function removeItem(queueItemId) {
    return queue.deleteQueueItem(queueItemId);
}
</script>

<template>
    <div class="queue-list">
        <div class="queue-list__header">
            <h2 class="queue-list__title">{{ t('queue.title') }}</h2>
            <span class="queue-list__count">{{ t('queue.count', queue.totalItems) }}</span>
        </div>
        <ol v-if="queue.items.length > 0" class="queue-list__items">
            <QueueItemRow
                v-for="item in queue.items"
                :key="item.queue_item_id"
                :item="item"
                :is-current="item.index === queue.currentIndex"
                @play="playItem"
                @remove="removeItem"
            />
        </ol>
        <p v-else class="queue-list__empty">{{ t('queue.empty') }}</p>
        <PaginationBar
            v-if="pageCount > 1"
            :label="rangeLabel"
            :has-previous="queue.page > 0"
            :has-next="queue.page < pageCount - 1"
            @previous="showPreviousPage"
            @next="showNextPage"
        />
    </div>
</template>

<style scoped>
.queue-list {
    padding: 8px;
    border-radius: 18px;
    border: 1px solid var(--color-border);
    background: var(--color-surface);
}

.queue-list__header {
    padding: 8px 10px;
    display: flex;
    align-items: center;
    justify-content: space-between;
}

.queue-list__title {
    font-size: 17px;
}

.queue-list__count {
    font-size: 13px;
    color: var(--color-muted);
}

.queue-list__items {
    margin: 0;
    padding: 0;
    list-style: none;
}

.queue-list__empty {
    padding: 16px 10px;
    color: var(--color-muted);
}
</style>
