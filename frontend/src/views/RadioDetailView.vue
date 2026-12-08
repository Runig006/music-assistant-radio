<script setup>
import { computed, watch } from 'vue';
import { useI18n } from 'vue-i18n';
import AppIcon from '../components/AppIcon.vue';
import NowPlaying from '../components/NowPlaying.vue';
import QueueList from '../components/QueueList.vue';
import SeekBar from '../components/SeekBar.vue';
import SongSearch from '../components/SongSearch.vue';
import TransportControls from '../components/TransportControls.vue';
import { handleAppError } from '../errors.js';
import { getRadioColor } from '../formatting.js';
import { useConnectionStore } from '../stores/connection.js';
import { useQueueStore } from '../stores/queue.js';
import { useRadioStore } from '../stores/radios.js';
import { useToastStore } from '../stores/toasts.js';

//The state above the title; a radio whose group Music Assistant has not loaded has none
const STATE_LABEL_KEYS = {
    playing: 'nowPlaying.state.playing',
    paused: 'nowPlaying.state.paused',
    idle: 'nowPlaying.state.idle',
    unknown: 'nowPlaying.state.unknown'
};

const props = defineProps({
    radioId: { type: Number, required: true }
});

const connection = useConnectionStore();
const queue = useQueueStore();
const radios = useRadioStore();
const toasts = useToastStore();
const { t } = useI18n();

//undefined until the radios arrive, and for a radio that does not exist
const radio = computed(function () {
    return radios.findRadio(props.radioId);
});

const stateLabel = computed(function () {
    if (!radio.value.available) {
        return t('nowPlaying.state.unavailable');
    } else {
        return t(STATE_LABEL_KEYS[radio.value.state]);
    }
});

watch(function () {
    return props.radioId;
}, openQueue, { immediate: true });
watch(function () {
    return connection.refreshCount;
}, refreshQueue);

//Started by the route and by the refresh timer, not by a click: Vue does not catch what fails here
async function openQueue() {
    try {
        await queue.openRadioQueue(props.radioId);
    } catch (error) {
        handleAppError(error);
    }
}

async function refreshQueue() {
    try {
        await queue.fetchQueuePage();
    } catch (error) {
        handleAppError(error);
    }
}

async function syncRadio() {
    await radios.syncRadio(props.radioId);
    toasts.showSuccess(t('detail.synced', { name: radio.value.name }));
}
</script>

<template>
    <section v-if="radio !== undefined" class="detail" :style="{ '--radio-color': getRadioColor(radio.id) }">
        <div class="detail__header">
            <RouterLink :to="{ name: 'home' }" class="icon-button detail__back" :aria-label="t('detail.back')">
                <AppIcon name="back" />
            </RouterLink>
            <h1 class="page-title detail__title">
                {{ radio.name }}
                <span class="detail__suffix">{{ t('detail.queueSuffix') }}</span>
            </h1>
            <button type="button" class="button" @click="syncRadio">
                <AppIcon name="sync" :size="18" />
                {{ t('detail.sync') }}
            </button>
        </div>
        <div class="detail__layout">
            <div class="detail__side">
                <div class="detail__player panel">
                    <NowPlaying :radio="radio">
                        <template #label>
                            <span class="detail__state" :class="{ 'detail__state--playing': radio.state === 'playing' }">{{ stateLabel }}</span>
                        </template>
                    </NowPlaying>
                    <SeekBar :radio="radio" :color="getRadioColor(radio.id)" />
                    <TransportControls class="detail__transport" :radio="radio" :color="getRadioColor(radio.id)" />
                </div>
                <SongSearch />
            </div>
            <QueueList class="detail__queue" />
        </div>
    </section>
    <p v-else-if="connection.refreshCount > 0" class="muted">{{ t('detail.notFound') }}</p>
</template>

<style scoped>
.detail {
    display: flex;
    flex-direction: column;
    gap: 18px;
    animation: detail-in 0.42s cubic-bezier(0.2, 0.8, 0.2, 1);
}

.detail__header {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px;
}

.detail__back {
    color: var(--color-text);
}

.detail__title {
    flex-grow: 1;
    min-width: 0;
    overflow-wrap: anywhere;
}

.detail__suffix {
    color: var(--color-muted);
}

.detail__layout {
    display: flex;
    flex-wrap: wrap;
    align-items: flex-start;
    gap: 18px;
}

.detail__side {
    flex: 1 1 320px;
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 16px;
}

.detail__player {
    padding: 16px;
    display: flex;
    flex-direction: column;
    gap: 14px;
    border-radius: 18px;
}

.detail__state {
    display: block;
    font-size: 13px;
    font-weight: 600;
    color: var(--color-muted);
}

.detail__state--playing {
    color: var(--color-success-fg);
}

.detail__transport {
    justify-content: center;
}

.detail__queue {
    flex: 2 1 420px;
    min-width: 0;
}

@keyframes detail-in {
    from {
        opacity: 0;
        transform: translateY(14px);
    }
}
</style>
