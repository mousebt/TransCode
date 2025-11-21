import { state } from './state.js';
import { elements } from './ui.js';
import { send } from './websocket.js';

export function startSplit() {
    const segments = getSplitSegments();

    if (segments.length === 0) {
        alert('Please set split points on the timeline');
        return;
    }

    const message = {
        type: 'start_split_custom',
        input_path: state.currentFilePath,
        output_directory: elements.outputPath.value,
        segments: segments
    };

    console.log('Sending split request:', message);
    send(message);
}

export function initSplitEvents() {
    // Timeline click handler
    elements.timelineBar.addEventListener('click', (e) => {
        if (!state.videoDuration) return;

        const rect = elements.timelineBar.getBoundingClientRect();
        const clickX = e.clientX - rect.left;
        const percent = clickX / rect.width;
        const timeInSeconds = percent * state.videoDuration;

        addSplitPoint(timeInSeconds);
    });

    // Reset button is handled in main.js via global function or event listener
    // But we can export the reset function
}

export function addSplitPoint(timeInSeconds) {
    const maxPoints = state.maxParts * 2 - 1;

    if (state.splitPoints.length >= maxPoints) {
        alert(`Maximum ${state.maxParts} parts allowed`);
        return;
    }

    if (state.splitPoints.length > 0 && timeInSeconds <= state.splitPoints[state.splitPoints.length - 1]) {
        alert('Split points must be in chronological order');
        return;
    }

    state.splitPoints.push(timeInSeconds);
    updateTimeline();
    updateSegmentInfo();
}

export function resetSplitPoints() {
    state.splitPoints = [];
    updateTimeline();
    updateSegmentInfo();
}

export function updateTimeline() {
    // Clear existing markers
    const existingMarkers = elements.timelineBar.querySelectorAll('.timeline-marker, .timeline-segment');
    existingMarkers.forEach(el => el.remove());

    // Add markers
    state.splitPoints.forEach((time) => {
        const percent = (time / state.videoDuration) * 100;
        const marker = document.createElement('div');
        marker.className = 'timeline-marker';
        marker.style.left = `${percent}%`;
        marker.setAttribute('data-time', formatTime(time));
        elements.timelineBar.appendChild(marker);
    });

    // Add segments
    const segments = getSplitSegments();
    segments.forEach(segment => {
        const startPercent = (segment.start / state.videoDuration) * 100;
        const endPercent = (segment.end / state.videoDuration) * 100;
        const segmentEl = document.createElement('div');
        segmentEl.className = 'timeline-segment';
        segmentEl.style.left = `${startPercent}%`;
        segmentEl.style.width = `${endPercent - startPercent}%`;
        elements.timelineBar.appendChild(segmentEl);
    });

    updateInstruction();
}

function updateInstruction() {
    const partNum = Math.floor(state.splitPoints.length / 2) + 1;
    const isStart = state.splitPoints.length % 2 === 0;

    if (state.splitPoints.length === 0) {
        elements.timelineInstruction.textContent = 'Click to set Part 1 start';
    } else if (state.splitPoints.length >= state.maxParts * 2 - 1) {
        elements.timelineInstruction.textContent = `Maximum ${state.maxParts} parts set`;
    } else {
        elements.timelineInstruction.textContent = `Click to set Part ${partNum} ${isStart ? 'start' : 'end'}`;
    }
}

function updateSegmentInfo() {
    const segments = getSplitSegments();
    elements.splitSegments.innerHTML = '';

    segments.forEach((segment, index) => {
        const div = document.createElement('div');
        div.className = 'segment-info';
        div.innerHTML = `
            <span class="segment-name">Part ${index + 1}</span>
            <span class="segment-time">${formatTime(segment.start)} → ${formatTime(segment.end)} (${formatDuration(segment.end - segment.start)})</span>
        `;
        elements.splitSegments.appendChild(div);
    });
}

function getSplitSegments() {
    const segments = [];
    for (let i = 0; i < state.splitPoints.length; i += 2) {
        const start = state.splitPoints[i];
        const end = state.splitPoints[i + 1] || state.videoDuration;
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

export function updateTimelineDuration() {
    if (state.videoInfo && state.videoInfo.duration) {
        state.videoDuration = state.videoInfo.duration;
        elements.timelineDuration.textContent = formatTime(state.videoDuration);
    }
}
