const ws = new WebSocket(`ws://${window.location.host}/ws`);
const statusIndicator = document.getElementById('connectionStatus');
const dropZone = document.getElementById('dropZone');
const dashboard = document.getElementById('dashboard');
const progressBar = document.getElementById('progressBar');
const fpsStat = document.getElementById('fpsStat');
const timeStat = document.getElementById('timeStat');
const speedStat = document.getElementById('speedStat');
const logArea = document.getElementById('logArea');
const presetSelect = document.getElementById('presetSelect');
const codecSelect = document.getElementById('codecSelect');
const qualitySlider = document.getElementById('qualitySlider');
const qualityValue = document.getElementById('qualityValue');
const hwDecodeCheck = document.getElementById('hwDecodeCheck');
const resolutionSelect = document.getElementById('resolutionSelect');
const videoInfoPanel = document.getElementById('videoInfoPanel');
const warningBox = document.getElementById('warningBox');
const warningText = document.getElementById('warningText');
const modeSelect = document.getElementById('modeSelect');
const transcodeSettings = document.getElementById('transcodeSettings');
const splitSettings = document.getElementById('splitSettings');
const burnSubtitleCheck = document.getElementById('burnSubtitleCheck');
const subtitleFileGroup = document.getElementById('subtitleFileGroup');
const subtitlePath = document.getElementById('subtitlePath');
const outputPath = document.getElementById('outputPath');
const timelineBar = document.getElementById('timelineBar');
const timelineInstruction = document.getElementById('timelineInstruction');
const timelineDuration = document.getElementById('timelineDuration');
const splitSegments = document.getElementById('splitSegments');

let currentFilePath = null;
let videoInfo = null;
let currentSubtitlePath = null;
let videoDuration = 0;
let splitPoints = []; // Array of time points in seconds
let maxParts = 4;

// Mode selection handler
modeSelect.addEventListener('change', (e) => {
    if (e.target.value === 'transcode') {
        transcodeSettings.style.display = 'block';
        splitSettings.style.display = 'none';
    } else {
        transcodeSettings.style.display = 'none';
        splitSettings.style.display = 'block';
        if (videoInfo) {
            updateTimelineDuration();
        }
    }
});

// Subtitle checkbox handler
burnSubtitleCheck.addEventListener('change', (e) => {
    subtitleFileGroup.style.display = e.target.checked ? 'block' : 'none';
});

// Quality slider update
qualitySlider.addEventListener('input', (e) => {
    const value = e.target.value;
    let desc = 'Recommended';
    if (value < 20) desc = 'Excellent';
    else if (value > 30) desc = 'Lower Quality';
    qualityValue.textContent = `${value} (${desc})`;
    checkQualityWarning();
});

// Timeline click handler
timelineBar.addEventListener('click', (e) => {
    if (!videoDuration) return;

    const rect = timelineBar.getBoundingClientRect();
    const clickX = e.clientX - rect.left;
    const percent = clickX / rect.width;
    const timeInSeconds = percent * videoDuration;

    addSplitPoint(timeInSeconds);
});

function addSplitPoint(timeInSeconds) {
    // Check if we already have max parts (which means max parts * 2 - 1 points)
    const maxPoints = maxParts * 2 - 1; // For 4 parts: start1, end1, start2, end2, start3, end3, start4, end4 = 8 points, but we don't need end4

    if (splitPoints.length >= maxPoints) {
        alert(`Maximum ${maxParts} parts allowed`);
        return;
    }

    // Check if point must be after the last point
    if (splitPoints.length > 0 && timeInSeconds <= splitPoints[splitPoints.length - 1]) {
        alert('Split points must be in chronological order');
        return;
    }

    splitPoints.push(timeInSeconds);
    updateTimeline();
    updateSegmentInfo();
}

function resetSplitPoints() {
    splitPoints = [];
    updateTimeline();
    updateSegmentInfo();
}

