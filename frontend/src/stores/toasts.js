import { defineStore } from 'pinia';
import { ref } from 'vue';
import { NO_CONNECTION_STATUS } from '../api/client.js';

const TOAST_DURATION_MS = 6000;
//Older toasts leave when a new one would pass this number
const MAX_TOASTS = 3;

export const useToastStore = defineStore('toasts', function () {
    const toasts = ref([]);
    let nextToastId = 1;

    function showApiError(error) {
        //Without connection the banner already says it: no toast for every click
        if (error.statusCode === NO_CONNECTION_STATUS) {
            return;
        }
        addToast({ statusCode: error.statusCode, detail: error.detail, isSuccess: false });
    }

    function showSuccess(message) {
        addToast({ statusCode: null, detail: message, isSuccess: true });
    }

    function addToast(toast) {
        toast.id = nextToastId;
        nextToastId += 1;
        toasts.value.push(toast);
        if (toasts.value.length > MAX_TOASTS) {
            toasts.value.shift();
        }
        setTimeout(dismissToast, TOAST_DURATION_MS, toast.id);
    }

    function dismissToast(toastId) {
        toasts.value = toasts.value.filter(function (toast) {
            return toast.id !== toastId;
        });
    }

    return {
        toasts,
        showApiError,
        showSuccess,
        dismissToast
    };
});
