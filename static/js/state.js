export const state = {
    currentFilePath: null,
    videoInfo: null,
    currentSubtitlePath: null,
    mergeAudioPath: null,
    videoDuration: 0,
    splitPoints: [],
    maxParts: 4
};

export function resetState() {
    state.currentFilePath = null;
    state.videoInfo = null;
    state.currentSubtitlePath = null;
    state.videoDuration = 0;
    state.splitPoints = [];
}
