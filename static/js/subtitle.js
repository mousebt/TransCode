import { state } from './state.js';
import { elements, appendLog } from './ui.js';
import { send } from './websocket.js';

export function initSubtitleEvents() {
    const apiKeyInput = document.getElementById('apiKeyInput');
    const providerSelect = document.getElementById('providerSelect');
    const baseUrlGroup = document.getElementById('baseUrlGroup');
    const apiKeyHelp = document.getElementById('apiKeyHelp');

    // Check if we have a stored key in localStorage (optional convenience)
    const storedKey = localStorage.getItem('openai_api_key');
    if (storedKey) {
        apiKeyInput.value = storedKey;
    }

    apiKeyInput.addEventListener('change', (e) => {
        localStorage.setItem('openai_api_key', e.target.value);
    });

    providerSelect.addEventListener('change', (e) => {
        const provider = e.target.value;
        const apiBaseUrlInput = document.getElementById('apiBaseUrlInput');

        if (provider === 'aliyun') {
            baseUrlGroup.style.display = 'none';
            apiKeyHelp.textContent = 'Required. Enter your DashScope API Key.';
        } else if (provider === 'groq') {
            baseUrlGroup.style.display = 'block';
            apiBaseUrlInput.value = 'https://api.groq.com/openai/v1';
            apiKeyHelp.innerHTML = 'Required. Get a free key at <a href="https://console.groq.com/keys" target="_blank" style="color: var(--primary-color);">console.groq.com</a>';
        } else {
            baseUrlGroup.style.display = 'block';
            apiBaseUrlInput.value = ''; // Clear for default OpenAI
            apiKeyHelp.textContent = 'Required. Supports OpenAI or compatible 3rd party keys.';
        }
    });
}

export function startGenerateSubtitles() {
    console.log('[DEBUG] startGenerateSubtitles called');

    const apiKey = document.getElementById('apiKeyInput').value;
    const apiBaseUrl = document.getElementById('apiBaseUrlInput').value;
    const provider = document.getElementById('providerSelect').value;

    console.log('[DEBUG] Provider:', provider);
    console.log('[DEBUG] API Key length:', apiKey ? apiKey.length : 0);
    console.log('[DEBUG] API Base URL:', apiBaseUrl);
    console.log('[DEBUG] Current file path:', state.currentFilePath);

    if (!apiKey) {
        console.log('[DEBUG] No API key provided');
        alert('Please enter your API Key to use the service.');
        return;
    }

    const message = {
        type: 'start_generate_subtitle',
        input_path: state.currentFilePath,
        api_key: apiKey,
        api_base_url: apiBaseUrl || null,
        provider: provider
    };

    console.log('[DEBUG] Sending generate subtitle request:', message);
    send(message);

    // Show loading state in button
    const btn = document.getElementById('startBtn');
    if (btn) {
        console.log('[DEBUG] Setting button to loading state');
        btn.textContent = 'Generating... (This may take a while)';
        btn.disabled = true;
    } else {
        console.log('[DEBUG] Warning: startBtn not found');
    }
}

export function handleSubtitleGenerated(content) {
    console.log('[DEBUG] handleSubtitleGenerated called');
    console.log('[DEBUG] Subtitle content length:', content ? content.length : 0);
    console.log('[DEBUG] Subtitle preview (first 200 chars):', content ? content.substring(0, 200) : 'null');

    const resultArea = document.getElementById('subtitleResultArea');
    const preview = document.getElementById('subtitlePreview');
    const btn = document.getElementById('startBtn');

    console.log('[DEBUG] Elements found:', {
        resultArea: !!resultArea,
        preview: !!preview,
        btn: !!btn
    });

    resultArea.style.display = 'block';
    preview.value = content;

    if (btn) {
        btn.textContent = 'Generate Subtitles (AI)';
        btn.disabled = false;
    }

    console.log('[DEBUG] Subtitle result area displayed successfully');

    // Scroll to result
    resultArea.scrollIntoView({ behavior: 'smooth' });
}

export function saveGeneratedSubtitle() {
    const content = document.getElementById('subtitlePreview').value;
    if (!content) return;

    const message = {
        type: 'save_generated_subtitle',
        content: content,
        input_path: state.currentFilePath, // To suggest filename
        output_directory: elements.outputPath.value
    };

    send(message);
}

export function burnGeneratedSubtitle() {
    const content = document.getElementById('subtitlePreview').value;
    if (!content) return;

    const position = document.getElementById('subPositionSelect').value;
    const style = document.getElementById('subStyleSelect').value;

    const message = {
        type: 'burn_generated_subtitle',
        content: content,
        input_path: state.currentFilePath,
        output_directory: elements.outputPath.value,
        position: position,
        style: style,
        // Transcode settings needed for burning
        codec: elements.codecSelect.value,
        preset: 'p4',  // Use default preset since presetSelect doesn't exist in UI
        quality: parseInt(elements.qualitySlider.value),
        hw_decode: elements.hwDecodeCheck.checked,
        resolution: elements.resolutionSelect.value
    };

    // Hide settings, show dashboard
    document.querySelector('.settings-panel').style.display = 'none'; // Or handle via UI helper
    document.getElementById('dashboard').style.display = 'block';

    send(message);
}
