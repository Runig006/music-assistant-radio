<template>
    <form v-if="isRenaming" class="radio-header__form" @submit.prevent="saveName" @keydown.esc="stopRenaming">
        <label class="visually-hidden" :for="'radio-name-' + radio.id">{{ t('radio.nameLabel') }}</label>
        <input
            :id="'radio-name-' + radio.id"
            ref="nameInput"
            v-model="editedName"
            class="radio-header__input"
            :class="{ 'radio-header__input--invalid': nameError !== '' }"
            maxlength="100"
            @input="clearNameError"
        >
        <button type="submit" class="button button--primary">{{ t('radio.save') }}</button>
        <button type="button" class="button" @click="stopRenaming">{{ t('radio.cancel') }}</button>
        <p v-if="nameError !== ''" class="radio-header__error" role="alert">{{ nameError }}</p>
    </form>
    <div v-else class="radio-header">
        <MarqueeText class="radio-header__name" :text="radio.name" />
        <div class="radio-header__buttons">
            <button type="button" class="icon-button icon-button--small" :aria-label="t('radio.rename', { name: radio.name })" @click="startRenaming">
                <AppIcon name="pencil" :size="17" />
            </button>
            <button type="button" class="icon-button icon-button--small" :aria-label="t('radio.addLink', { name: radio.name })" @click="askToAddLink">
                <AppIcon name="plus" :size="17" />
            </button>
            <RouterLink :to="{ name: 'radio', params: { radioId: radio.id } }" class="radio-header__queue" :aria-label="t('radio.openQueue', { name: radio.name })">
                <AppIcon name="queue" :size="17" />
                {{ t('radio.queue', { count: radio.items }) }}
                <AppIcon name="chevron" :size="16" />
            </RouterLink>
            <button type="button" class="icon-button icon-button--small radio-header__delete" :aria-label="t('radio.delete', { name: radio.name })" @click="askToDelete">
                <AppIcon name="trash" :size="17" />
            </button>
        </div>
    </div>
</template>

<script setup>
import { nextTick, ref } from 'vue';
import { useI18n } from 'vue-i18n';
import { ApiError } from '../api/client.js';
import { useRadioStore } from '../stores/radios.js';
import AppIcon from './AppIcon.vue';
import MarqueeText from './MarqueeText.vue';

//What the API refuses about a name, said next to the field instead of in a toast
const NAME_ERROR_KEYS = {
    409: 'radio.nameTaken',
    422: 'radio.nameLength'
};

const props = defineProps({
    radio: { type: Object, required: true }
});

const emit = defineEmits(['add-link', 'delete']);
const radios = useRadioStore();
const { t } = useI18n();
const isRenaming = ref(false);
const editedName = ref('');
const nameError = ref('');
const nameInput = ref(null);

function startRenaming() {
    editedName.value = props.radio.name;
    nameError.value = '';
    isRenaming.value = true;
    nextTick(selectName);
}

function selectName() {
    nameInput.value.select();
}

function stopRenaming() {
    isRenaming.value = false;
}

async function saveName() {
    try {
        await radios.renameRadio(props.radio.id, editedName.value);
        isRenaming.value = false;
    } catch (error) {
        if (!(error instanceof ApiError) || NAME_ERROR_KEYS[error.statusCode] === undefined) {
            throw error;
        }
        nameError.value = t(NAME_ERROR_KEYS[error.statusCode]);
    }
}

function clearNameError() {
    nameError.value = '';
}

function askToAddLink() {
    emit('add-link', props.radio.id);
}

function askToDelete() {
    emit('delete', props.radio.id);
}
</script>
