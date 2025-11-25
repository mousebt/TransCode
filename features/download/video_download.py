"""
视频下载功能模块 (基于 yt-dlp)
"""
import customtkinter as ctk
from tkinter import filedialog
from CTkMessagebox import CTkMessagebox
import os
import threading
import yt_dlp

class VideoDownloadFeature:
    """视频下载功能类"""
    
    def __init__(self, app):
        self.app = app
        self.video_info = None
        self.formats = []
    
    def show_config_dialog(self):
        """显示配置对话框"""
        self.window = ctk.CTkToplevel(self.app)
        self.window.title("视频下载 (YouTube/Bilibili/M3U8)")
        self.window.geometry("700x650")
        
        # 居中显示
        self.window.update_idletasks()
        x = self.app.winfo_x() + (self.app.winfo_width() - 700) // 2
        y = self.app.winfo_y() + (self.app.winfo_height() - 650) // 2
        self.window.geometry(f"700x650+{x}+{y}")
        self.window.transient(self.app)
        self.window.grab_set()
        
        # 1. 视频链接
        ctk.CTkLabel(self.window, text="1. 视频链接 (URL)", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=20, pady=(20, 5))
        
        url_frame = ctk.CTkFrame(self.window, fg_color="transparent")
        url_frame.pack(fill="x", padx=20, pady=5)
        
        self.url_entry = ctk.CTkEntry(url_frame, placeholder_text="粘贴 YouTube, Bilibili 或 M3U8 链接...")
        self.url_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        self.parse_btn = ctk.CTkButton(url_frame, text="解析视频", width=100, command=self.parse_video)
        self.parse_btn.pack(side="left")
        
        # 2. 代理设置 (可选)
        ctk.CTkLabel(self.window, text="2. 代理设置 (可选, 访问YouTube需要)", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=20, pady=(15, 5))
        
        proxy_frame = ctk.CTkFrame(self.window, fg_color="transparent")
        proxy_frame.pack(fill="x", padx=20)
        
        self.proxy_entry = ctk.CTkEntry(proxy_frame, placeholder_text="例如: http://127.0.0.1:7890 或 socks5://127.0.0.1:1080", width=400)
        self.proxy_entry.pack(side="left", padx=(0, 10))
        
        # 从全局设置加载默认代理
        default_proxy = self.app.config.get("default_proxy", "")
        if default_proxy:
            self.proxy_entry.insert(0, default_proxy)
        
        ctk.CTkLabel(proxy_frame, text="支持 HTTP/SOCKS5", text_color="gray").pack(side="left")
        
        # 3. 视频信息
        ctk.CTkLabel(self.window, text="3. 视频信息", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=20, pady=(15, 5))
        
        self.info_label = ctk.CTkLabel(self.window, text="点击 '解析视频' 获取视频信息", text_color="gray", anchor="w", wraplength=600, justify="left")
        self.info_label.pack(fill="x", padx=20, pady=5)
        
        # 4. 格式选择
        ctk.CTkLabel(self.window, text="4. 格式选择", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=20, pady=(15, 5))
        
        format_frame = ctk.CTkFrame(self.window, fg_color="transparent")
        format_frame.pack(fill="x", padx=20)
        
        ctk.CTkLabel(format_frame, text="分辨率:").pack(side="left", padx=(0, 10))
        
        self.format_var = ctk.StringVar(value="最佳质量 (视频+音频)")
        self.format_combo = ctk.CTkComboBox(
            format_frame,
            values=["最佳质量 (视频+音频)", "仅音频 (MP3)", "自定义..."],
            variable=self.format_var,
            width=200,
            state="disabled"
        )
        self.format_combo.pack(side="left", padx=(0, 20))
        
        # 输出格式选择
        ctk.CTkLabel(format_frame, text="格式:").pack(side="left", padx=(0, 10))
        
        self.container_var = ctk.StringVar(value="MP4 (推荐)")
        self.container_combo = ctk.CTkComboBox(
            format_frame,
            values=["MP4 (推荐)", "WebM", "MKV", "自动"],
            variable=self.container_var,
            width=120
        )
        self.container_combo.pack(side="left")
        
        # 5. 高级选项
        ctk.CTkLabel(self.window, text="5. 高级选项", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=20, pady=(15, 5))
        
        opts_frame = ctk.CTkFrame(self.window, fg_color="transparent")
        opts_frame.pack(fill="x", padx=20)
        
        self.playlist_var = ctk.BooleanVar(value=self.app.config.get("default_download_playlist", False))
        ctk.CTkCheckBox(opts_frame, text="下载播放列表", variable=self.playlist_var).pack(side="left", padx=(0, 20))
        
        self.subtitle_var = ctk.BooleanVar(value=self.app.config.get("default_download_subtitle", False))
        ctk.CTkCheckBox(opts_frame, text="下载字幕", variable=self.subtitle_var).pack(side="left")
        
        # 自定义格式选择区域 (初始隐藏)
        self.custom_format_frame = ctk.CTkFrame(self.window)
        
        ctk.CTkLabel(self.custom_format_frame, text="可用格式:", font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=10, pady=(10, 5))
        
        # 格式列表
        self.format_listbox = ctk.CTkTextbox(self.custom_format_frame, height=150)
        self.format_listbox.pack(fill="both", expand=True, padx=10, pady=5)
        
        # 底部按钮
        btn_frame = ctk.CTkFrame(self.window, fg_color="transparent")
        btn_frame.pack(side="bottom", fill="x", pady=20, padx=20)
        
        ctk.CTkButton(btn_frame, text="开始下载", width=120, fg_color="#28a745", hover_color="#218838", command=self.confirm).pack(side="right", padx=10)
        ctk.CTkButton(btn_frame, text="取消", width=100, fg_color="#6c757d", hover_color="#5a6268", command=self.window.destroy).pack(side="right", padx=10)

    def parse_video(self):
        """解析视频信息"""
        url = self.url_entry.get().strip()
        if not url:
            CTkMessagebox(master=self.window, title="提示", message="请先输入视频链接！", icon="warning")
            return
        
        proxy = self.proxy_entry.get().strip()
        
        # 禁用按钮,显示加载状态
        self.parse_btn.configure(state="disabled", text="解析中...")
        self.info_label.configure(text="正在解析视频信息,请稍候...")
        
        def parse_thread():
            try:
                ydl_opts = {
                    'quiet': True,
                    'no_warnings': True,
                }
                
                if proxy:
                    ydl_opts['proxy'] = proxy
                
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    self.video_info = ydl.extract_info(url, download=False)
                    
                    # 更新 UI (在主线程中)
                    self.window.after(0, self.update_video_info)
                    
            except Exception as e:
                error_msg = str(e)
                self.window.after(0, lambda: self.show_parse_error(error_msg))
        
        # 在后台线程中解析
        thread = threading.Thread(target=parse_thread, daemon=True)
        thread.start()
    
    def update_video_info(self):
        """更新视频信息显示"""
        if not self.video_info:
            return
        
        # 提取信息
        title = self.video_info.get('title', '未知')
        duration = self.video_info.get('duration', 0)
        uploader = self.video_info.get('uploader', '未知')
        
        # 格式化时长
        minutes = int(duration // 60)
        seconds = int(duration % 60)
        duration_str = f"{minutes}:{seconds:02d}"
        
        # 更新信息标签
        info_text = f"标题: {title}\n时长: {duration_str} | 作者: {uploader}"
        self.info_label.configure(text=info_text, text_color="#333333")
        
        # 解析可用格式
        self.parse_formats()
        
        # 启用格式选择
        self.format_combo.configure(state="normal")
        
        # 恢复按钮
        self.parse_btn.configure(state="normal", text="重新解析")
    
    def parse_formats(self):
        """解析可用格式"""
        if not self.video_info:
            return
        
        formats = self.video_info.get('formats', [])
        
        # 构建格式选项
        format_options = ["最佳质量 (视频+音频)", "仅音频 (MP3)"]
        
        # 添加常见分辨率
        resolutions = set()
        for fmt in formats:
            if fmt.get('vcodec') != 'none':  # 有视频
                height = fmt.get('height')
                if height:
                    resolutions.add(height)
        
        # 排序分辨率
        for res in sorted(resolutions, reverse=True):
            format_options.append(f"{res}p")
        
        format_options.append("自定义...")
        
        self.format_combo.configure(values=format_options)
        self.format_var.set(format_options[0]) # 默认选中第一个
        self.formats = formats
    
    def show_parse_error(self, error_msg):
        """显示解析错误"""
        self.info_label.configure(text=f"解析失败: {error_msg}", text_color="red")
        self.parse_btn.configure(state="normal", text="重新解析")
        CTkMessagebox(master=self.window, title="解析失败", message=f"无法解析视频信息\n\n错误: {error_msg}", icon="cancel")

    def confirm(self):
        url = self.url_entry.get().strip()
        if not url:
            CTkMessagebox(master=self.window, title="提示", message="请输入视频链接！", icon="warning")
            return
            
        proxy = self.proxy_entry.get().strip()
        playlist = self.playlist_var.get()
        subtitle = self.subtitle_var.get()
        format_choice = self.format_var.get()
        container_choice = self.container_var.get()
        
        # 确定输出容器格式
        container_format = None
        if "MP4" in container_choice:
            container_format = "mp4"
        elif "WebM" in container_choice:
            container_format = "webm"
        elif "MKV" in container_choice:
            container_format = "mkv"
        # "自动" 时 container_format = None
        
        # 确定下载格式
        audio_only = False
        format_spec = "bestvideo+bestaudio/best"
        
        if "仅音频" in format_choice:
            audio_only = True
            format_spec = "bestaudio/best"
        elif format_choice.endswith("p"):
            # 指定分辨率
            res = format_choice[:-1]
            format_spec = f"bestvideo[height<={res}]+bestaudio/best[height<={res}]"
        
        config = {
            "url": url,
            "proxy": proxy if proxy else None,
            "playlist": playlist,
            "audio_only": audio_only,
            "subtitle": subtitle,
            "format": format_spec,
            "container": container_format
        }
        
        # 创建任务
        desc = f"下载: {self.video_info.get('title', url[:30])}..." if self.video_info else f"下载: {url[:30]}..."
        
        self.app.create_task_item(
            file_path=url,
            operation="视频下载",
            config=config,
            description=desc
        )
        
        self.app.log(f"✅ 已添加视频下载任务")
        self.window.destroy()
