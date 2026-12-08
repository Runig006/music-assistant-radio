import { defineConfig } from 'vite';
import vue from '@vitejs/plugin-vue';

//While developing, uvicorn serves the API on this port and Vite the app
const API_URL = 'http://localhost:8000';

export default defineConfig({
    plugins: [vue()],
    server: {
        proxy: {
            '/api': API_URL
        }
    }
});
