"""
视频转码功能模块
"""
import customtkinter as ctk
from tkinter import filedialog
from CTkMessagebox import CTkMessagebox
import os
import asyncio
import threading

class TranscodeFeature:
    """视频转码功能类"""
    
    def __init__(self, app):
        self.app = app
        self.preset_manager = app.preset_manager
        self.selected_files = []
        self.file_info_cache = {}
        
        # 从全局配置获取列表
        self.resolutions = self.app.config.get("default_resolutions", ["original", "1920x1080", "1280x720"])
        self.codecs = self.app.config.get("default_codecs", ["h264_nvenc", "hevc_nvenc"])
    
    def show_config_dialog(self):
        """显示配置对话框"""
        self.window = ctk.CTkToplevel(self.app)
        self.window.title("配置转码任务")
        self.window.geometry("700x700")
        
        # 居中显示
        self.window.update_idletasks()
        x = self.app.winfo_x() + (self.app.winfo_width() - 700) // 2
        y = self.app.winfo_y() + (self.app.winfo_height() - 700) // 2
        self.window.geometry(f"700x700+{x}+{y}")
        self.window.transient(self.app)
        self.window.grab_set()
        
        # 创建滚动区域
        scroll_frame = ctk.CTkScrollableFrame(self.window, fg_color="transparent")
        scroll_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # 1. 文件选择区域
        self.create_file_section(scroll_frame)
        
        # 2. 预设选择区域
        self.create_preset_section(scroll_frame)
        
        # 3. 自定义参数区域
        self.create_custom_settings_section(scroll_frame)
        
        # 底部按钮
        btn_frame = ctk.CTkFrame(self.window, fg_color="transparent")
        btn_frame.pack(side="bottom", fill="x", pady=20, padx=20)
        
        ctk.CTkButton(btn_frame, text="确定添加", width=120, height=40, fg_color="#28a745", hover_color="#218838", command=self.confirm).pack(side="right", padx=10)
        ctk.CTkButton(btn_frame, text="取消", width=100, height=40, fg_color="#6c757d", hover_color="#5a6268", command=self.window.destroy).pack(side="right", padx=10)
        
        # 初始化默认预设
        self.on_preset_change("快速转码 (H.264)")

    def create_file_section(self, parent):
        """创建文件选择区域"""
        frame = ctk.CTkFrame(parent, fg_color="#FFFFFF", corner_radius=10)
        frame.pack(fill="x", pady=(0, 10))
        
        header = ctk.CTkFrame(frame, fg_color="transparent")
        header.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(header, text="1. 选择视频文件", font=ctk.CTkFont(size=14, weight="bold")).pack(side="left")
        ctk.CTkButton(header, text="浏览文件...", width=100, command=self.select_files).pack(side="right")
        
        # 文件列表显示
        self.file_list_frame = ctk.CTkFrame(frame, fg_color="#F8F9FA")
        self.file_list_frame.pack(fill="x", padx=10, pady=(0, 10))
        
        self.file_info_label = ctk.CTkLabel(self.file_list_frame, text="未选择文件", text_color="gray")
        self.file_info_label.pack(pady=20)

    def create_preset_section(self, parent):
        """创建预设选择区域"""
        frame = ctk.CTkFrame(parent, fg_color="#FFFFFF", corner_radius=10)
        frame.pack(fill="x", pady=(0, 10))
        
        ctk.CTkLabel(frame, text="2. 选择预设方案", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=10, pady=10)
        
        self.preset_var = ctk.StringVar(value="快速转码 (H.264)")
        preset_menu = ctk.CTkOptionMenu(
            frame,
            variable=self.preset_var,
            values=self.preset_manager.get_preset_names(),
            width=400,
            command=self.on_preset_change
        )
        preset_menu.pack(padx=10, pady=(0, 5))
        
        # 预设详情显示
        self.preset_detail_label = ctk.CTkLabel(
            frame, 
            text="", 
            text_color="gray", 
            font=ctk.CTkFont(size=11),
            justify="left"
        )
        self.preset_detail_label.pack(padx=10, pady=(0, 10))

    def create_custom_settings_section(self, parent):
        """创建自定义设置区域"""
        self.custom_frame = ctk.CTkFrame(parent, fg_color="#FFFFFF", corner_radius=10)
        self.custom_frame.pack(fill="x", pady=(0, 10))
        
        # 标题栏
        title_frame = ctk.CTkFrame(self.custom_frame, fg_color="transparent")
        title_frame.pack(fill="x", padx=10, pady=5)
        
        ctk.CTkLabel(title_frame, text="3. 自定义参数 (可选)", font=ctk.CTkFont(size=14, weight="bold")).pack(side="left")
        
        # 参数容器
        self.params_container = ctk.CTkFrame(self.custom_frame, fg_color="transparent")
        self.params_container.pack(fill="x", padx=10, pady=10)
        
        # 视频编码
        row1 = ctk.CTkFrame(self.params_container, fg_color="transparent")
        row1.pack(fill="x", pady=5)
        ctk.CTkLabel(row1, text="视频编码:", width=80, anchor="w").pack(side="left")
        
        default_codec = self.codecs[0] if self.codecs else "h264_nvenc"
        self.codec_var = ctk.StringVar(value=default_codec)
        ctk.CTkOptionMenu(row1, variable=self.codec_var, values=self.codecs, width=200).pack(side="left", padx=10)
        
        # 分辨率
        row2 = ctk.CTkFrame(self.params_container, fg_color="transparent")
        row2.pack(fill="x", pady=5)
        ctk.CTkLabel(row2, text="分辨率:", width=80, anchor="w").pack(side="left")
        
        default_res = self.resolutions[0] if self.resolutions else "original"
        self.res_var = ctk.StringVar(value=default_res)
        ctk.CTkOptionMenu(row2, variable=self.res_var, values=self.resolutions, width=200).pack(side="left", padx=10)
        
        # 质量控制
        row3 = ctk.CTkFrame(self.params_container, fg_color="transparent")
        row3.pack(fill="x", pady=5)
        ctk.CTkLabel(row3, text="质量(CQ):", width=80, anchor="w").pack(side="left")
        self.quality_var = ctk.StringVar(value="23")
        self.quality_slider = ctk.CTkSlider(row3, from_=0, to=51, number_of_steps=51, variable=ctk.IntVar(value=23), command=lambda v: self.quality_var.set(str(int(v))))
        self.quality_slider.pack(side="left", padx=10, fill="x", expand=True)
        self.quality_label = ctk.CTkLabel(row3, textvariable=self.quality_var, width=30)
        self.quality_label.pack(side="left")
        
        # 硬件加速
        row4 = ctk.CTkFrame(self.params_container, fg_color="transparent")
        row4.pack(fill="x", pady=5)
        self.hw_decode_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(row4, text="使用硬件解码 (CUDA)", variable=self.hw_decode_var).pack(side="left", padx=90)

    def select_files(self):
        """选择文件"""
        initial_dir = self.app.config.get("default_input_dir", "")
        files = filedialog.askopenfilenames(
            parent=self.window,
            initialdir=initial_dir,
            title="选择视频文件",
            filetypes=[("Video files", "*.mp4 *.mkv *.avi *.mov *.flv *.wmv"), ("All files", "*.*")]
        )
        if files:
            self.selected_files = list(files)
            self.update_file_list()
            # 异步获取文件信息
            threading.Thread(target=self.fetch_file_info, daemon=True).start()

    def update_file_list(self):
        """更新文件列表显示"""
        # 清空现有显示
        for widget in self.file_list_frame.winfo_children():
            widget.destroy()
            
        if not self.selected_files:
            self.file_info_label = ctk.CTkLabel(self.file_list_frame, text="未选择文件", text_color="gray")
            self.file_info_label.pack(pady=20)
            return

        # 显示前5个文件
        for i, file_path in enumerate(self.selected_files[:5]):
            row = ctk.CTkFrame(self.file_list_frame, fg_color="transparent")
            row.pack(fill="x", padx=5, pady=2)
            
            name = os.path.basename(file_path)
            ctk.CTkLabel(row, text=f"{i+1}. {name}", anchor="w").pack(side="left", fill="x", expand=True)
            
            # 信息标签
            info_label = ctk.CTkLabel(row, text="读取中...", text_color="gray", font=ctk.CTkFont(size=11))
            info_label.pack(side="right", padx=10)
            
            self.file_info_cache[file_path] = info_label
            
        if len(self.selected_files) > 5:
            ctk.CTkLabel(self.file_list_frame, text=f"... 等共 {len(self.selected_files)} 个文件", text_color="gray").pack(pady=5)

    def fetch_file_info(self):
        """后台获取文件信息"""
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        for file_path in self.selected_files[:5]:
            info = loop.run_until_complete(self.app.transcoder.get_video_info(file_path))
            if info and file_path in self.file_info_cache:
                # 存储完整信息（包括码率）
                self.file_info_cache[f"{file_path}_full"] = info
                
                # 显示信息（添加码率）
                bitrate_kbps = info.get('bitrate_kbps', 0)
                if not bitrate_kbps and 'format' in info and 'bit_rate' in info['format']:
                     try:
                        bitrate_kbps = int(info['format']['bit_rate']) / 1000
                     except:
                        bitrate_kbps = 0
                        
                bitrate_mbps = bitrate_kbps / 1000
                info_text = f"{info.get('width', 'N/A')}x{info.get('height', 'N/A')} | {info.get('codec', 'N/A')} | {bitrate_mbps:.1f}Mbps | {info.get('duration', 0):.1f}s"
                self.file_info_cache[file_path].configure(text=info_text)
        
        loop.close()

    def on_preset_change(self, choice):
        """预设改变时更新参数"""
        preset = self.preset_manager.get_preset(choice)
        if preset:
            # 更新详情文本
            details = [
                f"编码器: {preset.get('codec', 'h264_nvenc')}",
                f"预设档: {preset.get('preset', 'p4')}",
                f"质量: {preset.get('quality', 23)}",
                f"分辨率: {preset.get('resolution', 'original')}"
            ]
            self.preset_detail_label.configure(text=" | ".join(details))
            
            # 尝试匹配预设值到下拉菜单
            # 编码器匹配
            p_codec = preset.get('codec', 'h264_nvenc')
            for c in self.codecs:
                if c.startswith(p_codec):
                    self.codec_var.set(c)
                    break
            
            # 分辨率匹配
            p_res = preset.get('resolution', 'original')
            for r in self.resolutions:
                if r.startswith(p_res):
                    self.res_var.set(r)
                    break
            
            self.quality_var.set(str(preset.get('quality', 23)))
            self.quality_slider.set(int(preset.get('quality', 23)))
            self.hw_decode_var.set(preset.get('hw_decode', True))

    def confirm(self):
        """确认添加任务"""
        if not self.selected_files:
            CTkMessagebox(master=self.window, title="提示", message="请先选择文件！", icon="warning")
            return
        
        # 处理参数：提取空格前的值
        raw_codec = self.codec_var.get()
        codec = raw_codec.split(' ')[0] if ' ' in raw_codec else raw_codec
        
        raw_res = self.res_var.get()
        resolution = raw_res.split(' ')[0] if ' ' in raw_res else raw_res
        
        config = {
            "codec": codec,
            "resolution": resolution,
            "quality": int(self.quality_var.get()),
            "hw_decode": self.hw_decode_var.get(),
            "preset": "p4"
        }
        
        description = f"{codec} {resolution} CQ:{config['quality']}"
        
        for file_path in self.selected_files:
            self.app.create_task_item(
                file_path=file_path,
                operation="视频转码",
                config=config,
                description=description
            )
        
        self.app.log(f"✅ 已添加 {len(self.selected_files)} 个转码任务")
        self.window.destroy()
