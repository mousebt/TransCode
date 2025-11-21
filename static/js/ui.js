import { state } from './state.js';

// DOM Elements
export const elements = {
    statusIndicator: document.getElementById('connectionStatus'),
    dropZone: document.getElementById('dropZone'),
    dashboard: document.getElementById('dashboard'),
    progressBar: document.getElementById('progressBar'),
    fpsStat: document.getElementById('fpsStat'),
    timeStat: document.getElementById('timeStat'),
    speedStat: document.getElementById('speedStat'),
    logArea: document.getElementById('logArea'),
    videoInfoPanel: document.getElementById('videoInfoPanel'),
    warningBox: document.getElementById('warningBox'),
    warningText: document.getElementById('warningText'),
    modeSelect: document.getElementById('modeSelect'),
    transcodeSettings: document.getElementById('transcodeSettings'),
    splitSettings: document.getElementById('splitSettings'),
    outputPath: document.getElementById('outputPath'),
    subtitlePath: document.getElementById('subtitlePath'),
    qualitySlider: document.getElementById('qualitySlider'),
    qualityValue: document.getElementById('qualityValue'),
    codecSelect: document.getElementById('codecSelect'),
    // presetSelect removed as it's not in HTML
    hwDecodeCheck: document.getElementById('hwDecodeCheck'),
    resolutionSelect: document.getElementById('resolutionSelect'),
    burnSubtitleCheck: document.getElementById('burnSubtitleCheck'),
    subtitleFileGroup: document.getElementById('subtitleFileGroup'),
    timelineBar: document.getElementById('timelineBar'),
    timelineInstruction: document.getElementById('timelineInstruction'),
    timelineDuration: document.getElementById('timelineDuration'),
    splitSegments: document.getElementById('splitSegments'),
    extractAudioSettings: document.getElementById('extractAudioSettings'),
    mergeAudioSettings: document.getElementById('mergeAudioSettings'),
    mergeAudioPath: document.getElementById('mergeAudioPath'),
    generateSubtitlesSettings: document.getElementById('generateSubtitlesSettings'),
    subtitleResultArea: document.getElementById('subtitleResultArea')
};

export function updateConnectionStatus(connected) {
    if (connected) {
        elements.statusIndicator.textContent = 'Connected';
        elements.statusIndicator.classList.add('connected');
    } else {
        elements.statusIndicator.textContent = 'Disconnected';
        elements.statusIndicator.classList.remove('connected');
    }
}

export function displayVideoInfo(info) {
    if (!info) return;

    elements.videoInfoPanel.style.display = 'block';

    document.getElementById('infoCodec').textContent = info.codec.toUpperCase();
    document.getElementById('infoResolution').textContent = `${info.width}x${info.height}`;
    document.getElementById('infoFps').textContent = `${info.fps} fps`;
    document.getElementById('infoBitrate').textContent = `${info.bitrate_kbps.toFixed(0)} kbps`;
    document.getElementById('infoSize').textContent = `${info.file_size_mb.toFixed(2)} MB`;

    const minutes = Math.floor(info.duration / 60);
    const seconds = Math.floor(info.duration % 60);
    document.getElementById('infoDuration').textContent = `${minutes}:${seconds.toString().padStart(2, '0')}`;

    checkQualityWarning();
}

export function updateUIForFile(filename) {
    const mode = elements.modeSelect.value;
    const buttonText = mode === 'transcode' ? 'Start Transcoding' : 'Start Splitting';

    elements.dropZone.innerHTML = `
        <div class="icon">🎬</div>
        <p>${filename}</p>
        <button class="start-btn" id="startBtn">${buttonText}</button>
        <p class="sub-text" style="margin-top: 10px; cursor: pointer;" id="changeFileBtn">Change File</p>
    `;

    // Re-bind events for new buttons
    document.getElementById('startBtn').onclick = window.startProcessing; // Will be defined in main
    document.getElementById('changeFileBtn').onclick = window.requestFileDialog;
}

export function updateProgress(data) {
    elements.progressBar.style.width = `${data.percent}%`;
    elements.fpsStat.textContent = `FPS: ${data.fps}`;
    elements.timeStat.textContent = `Time: ${data.time}`;
    elements.speedStat.textContent = `Speed: ${data.speed}x`;
}

export function appendLog(text) {
    const line = document.createElement('div');
    line.textContent = text;
    line.style.fontSize = '0.8rem';
    line.style.opacity = '0.7';
    elements.logArea.appendChild(line);
    elements.logArea.scrollTop = elements.logArea.scrollHeight;
}

export function checkQualityWarning() {
    if (!state.videoInfo) return;

    const selectedQuality = parseInt(elements.qualitySlider.value);
    const sourceBitrate = state.videoInfo.bitrate_kbps;

    const cqDiff = selectedQuality - 23;
    const estimatedBitrateMultiplier = Math.pow(0.9, -cqDiff);
    const estimatedBitrate = sourceBitrate * estimatedBitrateMultiplier;

    if (estimatedBitrate > sourceBitrate * 1.2) {
        elements.warningBox.style.display = 'flex';
        elements.warningText.textContent = `Warning: Selected quality (CQ ${selectedQuality}) may result in a LARGER file than the original. Consider using CQ 26-30 for smaller files.`;
    } else {
        elements.warningBox.style.display = 'none';
    }
}

export function resetDashboard() {
    elements.dashboard.style.display = 'block';
    elements.logArea.innerHTML = '';
    elements.progressBar.style.width = '0%';
}
