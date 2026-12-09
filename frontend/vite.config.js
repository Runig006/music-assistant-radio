import { defineConfig } from 'vite';
import vue from '@vitejs/plugin-vue';

//While developing, uvicorn serves the API on this port and Vite the app
const API_URL = 'http://localhost:8000';

export default defineConfig({
    plugins: [vue()],
    server: {
        proxy: {
            //ws: the live connection /api/live goes through the proxy too
            '/api': { target: API_URL, ws: true }
        }
    }
});
