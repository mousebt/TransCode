# 项目进度与计划

## ✅ 今天完成的工作 (2025-11-20)

1.  **UI 重构与模块化**：
    *   将庞大的 `script.js` 拆分为 `main.js`, `state.js`, `ui.js`, `websocket.js`, `transcode.js`, `split.js`, `audio.js`, `subtitle.js` 等模块。
    *   修复了 HTML 结构重复的问题。
    *   优化了 CSS 样式，特别是深色模式下的下拉菜单和新面板。

2.  **功能增强**：
    *   **视频信息显示**：添加了详细的源视频信息面板（编码、分辨率、码率等）。
    *   **可视化分割**：实现了基于时间轴点击的视频分割功能。
    *   **音频提取**：添加了提取音频为 MP3, AAC, WAV, FLAC 的功能。
    *   **音频合并**：添加了替换视频音轨的功能。

3.  **AI 字幕生成 (前端部分)**：
    *   设计并实现了 AI 字幕生成的 UI 面板。
    *   实现了 API Key 输入、字幕预览、保存和烧录选项的前端逻辑。
    *   完成了 `subtitle.js` 模块的编写。

## ✅ 今天完成的工作 (2025-11-21)

1.  **后端实现 AI 字幕功能**：
    *   ✅ 在 `main.py` 中添加了 WebSocket 消息处理 (`start_generate_subtitle`, `save_generated_subtitle`, `burn_generated_subtitle`)。
    *   ✅ 在 `core/transcoder.py` 中实现了核心逻辑：
        *   集成 `openai` 库调用 Whisper API。
        *   实现了音频提取和 SRT 格式化。
        *   实现了带有样式支持（位置、边框、发光）的字幕烧录功能。
    *   ✅ 更新了 `requirements.txt` 添加 `openai` 依赖。

2.  **前端功能**：
    *   ✅ 之前已完成 `subtitle.js` 和相关 UI。

## 📅 下一步计划 (Next Steps)

1.  **功能测试**：
    *   测试 AI 字幕生成的准确性和速度。
    *   测试字幕烧录的各种样式效果（顶部/底部/居中，轮廓/方框/发光）。
    *   验证 API Key 的处理和错误反馈。

2.  **文档更新**：
    *   更新 `README.md` 说明如何使用 AI 字幕功能。
    *   更新 `TODO.md` 标记任务完成。

3.  **代码优化**：
    *   考虑添加字幕生成的进度条（目前是提取音频有进度，API 调用是阻塞的）。
    *   优化临时文件清理逻辑。

## 📝 备注
- 请确保运行 `pip install -r requirements.txt` 安装新依赖。
- 需要有效的 OpenAI API Key 才能使用字幕生成功能。
