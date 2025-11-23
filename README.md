# NVENC Video Transcoder

一个基于 **Python + CustomTkinter + FFmpeg NVENC** 的现代化视频转码工具。

## ✨ 特性

- 🚀 **GPU 加速**: 利用 NVIDIA NVENC 硬件编码器，转码速度极快
- 🎨 **现代化界面**: 基于 CustomTkinter 的深色主题 GUI
- 📊 **实时反馈**: 实时显示转码进度、FPS、速度
- 🔧 **灵活配置**: 支持多种预设 (P1-P7)，平衡速度与质量
- ✂️ **视频分割**: 支持无损视频分割
- 🎵 **音频工具**: 支持音频提取和替换
- 🤖 **AI 字幕**: 集成 OpenAI/Groq API 自动生成字幕

## 🛠️ 技术栈

- **界面**: Python CustomTkinter
- **核心**: FFmpeg (with NVENC support)
- **AI**: OpenAI API (用于字幕生成)

## 📋 系统要求

- Windows 10/11
- NVIDIA GPU (支持 NVENC，如 GTX 10 系列及以上)
- 最新 NVIDIA 驱动
- Python 3.8+
- FFmpeg (编译时包含 `--enable-nvenc`)

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 验证 FFmpeg

确保 FFmpeg 已安装并支持 NVENC:

```bash
ffmpeg -version
ffmpeg -h encoder=h264_nvenc
```

如果提示找不到编码器，请下载支持 NVENC 的 FFmpeg 版本。

### 3. 启动应用

**方式 A: 使用启动脚本**
```bash
run.bat
```

**方式 B: 手动启动**
```bash
python gui.py
```

## 📖 使用说明

1. 启动应用后，会出现图形界面
2. 点击 "Select Video File" 选择要转码的视频文件
3. 在左侧菜单切换不同功能：
   - **Transcode**: 视频转码，支持 H.264/H.265，调整质量和预设
   - **Split**: 视频分割，在时间轴上点击设置分割点
   - **Audio Tools**: 提取音频或替换视频音频
   - **AI Subtitles**: 输入 API Key 生成字幕并烧录
4. 点击底部的开始按钮执行任务
5. 完成后，输出文件将保存在指定的输出目录 (默认 `E:\OUTPUT`)

## 🎯 项目结构

```
TranscoderByNvda/
├── gui.py                  # GUI 入口
├── core/
│   ├── __init__.py
│   └── transcoder.py       # FFmpeg 封装逻辑
├── requirements.txt        # Python 依赖
├── run.bat                 # 启动脚本
├── TODO.md                 # 开发计划
└── README.md               # 本文件
```

## 🔧 FFmpeg 参数说明

默认使用的命令模板:
```bash
ffmpeg -y -hwaccel cuda -i INPUT \
  -c:v h264_nvenc \
  -preset p4 \
  -cq 23 \
  -c:a copy \
  OUTPUT
```

- `-hwaccel cuda`: CUDA 硬件加速解码
- `-c:v h264_nvenc`: NVIDIA H.264 编码器
- `-preset p4`: 预设 (p1-p7，数字越大质量越好但速度越慢)
- `-cq 23`: 恒定质量 (18-28 推荐)
- `-c:a copy`: 音频直接复制

## 📝 TODO

查看 [TODO.md](TODO.md) 了解详细的开发计划和待实现功能。

## 📄 许可证

MIT License - 自用工具，随意修改。

## 🙏 致谢

- [FFmpeg](https://ffmpeg.org/)
- [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter)
- [NVIDIA Video Codec SDK](https://developer.nvidia.com/nvidia-video-codec-sdk)
