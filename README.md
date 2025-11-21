# NVENC Video Transcoder

一个基于 **FastAPI + WebSocket + FFmpeg NVENC** 的现代化视频转码工具。

## ✨ 特性

- 🚀 **GPU 加速**: 利用 NVIDIA NVENC 硬件编码器，转码速度极快
- 🎨 **现代化界面**: 毛玻璃效果、深色主题、实时进度显示
- 📊 **实时反馈**: WebSocket 实时推送转码进度、FPS、速度
- 🔧 **灵活配置**: 支持多种预设 (P1-P7)，平衡速度与质量
- 💻 **混合开发**: Python 后端 + Web 前端，轻量且强大

## 🛠️ 技术栈

- **后端**: Python 3.8+, FastAPI, Uvicorn
- **前端**: HTML5, CSS3, Vanilla JavaScript
- **核心**: FFmpeg (with NVENC support)
- **通信**: WebSocket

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
python main.py
```
然后在浏览器打开 `http://127.0.0.1:8000`

## 📖 使用说明

1. 启动应用后，浏览器会自动打开
2. 点击拖拽区域，选择要转码的视频文件
3. 在设置面板选择预设 (P1=最快, P4=平衡, P7=最高质量)
4. 点击 "Start Transcoding" 开始转码
5. 实时查看进度条、FPS、转码速度
6. 完成后，输出文件将保存在原文件同目录，文件名后缀 `_nvenc`

## 🎯 项目结构

```
TranscoderByNvda/
├── main.py                 # FastAPI 服务器入口
├── core/
│   ├── __init__.py
│   └── transcoder.py       # FFmpeg 封装逻辑
├── static/
│   ├── index.html          # 前端页面
│   ├── style.css           # 样式表
│   └── script.js           # 前端逻辑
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
- [FastAPI](https://fastapi.tiangolo.com/)
- [NVIDIA Video Codec SDK](https://developer.nvidia.com/nvidia-video-codec-sdk)
