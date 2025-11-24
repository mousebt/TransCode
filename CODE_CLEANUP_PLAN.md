# 代码清理计划

## 需要清理的内容

### 1. transcoder.py - 重复的 print 语句

**问题：** 很多方法中有重复的 `print()` 语句，这些应该统一使用 `yield {"type": "log"}` 来传递到 GUI

**需要清理的位置：**

#### split_media_segments_v2 方法（第 891-967 行）

**当前代码问题：**
```python
# 第 893 行 - 重复的 print
print(f"DEBUG: split_media_segments_v2 called with {len(segments)} segments")

# 第 922 行 - 重复的 print
print(f"Executing (copy): {' '.join(cmd)}")

# 第 935 行 - 重复的 print  
print(f"Stream copy failed (code {process.returncode}), trying re-encode...")

# 第 946 行 - 重复的 print
print(f"Executing (re-encode): {' '.join(cmd)}")
```

**应该改为：**
```python
# 在方法开始添加
import hashlib
yield {"type": "log", "data": f"DEBUG: split_media_segments_v2 called with {len(segments)} segments"}

# 添加文件名长度检查
if len(base_name) > 50:
    name_hash = hashlib.md5(base_name.encode('utf-8')).hexdigest()[:8]
    original_name = base_name
    base_name = f"{base_name[:50]}_{name_hash}"
    yield {"type": "log", "data": f"⚠️ Filename too long, shortened from '{original_name}' to '{base_name}'"}

yield {"type": "log", "data": f"Output directory: {split_dir}"}

# 在执行 FFmpeg 命令前
cmd_str = ' '.join(cmd)
yield {"type": "log", "data": f"Executing (copy): {cmd_str}"}

# 在重试时
stderr = await process.stderr.read()
error_msg = stderr.decode('utf-8', errors='ignore')
yield {"type": "log", "data": f"Stream copy failed (code {process.returncode}), trying re-encode..."}
yield {"type": "log", "data": f"Error: {error_msg[:200]}"}

cmd_str = ' '.join(cmd)
yield {"type": "log", "data": f"Executing (re-encode): {cmd_str}"}

# 成功时改进
yield {"type": "log", "data": f"✅ Segment {i+1} created: {os.path.basename(output_file)}"}
```

### 2. 其他文件中的 print 语句

transcoder.py 中还有很多其他方法使用 `print()`，但这些可能是有意保留的（用于控制台调试）。
如果需要，可以考虑：
- 保留 print() 用于开发调试
- 同时添加 yield log 用于 GUI 显示

### 3. 无用的注释

**需要检查的文件：**
- core/transcoder.py
- core/batch_processor.py
- ui/main_window.py
- features/audio/cut.py

**清理原则：**
- 删除过时的 TODO 注释
- 删除注释掉的旧代码
- 保留有用的说明性注释
- 保留文档字符串（docstring）

### 4. 未使用的导入

运行以下命令检查未使用的导入：
```bash
# 需要安装 autoflake
pip install autoflake
autoflake --check --remove-all-unused-imports -r .
```

### 5. 代码格式化

建议使用 black 进行代码格式化：
```bash
pip install black
black core/ ui/ features/ utils/
```

## 优先级

### 高优先级（立即处理）
1. ✅ split_media_segments_v2 方法 - 添加完整的 yield log 语句
2. 删除重复的 print 语句（或保留但添加 yield）

### 中优先级（可选）
3. 清理无用注释
4. 检查未使用的导入

### 低优先级（建议）
5. 代码格式化
6. 类型注解

## 具体修改建议

### 修改 1: split_media_segments_v2 完整版本

打开 `core/transcoder.py`，将第 891-967 行替换为：

```python
async def split_media_segments_v2(self, input_path, output_path, segments):
    """Split media into segments."""
    import hashlib
    
    yield {"type": "log", "data": f"DEBUG: split_media_segments_v2 called with {len(segments)} segments"}
    split_dir = os.path.dirname(output_path)
    base_name = os.path.splitext(os.path.basename(input_path))[0]
    ext = os.path.splitext(input_path)[1]
    
    # Handle long filenames (Windows path limit is 260 chars)
    if len(base_name) > 50:
        name_hash = hashlib.md5(base_name.encode('utf-8')).hexdigest()[:8]
        original_name = base_name
        base_name = f"{base_name[:50]}_{name_hash}"
        yield {"type": "log", "data": f"⚠️ Filename too long, shortened from '{original_name}' to '{base_name}'"}
    
    os.makedirs(split_dir, exist_ok=True)
    yield {"type": "log", "data": f"Output directory: {split_dir}"}
    
    total_segments = len(segments)
    
    for i, seg in enumerate(segments):
        start = seg['start']
        end = seg['end']
        seg_duration = end - start
        
        output_file = os.path.join(split_dir, f"{base_name}_part{i+1:03d}{ext}")
        
        # Try stream copy first (fastest, lossless)
        cmd = [
            'ffmpeg', '-y',
            '-ss', str(start),
            '-i', input_path,
            '-t', str(seg_duration),
            '-c', 'copy',
            '-vn',
            output_file
        ]
        
        cmd_str = ' '.join(cmd)
        yield {"type": "log", "data": f"Executing (copy): {cmd_str}"}
        
        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        
        self.process = process
        await process.wait()
        
        if process.returncode != 0:
            # Fallback: Re-encode
            stderr = await process.stderr.read()
            error_msg = stderr.decode('utf-8', errors='ignore')
            yield {"type": "log", "data": f"Stream copy failed (code {process.returncode}), trying re-encode..."}
            yield {"type": "log", "data": f"Error: {error_msg[:200]}"}
            
            cmd = [
                'ffmpeg', '-y',
                '-ss', str(start),
                '-i', input_path,
                '-t', str(seg_duration),
                '-vn',
                output_file
            ]
            
            cmd_str = ' '.join(cmd)
            yield {"type": "log", "data": f"Executing (re-encode): {cmd_str}"}
            
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            self.process = process
            await process.wait()
        
        if process.returncode != 0:
            stderr = await process.stderr.read()
            error_msg = stderr.decode('utf-8', errors='ignore')
            yield {"type": "error", "data": f"Failed to split segment {i+1}: {error_msg}"}
        else:
            yield {"type": "log", "data": f"✅ Segment {i+1} created: {os.path.basename(output_file)}"}
            
        percent = ((i + 1) / total_segments) * 100
        yield {"type": "progress", "data": {"percent": percent}}
        
    yield {"type": "complete", "data": f"Split into {total_segments} segments"}
```

**关键改进：**
1. 添加了 `import hashlib`
2. 添加了文件名长度检查和自动缩短
3. 所有调试信息都通过 `yield log` 传递
4. 删除了所有 `print()` 语句
5. 改进了错误处理，显示详细错误信息
6. 使用 ✅ 符号美化成功消息

## 测试

修改后，重新运行程序，你应该能在 GUI 日志窗口看到：
- DEBUG 信息
- 文件名缩短警告（如果需要）
- 输出目录
- FFmpeg 命令
- 执行状态
- 成功/失败消息
