# 字幕功能调试指南

## 已添加的调试日志

### 前端调试日志 (浏览器控制台)

所有调试日志都以 `[DEBUG]` 开头，便于过滤。

#### subtitle.js
- `[DEBUG] startGenerateSubtitles called` - 函数被调用
- `[DEBUG] Provider: xxx` - 选择的服务提供商
- `[DEBUG] API Key length: xxx` - API 密钥长度（不显示实际内容）
- `[DEBUG] API Base URL: xxx` - API 基础 URL
- `[DEBUG] Current file path: xxx` - 当前文件路径
- `[DEBUG] No API key provided` - 未提供 API 密钥
- `[DEBUG] Sending generate subtitle request: {...}` - 发送的完整请求
- `[DEBUG] Setting button to loading state` - 设置按钮为加载状态
- `[DEBUG] Warning: startBtn not found` - 找不到开始按钮
- `[DEBUG] handleSubtitleGenerated called` - 收到字幕结果
- `[DEBUG] Subtitle content length: xxx` - 字幕内容长度
- `[DEBUG] Subtitle preview (first 200 chars): xxx` - 字幕前 200 字符预览
- `[DEBUG] Elements found: {...}` - 找到的 DOM 元素
- `[DEBUG] Subtitle result area displayed successfully` - 结果区域显示成功

#### websocket.js
- `[DEBUG] WebSocket received message: {...}` - 收到的所有 WebSocket 消息
- `[DEBUG] File selected: xxx` - 文件选择
- `[DEBUG] Output directory selected: xxx` - 输出目录选择
- `[DEBUG] Subtitle file selected: xxx` - 字幕文件选择
- `[DEBUG] Merge audio file selected: xxx` - 合并音频文件选择
- `[DEBUG] Error received: xxx` - 收到错误消息
- `[DEBUG] Subtitle generated, calling handler` - 收到字幕生成完成消息
- `[DEBUG] Unknown message type: xxx` - 未知消息类型

### 后端调试日志 (终端/命令行)

#### main.py
- `[DEBUG] Received WebSocket message: xxx` - 收到的所有 WebSocket 消息类型
- `[DEBUG] Received start_generate_subtitle request` - 收到字幕生成请求
- `[DEBUG] Input path: xxx` - 输入文件路径
- `[DEBUG] Provider: xxx` - 服务提供商
- `[DEBUG] API Base URL: xxx` - API 基础 URL
- `[DEBUG] API Key length: xxx` - API 密钥长度
- `[DEBUG] Starting subtitle generation...` - 开始生成字幕
- `[DEBUG] Sending update: xxx` - 发送的更新类型
- `[DEBUG] Subtitle generation completed` - 字幕生成完成

## 调试步骤

### 1. 打开浏览器控制台
```
按 F12 → Console 标签
在过滤器中输入: DEBUG
```

### 2. 打开后端终端
查看运行 `run.bat` 的终端窗口

### 3. 测试字幕生成功能
1. 选择一个视频文件
2. 切换到 "Generate Subtitles (AI)" 模式
3. 输入 API Key
4. 点击 "Generate Subtitles (AI)" 按钮

### 4. 观察日志流程

#### 正常流程应该是：

**前端（浏览器控制台）：**
```
[DEBUG] startGenerateSubtitles called
[DEBUG] Provider: openai (或 groq/aliyun)
[DEBUG] API Key length: 51 (示例)
[DEBUG] API Base URL: https://api.openai.com/v1
[DEBUG] Current file path: E:\path\to\video.mp4
[DEBUG] Sending generate subtitle request: {type: "start_generate_subtitle", ...}
[DEBUG] Setting button to loading state
[DEBUG] WebSocket received message: {type: "log", data: "🎬 Input: video.mp4"}
[DEBUG] WebSocket received message: {type: "log", data: "🤖 Sending audio to OPENAI..."}
... (更多日志消息)
[DEBUG] WebSocket received message: {type: "subtitle_generated", content: "1\n00:00:00..."}
[DEBUG] Subtitle generated, calling handler
[DEBUG] handleSubtitleGenerated called
[DEBUG] Subtitle content length: 1234
[DEBUG] Subtitle preview (first 200 chars): 1\n00:00:00,000 --> 00:00:02,000\nHello...
[DEBUG] Elements found: {resultArea: true, preview: true, btn: true}
[DEBUG] Subtitle result area displayed successfully
```

**后端（终端）：**
```
[DEBUG] Received WebSocket message: start_generate_subtitle
[DEBUG] Received start_generate_subtitle request
[DEBUG] Input path: E:\path\to\video.mp4
[DEBUG] Provider: openai
[DEBUG] API Base URL: https://api.openai.com/v1
[DEBUG] API Key length: 51
[DEBUG] Starting subtitle generation...
[DEBUG] Sending update: log
[DEBUG] Sending update: log
... (更多更新)
[DEBUG] Sending update: subtitle_generated
[DEBUG] Subtitle generation completed
```

### 5. 常见问题诊断

#### 问题 A: 点击按钮无反应
**检查：**
- 前端是否有 `[DEBUG] startGenerateSubtitles called`？
  - **没有** → 按钮点击事件未绑定，检查 `main.js` 中的 `window.startProcessing`
  - **有** → 继续下一步

#### 问题 B: 前端发送请求但后端未收到
**检查：**
- 前端有 `[DEBUG] Sending generate subtitle request`？
- 后端有 `[DEBUG] Received WebSocket message: start_generate_subtitle`？
  - **前端有，后端没有** → WebSocket 连接断开或消息未发送
  - **都有** → 继续下一步

#### 问题 C: 后端处理但前端未收到结果
**检查：**
- 后端有 `[DEBUG] Sending update: subtitle_generated`？
- 前端有 `[DEBUG] WebSocket received message: {type: "subtitle_generated"}`？
  - **后端有，前端没有** → WebSocket 连接问题
  - **都有但未调用 handler** → 检查 `websocket.js` 中的消息处理

#### 问题 D: 收到结果但未显示
**检查：**
- 前端有 `[DEBUG] handleSubtitleGenerated called`？
- `[DEBUG] Elements found` 中所有元素都是 `true`？
  - **有 false** → HTML 元素 ID 不匹配或元素不存在

#### 问题 E: API 错误
**检查后端日志中的错误信息：**
- `API Error: ...` - API 调用失败
- `Invalid API key` - API 密钥无效
- `Rate limit exceeded` - 超出速率限制
- `Connection timeout` - 连接超时

## 如何过滤日志

### 浏览器控制台
```javascript
// 只看 DEBUG 日志
在过滤器输入: DEBUG

// 排除扩展错误
在过滤器输入: -content_script

// 只看特定功能
在过滤器输入: subtitle
```

### 后端终端
```powershell
# 如果输出太多，可以重定向到文件
.\run.bat > debug.log 2>&1

# 然后用文本编辑器查看 debug.log
```

## 移除调试日志

调试完成后，如果想移除这些日志：

### 前端
在 `subtitle.js` 和 `websocket.js` 中搜索 `console.log('[DEBUG]'` 并删除或注释掉

### 后端
在 `main.py` 中搜索 `print(f"[DEBUG]"` 并删除或注释掉

## 性能影响

这些调试日志对性能影响很小：
- 前端：每个日志约 0.1ms
- 后端：每个日志约 0.5ms
- 可以长期保留，只在需要时查看
