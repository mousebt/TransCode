import { state } from './state.js';
import { elements } from './ui.js';
import { send } from './websocket.js';

export function startTranscode() {
    const message = {
        type: 'start_transcode',
        input_path: state.currentFilePath,
        output_directory: elements.outputPath.value,
        codec: elements.codecSelect.value,
        preset: 'p4', // Default preset
        quality: parseInt(elements.qualitySlider.value),
        hw_decode: elements.hwDecodeCheck.checked,
        resolution: elements.resolutionSelect.value,
        burn_subtitle: elements.burnSubtitleCheck.checked,
        subtitle_path: state.currentSubtitlePath
    };

    console.log('Sending transcode request:', message);
    send(message);
}

export function initTranscodeEvents() {
    // Quality slider update
    elements.qualitySlider.addEventListener('input', (e) => {
        const value = e.target.value;
        let desc = 'Recommended';
        if (value < 20) desc = 'Excellent';
        else if (value > 30) desc = 'Lower Quality';
        elements.qualityValue.textContent = `${value} (${desc})`;

        // Import dynamically to avoid circular dependency issues if any, 
        // or just use the function from ui.js since it's exported
        import('./ui.js').then(module => module.checkQualityWarning());
    });

    // Subtitle checkbox handler
    elements.burnSubtitleCheck.addEventListener('change', (e) => {
        elements.subtitleFileGroup.style.display = e.target.checked ? 'block' : 'none';
    });
}
