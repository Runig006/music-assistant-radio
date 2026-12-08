import { defineStore } from 'pinia';
import { ref } from 'vue';

//The time the elapsed counters and seek bars use, one tick a second for the whole app
export const useClockStore = defineStore('clock', function () {
    const now = ref(Date.now());

    function startClock() {
        setInterval(tick, 1000);
    }

    function tick() {
        now.value = Date.now();
    }

    return {
        now,
        startClock
    };
});
