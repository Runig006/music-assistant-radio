import { defineStore } from 'pinia';
import { nextTick, ref } from 'vue';
import { handleAppError } from '../errors.js';
import { useSpeakerStore } from './speakers.js';

//Narrower than this, radios shrink to their names while a speaker is dragged, so all of them fit on screen
const COMPACT_WIDTH = 700;
//Drop zones are elements with data-drop: "free" for the free speakers, "radio-3" for radio 3
export const FREE_ZONE = 'free';
const RADIO_ZONE_PREFIX = 'radio-';

export function getRadioZone(radioId) {
    return RADIO_ZONE_PREFIX + radioId;
}

//Pointer events, so the same code drags with a mouse and with a finger
export const useSpeakerDragStore = defineStore('speakerDrag', function () {
    //The speaker being dragged; null while nothing is
    const draggedSpeaker = ref(null);
    const pointerX = ref(0);
    const pointerY = ref(0);
    //The zone under the pointer, valid or not
    const overZone = ref(null);
    const isCompact = ref(false);
    let savedScrollY = 0;

    function startSpeakerDrag(speaker, event) {
        if (event.button !== 0) {
            return;
        }
        event.preventDefault();
        draggedSpeaker.value = speaker;
        pointerX.value = event.clientX;
        pointerY.value = event.clientY;
        overZone.value = null;
        isCompact.value = event.pointerType === 'touch' || window.innerWidth < COMPACT_WIDTH;
        document.addEventListener('pointermove', onPointerMove);
        document.addEventListener('pointerup', onPointerUp);
        document.addEventListener('pointercancel', onPointerCancel);
        if (isCompact.value) {
            savedScrollY = window.scrollY;
            nextTick(scrollToTop);
        }
    }

    function scrollToTop() {
        window.scrollTo(0, 0);
    }

    function onPointerMove(event) {
        pointerX.value = event.clientX;
        pointerY.value = event.clientY;
        overZone.value = getZoneAt(event);
    }

    function onPointerUp(event) {
        finishSpeakerDrag(getZoneAt(event));
    }

    function onPointerCancel() {
        finishSpeakerDrag(null);
    }

    function finishSpeakerDrag(zone) {
        const speaker = draggedSpeaker.value;
        const wasCompact = isCompact.value;
        const isValid = isValidZone(zone);
        document.removeEventListener('pointermove', onPointerMove);
        document.removeEventListener('pointerup', onPointerUp);
        document.removeEventListener('pointercancel', onPointerCancel);
        draggedSpeaker.value = null;
        overZone.value = null;
        isCompact.value = false;
        if (wasCompact) {
            nextTick(restoreScroll);
        }
        if (!isValid) {
            return;
        }
        dropSpeaker(speaker.id, zone);
    }

    function restoreScroll() {
        window.scrollTo(0, savedScrollY);
    }

    async function dropSpeaker(speakerId, zone) {
        const speakers = useSpeakerStore();
        //Started by a document listener, not by a click handler: Vue does not catch what fails here
        try {
            if (zone === FREE_ZONE) {
                await speakers.removeSpeakerFromRadio(speakerId);
            } else {
                await speakers.moveSpeakerToRadio(speakerId, Number(zone.slice(RADIO_ZONE_PREFIX.length)));
            }
        } catch (error) {
            handleAppError(error);
        }
    }

    function getZoneAt(event) {
        const element = document.elementFromPoint(event.clientX, event.clientY);
        if (element === null) {
            return null;
        }
        const zoneElement = element.closest('[data-drop]');
        if (zoneElement === null) {
            return null;
        }
        return zoneElement.dataset.drop;
    }

    //Somewhere the speaker is not yet: a free one is not dropped on the free ones, nor one on its own radio
    function isValidZone(zone) {
        if (draggedSpeaker.value === null || zone === null) {
            return false;
        }
        const radioId = draggedSpeaker.value.radio_id;
        if (zone === FREE_ZONE) {
            return radioId !== null;
        } else {
            return zone !== getRadioZone(radioId);
        }
    }

    function isOverValidZone(zone) {
        return overZone.value === zone && isValidZone(zone);
    }

    return {
        draggedSpeaker,
        pointerX,
        pointerY,
        overZone,
        isCompact,
        startSpeakerDrag,
        isValidZone,
        isOverValidZone
    };
});
