# Project TODO List

## New Features (Completed ✅)

- [x] **1. Video to GIF Converter**
    - [x] Add "GIF" tab or section in GUI.
    - [x] Add controls for Start Time, Duration, FPS, and Width.
    - [x] Integrate with `transcoder.convert_to_gif`.

- [x] **2. Audio Normalization**
    - [x] Add "Normalize Audio" button in Audio Tools section.
    - [x] Integrate with `transcoder.normalize_audio`.

- [x] **3. Video Merge**
    - [x] Add "Merge Videos" section (new sidebar tab).
    - [x] Allow selecting multiple video files.
    - [x] Integrate with `transcoder.merge_videos`.

## Summary

所有三个新功能已经成功实现：

1. **GIF 制作工具** - 可以将视频转换为高质量的 GIF 动图，支持自定义帧率和宽度
2. **音频标准化** - 使用 EBU R128 标准对音频进行响度标准化处理
3. **视频合并** - 支持选择多个视频文件并无缝合并成一个文件

所有功能都已集成到 GUI 中，并提供了中英文双语支持。