function updateTimeline() {
    // Clear existing markers
    const existingMarkers = timelineBar.querySelectorAll('.timeline-marker, .timeline-segment');
    existingMarkers.forEach(el => el.remove());

    // Add markers for each split point
    splitPoints.forEach((time, index) => {
        const percent = (time / videoDuration) * 100;
        const marker = document.createElement('div');
        marker.className = 'timeline-marker';
        marker.style.left = `${percent}%`;
        marker.setAttribute('data-time', formatTime(time));
        timelineBar.appendChild(marker);
    });

    // Add segment highlights
    const segments = getSplitSegments();
    segments.forEach(segment => {
        const startPercent = (segment.start / videoDuration) * 100;
        const endPercent = (segment.end / videoDuration) * 100;
        const segmentEl = document.createElement('div');
        segmentEl.className = 'timeline-segment';
        segmentEl.style.left = `${startPercent}%`;
        segmentEl.style.width = `${endPercent - startPercent}%`;
        timelineBar.appendChild(segmentEl);
    });

    // Update instruction
    updateInstruction();
}

function updateInstruction() {
    const partNum = Math.floor(splitPoints.length / 2) + 1;
    const isStart = splitPoints.length % 2 === 0;

    if (splitPoints.length === 0) {
        timelineInstruction.textContent = 'Click to set Part 1 start';
    } else if (splitPoints.length >= maxParts * 2 - 1) {
        timelineInstruction.textContent = `Maximum ${maxParts} parts set`;
    } else {
        timelineInstruction.textContent = `Click to set Part ${partNum} ${isStart ? 'start' : 'end'}`;
    }
}

function updateSegmentInfo() {
    const segments = getSplitSegments();
    splitSegments.innerHTML = '';

    segments.forEach((segment, index) => {
        const div = document.createElement('div');
        div.className = 'segment-info';
        div.innerHTML = `
            <span class="segment-name">Part ${index + 1}</span>
            <span class="segment-time">${formatTime(segment.start)} → ${formatTime(segment.end)} (${formatDuration(segment.end - segment.start)})</span>
        `;
        splitSegments.appendChild(div);
    });
}

function getSplitSegments() {
    const segments = [];

    for (let i = 0; i < splitPoints.length; i += 2) {
        const start = splitPoints[i];
        const end = splitPoints[i + 1] || videoDuration; // If no end point, use video end
        segments.push({ start, end });
    }

    return segments;
}

function formatTime(seconds) {
    const mins = Math.floor(seconds / 60);
    const secs = Math.floor(seconds % 60);
    return `${mins}:${secs.toString().padStart(2, '0')}`;
}

function formatDuration(seconds) {
    const mins = Math.floor(seconds / 60);
    const secs = Math.floor(seconds % 60);
    return `${mins}m ${secs}s`;
}

function updateTimelineDuration() {
    if (videoInfo && videoInfo.duration) {
        videoDuration = videoInfo.duration;
        timelineDuration.textContent = formatTime(videoDuration);
    }
}

function checkQualityWarning() {
    if (!videoInfo) return;

    const selectedQuality = parseInt(qualitySlider.value);
    const sourceBitrate = videoInfo.bitrate_kbps;

    const cqDiff = selectedQuality - 23;
    const estimatedBitrateMultiplier = Math.pow(0.9, -cqDiff);
    const estimatedBitrate = sourceBitrate * estimatedBitrateMultiplier;

    if (estimatedBitrate > sourceBitrate * 1.2) {
        warningBox.style.display = 'flex';
        warningText.textContent = `Warning: Selected quality (CQ ${selectedQuality}) may result in a LARGER file than the original. Consider using CQ 26-30 for smaller files.`;
    } else {
        warningBox.style.display = 'none';
    }
}

function selectOutputDirectory() {
    ws.send(JSON.stringify({ type: 'select_output_directory' }));
}

function selectSubtitleFile() {
    ws.send(JSON.stringify({ type: 'select_subtitle_file' }));
}

ws.onopen = () => {
    statusIndicator.textContent = 'Connected';
    statusIndicator.classList.add('connected');
};

