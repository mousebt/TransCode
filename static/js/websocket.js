import { state } from './state.js';
import * as ui from './ui.js';
import { updateTimelineDuration } from './split.js';
import { handleSubtitleGenerated } from './subtitle.js';

export const ws = new WebSocket(`ws://${window.location.host}/ws`);

export function initWebSocket() {
    ws.onopen = () => {
        ui.updateConnectionStatus(true);
        console.log('WebSocket Connected');
    };

    ws.onclose = () => {
        ui.updateConnectionStatus(false);
        console.log('WebSocket Disconnected');
    };

    ws.onmessage = (event) => {
        const msg = JSON.parse(event.data);
        console.log('[DEBUG] WebSocket received message:', msg);

        if (msg.type === 'file_selected') {
            console.log('[DEBUG] File selected:', msg.name);
            state.currentFilePath = msg.path;
            state.videoInfo = msg.info;
            ui.updateUIForFile(msg.name);
            ui.displayVideoInfo(msg.info);

            if (ui.elements.modeSelect.value === 'split') {
                updateTimelineDuration();
            }

        } else if (msg.type === 'output_directory_selected') {
            console.log('[DEBUG] Output directory selected:', msg.path);
            ui.elements.outputPath.value = msg.path;

        } else if (msg.type === 'subtitle_file_selected') {
            console.log('[DEBUG] Subtitle file selected:', msg.name);
            state.currentSubtitlePath = msg.path;
            ui.elements.subtitlePath.value = msg.name;

        } else if (msg.type === 'merge_audio_file_selected') {
            console.log('[DEBUG] Merge audio file selected:', msg.name);
            state.mergeAudioPath = msg.path;
            ui.elements.mergeAudioPath.value = msg.name;

        } else if (msg.type === 'progress') {
            ui.updateProgress(msg.data);

        } else if (msg.type === 'log') {
            ui.appendLog(msg.data);

        } else if (msg.type === 'complete') {
            ui.appendLog("✅ " + msg.data);

        } else if (msg.type === 'error') {
            console.log('[DEBUG] Error received:', msg.data);
            ui.appendLog("❌ " + msg.data);

        } else if (msg.type === 'subtitle_generated') {
            console.log('[DEBUG] Subtitle generated, calling handler');
            handleSubtitleGenerated(msg.content);
        } else {
            console.log('[DEBUG] Unknown message type:', msg.type);
        }
    };
}

export function send(data) {
    if (ws.readyState === WebSocket.OPEN) {
        ws.send(JSON.stringify(data));
    } else {
        console.error('WebSocket is not connected');
    }
}
