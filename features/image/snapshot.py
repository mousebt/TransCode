"""
视频截图功能模块
"""
import customtkinter as ctk
from tkinter import filedialog
from CTkMessagebox import CTkMessagebox
import os
import asyncio
import threading
import subprocess
from PIL import Image, ImageTk
import io

class VideoSnapshotFeature:
    """视频截图功能类"""
    
    def __init__(self, app):
        self.app = app
        self.selected_file = None
        self.video_info = None
        self.duration = 0
        self.preview_image = None
    
    def show_config_dialog(self):
        """显示配置对话框"""
        self.window = ctk.CTkToplevel(self.app)
        self.window.title("配置视频截图任务")
        self.window.geometry("900x600")
        
        # 居中显示
        self.window.update_idletasks()
        x = self.app.winfo_x() + (self.app.winfo_width() - 900) // 2
        y = self.app.winfo_y() + (self.app.winfo_height() - 600) // 2
        self.window.geometry(f"900x600+{x}+{y}")
        self.window.transient(self.app)
        self.window.grab_set()
        
        # 主布局
        main_container = ctk.CTkFrame(self.window, fg_color="transparent")
        main_container.pack(fill="both", expand=True, padx=10, pady=10)
        
        left_panel = ctk.CTkFrame(main_container, fg_color="transparent")
        left_panel.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        right_panel = ctk.CTkFrame(main_container, fg_color="#F8F9FA", width=320)
        right_panel.pack(side="right", fill="y")
        right_panel.pack_propagate(False)
        
        # --- 左侧内容 ---
        
        # 1. 文件选择
        self.create_file_section(left_panel)
        
        # 2. 截图设置
        self.create_settings_section(left_panel)
        
        # --- 右侧内容 ---
        
        # 预览区域
        ctk.CTkLabel(right_panel, text="视频预览", font=ctk.CTkFont(size=14, weight="bold")).pack(pady=10)
        
        self.preview_label = ctk.CTkLabel(right_panel, text="请先选择文件", width=300, height=169, fg_color="#E8E8E8", text_color="#666666")
        self.preview_label.pack(padx=10, pady=10)
        
        self.preview_time_label = ctk.CTkLabel(right_panel, text="00:00:00", font=ctk.CTkFont(size=12))
        self.preview_time_label.pack(pady=5)
        
        # 预览滑块
        self.preview_slider = ctk.CTkSlider(right_panel, from_=0, to=100, command=self.on_slider_change)
        self.preview_slider.set(0)
        self.preview_slider.pack(fill="x", padx=20, pady=10)
        self.preview_slider.configure(state="disabled")
        
        # 底部按钮
        btn_frame = ctk.CTkFrame(self.window, fg_color="transparent")
        btn_frame.pack(side="bottom", fill="x", pady=20, padx=20)
        
        ctk.CTkButton(btn_frame, text="确定添加", width=120, height=40, fg_color="#28a745", hover_color="#218838", command=self.confirm).pack(side="right", padx=10)
        ctk.CTkButton(btn_frame, text="取消", width=100, height=40, fg_color="#6c757d", hover_color="#5a6268", command=self.window.destroy).pack(side="right", padx=10)

    def create_file_section(self, parent):
        frame = ctk.CTkFrame(parent, fg_color="#FFFFFF", corner_radius=10)
        frame.pack(fill="x", pady=(0, 10))
        
        header = ctk.CTkFrame(frame, fg_color="transparent")
        header.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(header, text="1. 选择视频文件", font=ctk.CTkFont(size=14, weight="bold")).pack(side="left")
        ctk.CTkButton(header, text="浏览...", width=80, command=self.select_file).pack(side="right")
        
        self.file_info_label = ctk.CTkLabel(frame, text="未选择文件", text_color="gray")
        self.file_info_label.pack(pady=(0, 10))

    def create_settings_section(self, parent):
        frame = ctk.CTkFrame(parent, fg_color="#FFFFFF", corner_radius=10)
        frame.pack(fill="x", pady=10)
        
        ctk.CTkLabel(frame, text="2. 截图设置", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=10, pady=10)
        
        grid_frame = ctk.CTkFrame(frame, fg_color="transparent")
        grid_frame.pack(fill="x", padx=20, pady=10)
        
        # 开始时间
        ctk.CTkLabel(grid_frame, text="开始时间 (秒):").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.start_entry = ctk.CTkEntry(grid_frame, width=100)
        self.start_entry.insert(0, "0")
        self.start_entry.grid(row=0, column=1, padx=5, pady=5, sticky="w")
        
        ctk.CTkButton(grid_frame, text="设为当前", width=60, height=24, font=ctk.CTkFont(size=11), 
                     command=lambda: self.set_time_from_preview(self.start_entry)).grid(row=0, column=2, padx=5)
        
        # 结束时间
        ctk.CTkLabel(grid_frame, text="结束时间 (秒):").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        self.end_entry = ctk.CTkEntry(grid_frame, width=100)
        self.end_entry.insert(0, "0")
        self.end_entry.grid(row=1, column=1, padx=5, pady=5, sticky="w")
        
        ctk.CTkButton(grid_frame, text="设为当前", width=60, height=24, font=ctk.CTkFont(size=11),
                     command=lambda: self.set_time_from_preview(self.end_entry)).grid(row=1, column=2, padx=5)
        
        # 间隔设置
        ctk.CTkLabel(grid_frame, text="间隔:").grid(row=2, column=0, padx=5, pady=5, sticky="e")
        
        interval_frame = ctk.CTkFrame(grid_frame, fg_color="transparent")
        interval_frame.grid(row=2, column=1, padx=5, pady=5, sticky="w")
        
        self.interval_entry = ctk.CTkEntry(interval_frame, width=60)
        self.interval_entry.insert(0, "1")
        self.interval_entry.pack(side="left", padx=(0, 5))
        
        self.unit_var = ctk.StringVar(value="秒")
        ctk.CTkOptionMenu(interval_frame, variable=self.unit_var, values=["秒", "帧"], width=70).pack(side="left")
        
        ctk.CTkLabel(grid_frame, text="例如: 每隔 5 秒/帧 截图一张").grid(row=2, column=2, padx=5, sticky="w")

    def select_file(self):
        initial_dir = self.app.config.get("default_input_dir", "")
        file = filedialog.askopenfilename(
            parent=self.window,
            initialdir=initial_dir,
            title="选择视频文件",
            filetypes=[("Video files", "*.mp4 *.mkv *.avi *.mov *.flv *.wmv"), ("All files", "*.*")]
        )
        if file:
            self.selected_file = file
            self.file_info_label.configure(text="读取中...")
            threading.Thread(target=self.fetch_video_info, daemon=True).start()

    def fetch_video_info(self):
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        info = loop.run_until_complete(self.app.transcoder.get_video_info(self.selected_file))
        loop.close()
        
        if info:
            self.video_info = info
            self.duration = info['duration']
            
            basename = os.path.basename(self.selected_file)
            if len(basename) > 40:
                basename = basename[:37] + "..."
                
            info_text = f"{basename} | {info['width']}x{info['height']} | {self.format_time(self.duration)}"
            self.file_info_label.configure(text=info_text)
            
            # 更新结束时间为视频时长
            self.end_entry.delete(0, "end")
            self.end_entry.insert(0, str(int(self.duration)))
            
            # 启用滑块
            self.preview_slider.configure(state="normal", to=self.duration)
            self.update_preview(0)

    def format_time(self, seconds):
        h = int(seconds // 3600)
        m = int((seconds % 3600) // 60)
        s = int(seconds % 60)
        return f"{h:02d}:{m:02d}:{s:02d}"

    def on_slider_change(self, value):
        self.update_preview(value)

    def update_preview(self, time_pos):
        if not self.selected_file: return
        self.preview_time_label.configure(text=self.format_time(time_pos))
        threading.Thread(target=self._generate_preview, args=(time_pos,), daemon=True).start()

    def _generate_preview(self, time_pos):
        try:
            cmd = [
                'ffmpeg', '-y', '-ss', str(time_pos), '-i', self.selected_file,
                '-vframes', '1', '-vf', 'scale=300:-1', '-f', 'image2', '-'
            ]
            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, startupinfo=startupinfo)
            stdout, _ = process.communicate()
            
            if process.returncode == 0 and stdout:
                image_data = io.BytesIO(stdout)
                pil_image = Image.open(image_data)
                ctk_image = ctk.CTkImage(light_image=pil_image, dark_image=pil_image, size=pil_image.size)
                
                def update_ui():
                    if self.preview_label.winfo_exists():
                        self.preview_label.configure(image=ctk_image, text="")
                        self.preview_image = ctk_image
                self.preview_label.after(0, update_ui)
        except: pass

    def set_time_from_preview(self, entry):
        """将当前预览时间填入输入框"""
        current_time = self.preview_slider.get()
        entry.delete(0, "end")
        entry.insert(0, f"{current_time:.2f}")

    def confirm(self):
        if not self.selected_file:
            CTkMessagebox(master=self.window, title="提示", message="请先选择文件！", icon="warning")
            return
            
        try:
            start_time = float(self.start_entry.get())
            end_time = float(self.end_entry.get())
            interval = float(self.interval_entry.get())
            unit = self.unit_var.get()
            
            if start_time < 0 or end_time > self.duration or start_time >= end_time:
                CTkMessagebox(master=self.window, title="错误", message="时间范围无效", icon="warning")
                return
                
            if interval <= 0:
                CTkMessagebox(master=self.window, title="错误", message="间隔必须大于0", icon="warning")
                return
            
            self.app.create_task_item(
                file_path=self.selected_file,
                operation="视频截图",
                config={
                    "start_time": start_time,
                    "end_time": end_time,
                    "interval": interval,
                    "unit": unit
                },
                description=f"截图 {start_time:.1f}s-{end_time:.1f}s (间隔{interval}{unit})"
            )
            
            self.app.log(f"✅ 已添加视频截图任务")
            self.window.destroy()
        except ValueError:
            CTkMessagebox(master=self.window, title="错误", message="请输入有效的数字", icon="cancel")
