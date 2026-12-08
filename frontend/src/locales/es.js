export default {
    app: {
        title: 'Radio'
    },
    menu: {
        open: 'Abrir menú',
        close: 'Cerrar menú',
        home: 'Inicio',
        settings: 'Ajustes'
    },
    connection: {
        offline: 'Sin conexión con la API.',
        failing: 'La API falla ({statusCode}): {detail}',
        retrying: 'Reintentando cada {seconds} s; lo que ves puede estar desactualizado.'
    },
    home: {
        title: 'Radios',
        newRadio: 'Nueva radio'
    },
    freeSpeakers: {
        title: 'Altavoces libres',
        hint: 'Arrástralos a una radio',
        dropHint: 'Suelta aquí para dejarlo libre',
        none: 'Ninguno: todos están en alguna radio.'
    },
    radio: {
        rename: 'Renombrar {name}',
        nameLabel: 'Nombre de la radio',
        save: 'Guardar',
        cancel: 'Cancelar',
        nameTaken: 'Ya hay una radio con ese nombre.',
        nameLength: 'Entre 1 y 100 caracteres.',
        queue: 'Cola · {count}',
        openQueue: 'Ver la cola de {name}',
        delete: 'Borrar {name}',
        pausedWithoutSpeakers: 'Pausada sin altavoces. Añade uno y seguirá sonando.',
        unavailable: 'Music Assistant no tiene cargado el grupo de esta radio.',
        speakers: 'Altavoces',
        dropSpeakerHere: 'Arrastra aquí un altavoz libre.',
        dropHere: 'Suelta aquí',
        alreadyHere: 'Ya está aquí',
        volume: 'Volumen de {name}'
    },
    nowPlaying: {
        nothing: 'Nada sonando',
        emptyQueue: 'Cola vacía',
        state: {
            playing: 'Sonando',
            paused: 'Pausada',
            idle: 'Parada',
            unknown: 'Desconocido',
            unavailable: 'No disponible'
        }
    },
    transport: {
        shuffle: 'Aleatorio',
        previous: 'Anterior',
        play: 'Reproducir',
        pause: 'Pausar',
        next: 'Siguiente',
        repeat: {
            off: 'Repetir: no',
            all: 'Repetir: toda la cola',
            one: 'Repetir: esta canción'
        },
        seek: 'Posición en la canción',
        seekValue: '{elapsed} de {duration}'
    },
    speaker: {
        drag: 'Arrastrar {name}',
        power: 'Encender {name}',
        unavailable: 'No disponible',
        gone: 'Fuera de MA',
        volume: 'Volumen de {name}'
    },
    speakerSheet: {
        inRadio: 'En {radio}',
        free: 'Libre',
        power: 'Encendido',
        volume: 'Volumen',
        unavailable: 'Music Assistant no lo tiene disponible ahora.',
        remove: 'Quitar de {radio}',
        moveTo: 'Mover a otra radio',
        addTo: 'Añadir a una radio',
        noRadios: 'No hay otra radio.',
        close: 'Cerrar'
    },
    deleteRadio: {
        title: 'Borrar {name}',
        freed: 'Sus altavoces ({names}) quedarán libres; no se borran.',
        noSpeakers: 'No tiene altavoces. Se borra la radio y su cola.',
        confirm: 'Borrar',
        cancel: 'Cancelar'
    },
    detail: {
        back: 'Volver',
        queueSuffix: '· cola',
        sync: 'Sincronizar',
        synced: '{name} sincronizada',
        notFound: 'Esta radio ya no existe.'
    },
    songSearch: {
        label: 'Buscar canciones',
        placeholder: 'Título, artista o álbum',
        hint: 'Al elegir un resultado suena ya y reemplaza la cola.',
        noResults: 'Sin resultados.',
        play: 'Poner {name}'
    },
    queue: {
        title: 'Cola',
        count: 'Sin canciones | 1 canción | {count} canciones',
        empty: 'La cola está vacía.',
        play: 'Poner {name}',
        remove: 'Quitar {name} de la cola',
        previousPage: 'Anterior',
        nextPage: 'Siguiente',
        range: '{first}-{last} de {total}'
    },
    settings: {
        title: 'Ajustes',
        speakers: 'Altavoces',
        speakersHint: 'Todos los players que tiene Music Assistant.',
        syncAll: 'Sincronizar todas',
        register: 'Registrar {name}',
        inRadio: 'En {radio}',
        unavailable: 'No disponible',
        gone: 'Ya no está en MA',
        unregister: 'Quitar',
        note: 'Registrado = la app lo puede meter en una radio. Al desregistrarlo sale de su radio.',
        allSynced: 'Todas las radios sincronizadas',
        someFailed: 'Fallaron {failed} de {total} radios'
    },
    toast: {
        done: 'Hecho',
        conflict: 'Conflicto',
        invalid: 'Datos no válidos',
        musicAssistant: 'Falla Music Assistant',
        notFound: 'No encontrado',
        error: 'Error',
        close: 'Cerrar aviso'
    },
    dragGhost: {
        target: '→ {name}',
        free: 'Libres'
    }
};
