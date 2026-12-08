import { createApp } from 'vue';
import { createPinia } from 'pinia';
import '@fontsource/audiowide/400.css';
import '@fontsource/inter/400.css';
import '@fontsource/inter/500.css';
import '@fontsource/inter/600.css';
import '@fontsource/inter/700.css';
import '@fontsource/share-tech-mono/400.css';
import './styles/base.css';
import App from './App.vue';
import { handleAppError } from './errors.js';
import { i18n } from './i18n.js';
import { router } from './router.js';

const app = createApp(App);
app.use(createPinia());
app.use(router);
app.use(i18n);
//A failed API call started by a click lands here, so its toast is shown in one place
app.config.errorHandler = handleAppError;
app.mount('#app');
