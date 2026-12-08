import { ApiError } from './api/client.js';
import { useToastStore } from './stores/toasts.js';

//Vue sends here what a click handler throws, also when its promise is rejected
export function handleAppError(error) {
    if (!(error instanceof ApiError)) {
        console.error(error);
        return;
    }
    const toasts = useToastStore();
    toasts.showApiError(error);
}
