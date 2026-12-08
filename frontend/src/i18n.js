import { createI18n } from 'vue-i18n';
import es from './locales/es.js';

export const i18n = createI18n({
    legacy: false,
    locale: 'es',
    messages: { es: es }
});