ws.onclose = () => {
    statusIndicator.textContent = 'Disconnected';
    statusIndicator.classList.remove('connected');
};

ws.onmessage = (event) => {
    const msg = JSON.parse(event.data);

    if (msg.type === 'file_selected') {
        currentFilePath = msg.path;
        videoInfo = msg.info;
        updateUIForFile(msg.name);
        displayVideoInfo(msg.info);
        if (modeSelect.value === 'split') {
            updateTimelineDuration();
        }
    } else if (msg.type === 'output_directory_selected') {
        outputPath.value = msg.path;
    } else if (msg.type === 'subtitle_file_selected') {
        currentSubtitlePath = msg.path;
        subtitlePath.value = msg.name;
    } else if (msg.type === 'progress') {
        updateProgress(msg.data);
    } else if (msg.type === 'log') {
        appendLog(msg.data);
    } else if (msg.type === 'complete') {
        appendLog("✅ " + msg.data);
    } else if (msg.type === 'error') {
        appendLog("❌ " + msg.data);
    }
};

function displayVideoInfo(info) {
    if (!info) return;

    videoInfoPanel.style.display = 'block';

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

function updateUIForFile(filename) {
    const mode = modeSelect.value;
    const buttonText = mode === 'transcode' ? 'Start Transcoding' : 'Start Splitting';

    dropZone.innerHTML = `
        <div class="icon">🎬</div>
        <p>${filename}</p>
        <button class="start-btn" onclick="startProcessing()">${buttonText}</button>
        <p class="sub-text" style="margin-top: 10px; cursor: pointer;" onclick="requestFileDialog()">Change File</p>
    `;
}

function requestFileDialog() {
    ws.send(JSON.stringify({ type: 'request_file_dialog' }));
}

function startProcessing() {
    if (!currentFilePath) return;

    const mode = modeSelect.value;

    dashboard.style.display = 'block';
    logArea.innerHTML = '';
    progressBar.style.width = '0%';

    if (mode === 'transcode') {
        const message = {
            type: 'start_transcode',
            input_path: currentFilePath,
            output_directory: outputPath.value,
            codec: codecSelect.value,
            preset: presetSelect.value,
            quality: parseInt(qualitySlider.value),
            hw_decode: hwDecodeCheck.checked,
            resolution: resolutionSelect.value,
            burn_subtitle: burnSubtitleCheck.checked,
            subtitle_path: currentSubtitlePath
        };

        ws.send(JSON.stringify(message));
    } else {
        // Split mode - use timeline split points
        const segments = getSplitSegments();

        if (segments.length === 0) {
            alert('Please set split points on the timeline');
            return;
        }

        const message = {
            type: 'start_split_custom',
            input_path: currentFilePath,
            output_directory: outputPath.value,
            segments: segments
        };

        ws.send(JSON.stringify(message));
    }
}

function updateProgress(data) {
    progressBar.style.width = `${data.percent}%`;
    fpsStat.textContent = `FPS: ${data.fps}`;
    timeStat.textContent = `Time: ${data.time}`;
    speedStat.textContent = `Speed: ${data.speed}x`;
}

function appendLog(text) {
    const line = document.createElement('div');
    line.textContent = text;
    line.style.fontSize = '0.8rem';
    line.style.opacity = '0.7';
    logArea.appendChild(line);
    logArea.scrollTop = logArea.scrollHeight;
}

dropZone.addEventListener('click', (e) => {
    if (e.target.tagName === 'BUTTON' || e.target.classList.contains('sub-text')) return;
    requestFileDialog();
});

dropZone.addEventListener('dragover', (e) => {
    e.preventDefault();
    dropZone.classList.add('dragover');
});

dropZone.addEventListener('dragleave', () => {
    dropZone.classList.remove('dragover');
});

dropZone.addEventListener('drop', (e) => {
    e.preventDefault();
    dropZone.classList.remove('dragover');
    alert("Due to browser security, please CLICK the box to select files for local processing.");
});
