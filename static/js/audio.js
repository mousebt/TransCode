import { state } from './state.js';
import { elements } from './ui.js';
import { send } from './websocket.js';

export function startExtractAudio() {
    const message = {
        type: 'start_extract_audio',
        input_path: state.currentFilePath,
        output_directory: elements.outputPath.value,
        audio_format: document.getElementById('audioFormatSelect').value
    };

    console.log('Sending extract audio request:', message);
    send(message);
}

export function startMergeAudio() {
    const audioPath = document.getElementById('mergeAudioPath').value;

    if (!audioPath) {
        alert('Please select an audio file to merge.');
        return;
    }

    const message = {
        type: 'start_merge_audio',
        input_path: state.currentFilePath,
        output_directory: elements.outputPath.value,
        audio_path: state.mergeAudioPath // We need to store this in state
    };

    console.log('Sending merge audio request:', message);
    send(message);
}

export function initAudioEvents() {
    // Any specific audio events can be initialized here
}
