<template>
    <div class="now-playing">
        <VinylDisc :is-spinning="radio.state === 'playing'" />
        <div class="now-playing__text">
            <slot name="label"></slot>
            <template v-if="radio.current_item !== null">
                <MarqueeText class="now-playing__title mono" :text="getQueueItemTitle(radio.current_item)" />
                <MarqueeText class="now-playing__subtitle" :text="subtitle" />
            </template>
            <p v-else class="muted">{{ emptyText }}</p>
        </div>
    </div>
</template>

<script setup>
import { computed } from 'vue';
import { useI18n } from 'vue-i18n';
import { getQueueItemAlbum, getQueueItemArtists, getQueueItemTitle } from '../formatting.js';
import MarqueeText from './MarqueeText.vue';
import VinylDisc from './VinylDisc.vue';

//What a radio plays. The "label" slot goes above the title (the detail page puts the state there)
const props = defineProps({
    radio: { type: Object, required: true }
});

const { t } = useI18n();

const subtitle = computed(function () {
    const parts = [];
    const artists = getQueueItemArtists(props.radio.current_item);
    const album = getQueueItemAlbum(props.radio.current_item);
    if (artists !== '') {
        parts.push(artists);
    }
    if (album !== '') {
        parts.push(album);
    }
    return parts.join(' · ');
});

const emptyText = computed(function () {
    if (!props.radio.available) {
        return t('nowPlaying.state.unavailable');
    } else {
        return t('nowPlaying.emptyQueue');
    }
});
</script>
