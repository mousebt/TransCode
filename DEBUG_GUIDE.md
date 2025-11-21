# 前后端通信调试指南

## 问题症状
- 前端界面卡住，显示 "Generating..." 或其他加载状态
- 后端日志没有明显错误
- WebSocket 显示已连接

## 调试步骤

### 1. 检查浏览器控制台
```
按 F12 打开开发者工具 → Console 标签
查看是否有 JavaScript 错误（红色文本）
```

### 2. 检查 WebSocket 消息
```
F12 → Network 标签 → WS (WebSocket) 过滤器
点击 WebSocket 连接 → Messages 标签
查看发送和接收的消息
```

### 3. 检查后端日志
```
查看运行 run.bat 的终端窗口
查找 Python 异常堆栈信息
查找 ERROR 或 WARNING 级别的日志
```

### 4. 常见问题排查

#### 问题 A: 前端发送消息但后端无响应
**可能原因：**
- 后端消息处理器中缺少对应的 `message['type']` 处理
- 后端处理过程中抛出异常但未捕获

**解决方法：**
1. 在 `main.py` 的 WebSocket 处理函数中添加日志：
```python
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            print(f"[DEBUG] Received message: {message}")  # 添加调试日志
            
            if message['type'] == 'your_message_type':
                # 处理逻辑
                pass
```

2. 在处理逻辑中添加 try-except：
```python
try:
    # 你的处理逻辑
    async for update in some_generator():
        await websocket.send_json(update)
except Exception as e:
    print(f"[ERROR] {str(e)}")
    await websocket.send_json({"type": "error", "data": str(e)})
```

#### 问题 B: 后端发送消息但前端无反应
**可能原因：**
- 前端 `websocket.js` 中缺少对应的消息类型处理
- 消息字段名称不匹配（如后端发 `content`，前端读 `data`）

**解决方法：**
1. 在 `websocket.js` 的 `onmessage` 中添加日志：
```javascript
ws.onmessage = (event) => {
    const msg = JSON.parse(event.data);
    console.log('[DEBUG] Received:', msg);  // 添加调试日志
    
    if (msg.type === 'your_message_type') {
        // 处理逻辑
    }
};
```

2. 确保消息类型匹配：
```javascript
// 后端发送
await websocket.send_json({"type": "subtitle_generated", "content": "..."})

// 前端接收
else if (msg.type === 'subtitle_generated') {
    handleSubtitleGenerated(msg.content);  // 注意字段名要对应
}
```

#### 问题 C: 按钮点击无反应
**可能原因：**
- 全局函数未正确暴露到 `window` 对象
- 函数名拼写错误
- 事件监听器未正确绑定

**解决方法：**
1. 检查 `main.js` 中的全局函数定义：
```javascript
// 正确方式
window.yourFunction = () => {
    // 逻辑
};

// 或者
window.yourFunction = yourFunction;
```

2. 在浏览器控制台测试：
```javascript
// 输入以下命令测试函数是否存在
typeof window.yourFunction
// 应该返回 "function"
```

### 5. 添加调试日志的最佳实践

#### 前端调试
```javascript
// 在关键位置添加 console.log
console.log('[DEBUG] Button clicked');
console.log('[DEBUG] Sending message:', message);
console.log('[DEBUG] Received response:', response);
```

#### 后端调试
```python
# 使用 print 或 logging
print(f"[DEBUG] Processing request: {message}")
print(f"[DEBUG] Generated result: {result}")

# 或使用 logging 模块
import logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)
logger.debug(f"Processing: {message}")
```

### 6. 快速定位问题的技巧

1. **二分法排查**：在代码中间位置添加日志，确定问题在前半部分还是后半部分
2. **对比工作代码**：找一个正常工作的功能，对比消息流程
3. **检查数据流向**：
   ```
   用户点击 → 前端事件 → WebSocket 发送 → 后端接收 → 后端处理 → WebSocket 发送 → 前端接收 → UI 更新
   ```
   在每个环节添加日志，找出中断的位置

### 7. 本次问题总结

**问题：** 字幕生成功能卡住
**原因：** 前端 `websocket.js` 缺少 `subtitle_generated` 消息类型的处理
**解决：** 
1. 导入 `handleSubtitleGenerated` 函数
2. 在 `onmessage` 中添加对应的 case 分支

**教训：** 
- 添加新功能时，确保前后端消息类型完全匹配
- 在开发时先添加调试日志，确认消息流通后再移除
- 使用浏览器 Network 标签的 WS 过滤器查看实时消息
