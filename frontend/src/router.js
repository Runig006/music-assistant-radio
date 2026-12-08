import { createRouter, createWebHashHistory } from 'vue-router';
import HomeView from './views/HomeView.vue';
import RadioDetailView from './views/RadioDetailView.vue';
import SettingsView from './views/SettingsView.vue';

//Hash history: the API serves the built app as static files and needs no fallback route for deep links
const ROUTES = [
    { path: '/', name: 'home', component: HomeView },
    { path: '/radios/:radioId', name: 'radio', component: RadioDetailView, props: getRadioDetailProps },
    { path: '/settings', name: 'settings', component: SettingsView }
];

export const router = createRouter({
    history: createWebHashHistory(),
    routes: ROUTES
});

function getRadioDetailProps(route) {
    return { radioId: Number(route.params.radioId) };
}
