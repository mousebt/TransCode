import { state } from './state.js';
import { elements, resetDashboard } from './ui.js';
import { initWebSocket, send } from './websocket.js';
import { startTranscode, initTranscodeEvents } from './transcode.js';
import { startSplit, initSplitEvents, resetSplitPoints, updateTimelineDuration } from './split.js';
import { startExtractAudio, startMergeAudio, initAudioEvents } from './audio.js';
import { startGenerateSubtitles, initSubtitleEvents, saveGeneratedSubtitle, burnGeneratedSubtitle } from './subtitle.js';

// Initialize WebSocket
initWebSocket();

// Initialize Events
initTranscodeEvents();
initSplitEvents();
initAudioEvents();
initSubtitleEvents();

// Global functions for HTML onclick attributes
window.selectOutputDirectory = () => {
    send({ type: 'select_output_directory' });
};

window.selectSubtitleFile = () => {
    send({ type: 'select_subtitle_file' });
};

window.selectMergeAudioFile = () => {
    send({ type: 'select_merge_audio_file' });
};

window.resetSplitPoints = () => {
    resetSplitPoints();
};

window.saveGeneratedSubtitle = saveGeneratedSubtitle;
window.burnGeneratedSubtitle = burnGeneratedSubtitle;

window.requestFileDialog = () => {
    send({ type: 'request_file_dialog' });
};

window.startProcessing = () => {
    if (!state.currentFilePath) return;

    const mode = elements.modeSelect.value;

    // Don't reset dashboard for subtitle generation as it shows result in-place first
    if (mode !== 'generate_subtitles') {
        resetDashboard();
    }

    if (mode === 'transcode') {
        startTranscode();
    } else if (mode === 'split') {
        startSplit();
    } else if (mode === 'extract_audio') {
        startExtractAudio();
    } else if (mode === 'merge_audio') {
        startMergeAudio();
    } else if (mode === 'generate_subtitles') {
        startGenerateSubtitles();
    }
};

// Mode selection handler
elements.modeSelect.addEventListener('change', (e) => {
    const mode = e.target.value;

    // Hide all first
    elements.transcodeSettings.style.display = 'none';
    elements.splitSettings.style.display = 'none';
    elements.extractAudioSettings.style.display = 'none';
    elements.mergeAudioSettings.style.display = 'none';
    elements.generateSubtitlesSettings.style.display = 'none';

    // Show selected
    if (mode === 'transcode') {
        elements.transcodeSettings.style.display = 'block';
    } else if (mode === 'split') {
        elements.splitSettings.style.display = 'block';
        if (state.videoInfo) {
            updateTimelineDuration();
        }
    } else if (mode === 'extract_audio') {
        elements.extractAudioSettings.style.display = 'block';
    } else if (mode === 'merge_audio') {
        elements.mergeAudioSettings.style.display = 'block';
    } else if (mode === 'generate_subtitles') {
        elements.generateSubtitlesSettings.style.display = 'block';
    }

    // Update button text if file is selected
    if (state.currentFilePath) {
        const btn = document.getElementById('startBtn');
        if (btn) {
            if (mode === 'transcode') btn.textContent = 'Start Transcoding';
            else if (mode === 'split') btn.textContent = 'Start Splitting';
            else if (mode === 'extract_audio') btn.textContent = 'Start Extracting';
            else if (mode === 'merge_audio') btn.textContent = 'Start Merging';
            else if (mode === 'generate_subtitles') btn.textContent = 'Generate Subtitles (AI)';
        }
    }
});

// Drag & Drop Handlers
elements.dropZone.addEventListener('click', (e) => {
    if (e.target.tagName === 'BUTTON' || e.target.classList.contains('sub-text')) return;
    window.requestFileDialog();
});

elements.dropZone.addEventListener('dragover', (e) => {
    e.preventDefault();
    elements.dropZone.classList.add('dragover');
});

elements.dropZone.addEventListener('dragleave', () => {
    elements.dropZone.classList.remove('dragover');
});

elements.dropZone.addEventListener('drop', (e) => {
    e.preventDefault();
    elements.dropZone.classList.remove('dragover');
    alert("Due to browser security, please CLICK the box to select files for local processing.");
});
