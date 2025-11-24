# 窗口居中功能实现总结

## 📋 需求
1. 程序启动时自动放置在屏幕正中间
2. 所有弹出窗口放到程序的正中间

## ✅ 已完成的修改

### 1. 主窗口启动居中 (`gui.py`)

**修改位置**: `App.__init__` 方法

**修改内容**:
- 在初始化时先设置窗口大小但不居中
- 在所有UI组件创建完成后，调用 `update_idletasks()` 确保窗口完全渲染
- 最后调用 `center_window(1100, 900)` 将窗口居中显示

```python
# 第27-30行：初始化时设置窗口大小
self.title(self.tr("app_title"))
# Set initial geometry, will be centered after window is created
self.geometry("1100x900")

# 第133-137行：所有组件创建完成后居中窗口
self.show_frame("transcode")

# Center window after all widgets are created
self.update_idletasks()  # Ensure window is fully rendered
self.center_window(1100, 900)
```

### 2. 文件对话框居中

**修改的函数**:
- `select_file()` - 选择视频文件
- `select_output_dir()` - 选择输出目录
- `select_audio_file()` (第622行) - 选择音频文件
- `save_subtitle_file()` - 保存字幕文件
- `select_extract_file()` - 选择要提取音频的文件
- `select_merge_video_file()` - 选择要合并的视频文件
- `select_audio_file()` (第762行) - 选择音频文件（合并用）
- `select_normalize_file()` - 选择要标准化的文件
- `select_output_dir_setting()` - 设置中选择输出目录

**修改方式**: 在所有 `filedialog` 调用中添加 `parent=self` 参数

**示例**:
```python
# 修改前
file_path = filedialog.askopenfilename(
    title="Select Video File",
    filetypes=[...]
)

# 修改后
file_path = filedialog.askopenfilename(
    parent=self,  # 添加此参数
    title="Select Video File",
    filetypes=[...]
)
```

### 3. 消息框居中

**修改的函数**:
- `_run_split_custom()` - 分割完成消息
- `start_extract_audio()` - 提取音频错误消息
- `_run_extract()` - 提取完成/错误消息
- `start_merge_audio()` - 合并音频错误消息
- `_run_merge()` - 合并完成/错误消息
- `start_normalize_audio()` - 标准化错误消息
- `_run_normalize()` - 标准化完成/错误消息
- `_run_transcode()` (两处) - 转码完成消息
- `save_settings()` - 设置保存消息
- `burn_subtitles()` - 字幕烧录消息

**修改方式**: 确保所有 `CTkMessagebox` 调用都包含 `master=self` 参数

**示例**:
```python
# 修改前
CTkMessagebox(title="Error", message="...", icon="cancel")

# 修改后
CTkMessagebox(master=self, title="Error", message="...", icon="cancel")
```

### 4. 修复缺失的函数定义

添加了以下缺失的函数:
- `burn_subtitles()` - 字幕烧录功能（占位实现）
- `create_gif_frame()` - GIF转换界面（占位实现）
- `create_merge_frame()` - 视频合并界面（占位实现）
- `create_settings_frame()` - 设置界面（修复了缺失的函数头）

## 🧪 测试方法

### 方法1: 运行测试脚本
```bash
python test_window_centering.py
```

测试脚本会验证:
1. ✅ 主窗口是否在屏幕中央
2. ✅ 文件选择对话框是否在主窗口中央
3. ✅ 文件夹选择对话框是否在主窗口中央
4. ✅ 消息框是否在主窗口中央

### 方法2: 运行主程序
```bash
python gui.py
```

手动测试:
1. 启动程序，观察主窗口是否在屏幕中央
2. 点击"Select Video File"，观察文件对话框是否在主窗口中央
3. 执行任何操作（转码、分割等），观察完成消息框是否在主窗口中央

## 📝 技术说明

### 为什么需要 `update_idletasks()`?

在Tkinter/CustomTkinter中，窗口的实际大小在所有组件创建完成前可能不准确。调用 `update_idletasks()` 会:
1. 强制Tkinter处理所有待处理的几何管理任务
2. 确保窗口大小已经根据内容正确计算
3. 使得后续的 `winfo_screenwidth()` 等方法返回准确值

### `parent=self` vs `master=self`

- **`parent`**: 用于 `tkinter.filedialog` 函数，指定父窗口
- **`master`**: 用于 `CTkMessagebox` 等对话框组件，指定主窗口

两者作用相同，都是让弹出窗口相对于指定窗口居中显示。

## ✨ 效果

修改后的程序将具有以下特性:

1. **启动体验更好**: 程序窗口总是出现在屏幕中央，而不是屏幕左上角
2. **操作更流畅**: 所有对话框都在主窗口中央弹出，用户视线不需要大范围移动
3. **更专业**: 符合现代桌面应用的用户体验标准

## 🔍 相关文件

- `gui.py` - 主要修改文件
- `test_window_centering.py` - 测试脚本（新增）
- `WINDOW_CENTERING_SUMMARY.md` - 本文档（新增）

## 📚 参考

- [CustomTkinter 文档](https://customtkinter.tomschimansky.com/)
- [Tkinter geometry 管理](https://docs.python.org/3/library/tkinter.html#window-manager)
- [CTkMessagebox 文档](https://github.com/Akascape/CTkMessagebox)
