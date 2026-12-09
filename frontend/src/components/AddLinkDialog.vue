<template>
    <BaseDialog v-if="radio !== undefined" :title="t('addLink.title', { name: radio.name })" @close="closeDialog">
        <form class="add-link" @submit.prevent="addLink">
            <label :for="linkInputId">{{ t('addLink.linkLabel') }}</label>
            <input
                :id="linkInputId"
                v-model="link"
                class="add-link__input"
                :class="{ 'add-link__input--invalid': linkError !== '' }"
                type="text"
                inputmode="url"
                required
                :placeholder="t('addLink.linkPlaceholder')"
                @input="clearLinkError"
            >
            <p class="muted">{{ t('addLink.linkHint') }}</p>
            <p v-if="linkError !== ''" class="add-link__error" role="alert">{{ linkError }}</p>
            <div class="add-link__buttons">
                <button type="button" class="button" @click="closeDialog">{{ t('addLink.cancel') }}</button>
                <button type="submit" class="button button--primary" :disabled="isAdding">{{ t('addLink.add') }}</button>
            </div>
        </form>
    </BaseDialog>
</template>

<script setup>
import { computed, ref, useId, watch } from 'vue';
import { useI18n } from 'vue-i18n';
import { ApiError } from '../api/client.js';
import { useRadioStore } from '../stores/radios.js';
import BaseDialog from './BaseDialog.vue';

//What the API refuses about a link, said next to the field instead of in a toast
const LINK_ERROR_KEYS = {
    400: 'addLink.linkInvalid',
    404: 'addLink.linkEmpty',
    422: 'addLink.linkInvalid'
};

const props = defineProps({
    radioId: { type: Number, required: true }
});

const emit = defineEmits(['close']);
const radios = useRadioStore();
const { t } = useI18n();
const linkInputId = useId();
const link = ref('');
const linkError = ref('');
const isAdding = ref(false);

//undefined once the radio is deleted from another device
const radio = computed(function () {
    return radios.findRadio(props.radioId);
});

watch(radio, closeWhenGone);

function closeWhenGone(newRadio) {
    if (newRadio === undefined) {
        closeDialog();
    }
}

function closeDialog() {
    emit('close');
}

function clearLinkError() {
    linkError.value = '';
}

async function addLink() {
    isAdding.value = true;
    try {
        await radios.addLinkToRadio(props.radioId, link.value);
        closeDialog();
    } catch (error) {
        if (!(error instanceof ApiError) || LINK_ERROR_KEYS[error.statusCode] === undefined) {
            throw error;
        }
        linkError.value = t(LINK_ERROR_KEYS[error.statusCode]);
    } finally {
        isAdding.value = false;
    }
}
</script>
