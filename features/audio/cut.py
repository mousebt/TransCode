"""
音频分割功能模块
"""
import customtkinter as ctk
from tkinter import filedialog
from CTkMessagebox import CTkMessagebox
import os
import subprocess
import threading
from PIL import Image, ImageTk
import io
import time

class AudioCutFeature:
    """音频分割功能类"""
    
    def __init__(self, app):
        self.app = app
        self.selected_file = None
        self.play_process = None
        self.duration = 0
        self.split_points = [] # [start, end, start, end...]
        self.colors = ["#0066CC", "#009933", "#CC9900", "#CC3300", "#6600CC", "#009999"]
        
        # 状态
        self.waiting_for_end = False
        self.current_start = None
        self.max_segments = self.app.config.get("max_split_segments", 10)
        
        # 播放状态管理
        self.playing_index = None
        self.segment_buttons = {}
        self.is_playing = False
        self.play_start_sys_time = 0
        self.play_start_audio_time = 0
        self.play_end_audio_time = 0
    
    def show_config_dialog(self):
        """显示配置对话框"""
        self.window = ctk.CTkToplevel(self.app)
        self.window.title("配置音频分割任务")
        self.window.geometry("900x800")
        
        # 居中显示
        self.window.update_idletasks()
        x = self.app.winfo_x() + (self.app.winfo_width() - 900) // 2
        y = self.app.winfo_y() + (self.app.winfo_height() - 800) // 2
        self.window.geometry(f"900x800+{x}+{y}")
        self.window.transient(self.app)
        self.window.grab_set()
        self.window.protocol("WM_DELETE_WINDOW", self.on_close)
        
        # 主布局
        main_container = ctk.CTkFrame(self.window, fg_color="transparent")
        main_container.pack(fill="both", expand=True, padx=10, pady=10)
        
        # 顶部：文件选择
        self.create_file_section(main_container)
        
        # 中部：波形时间轴
        self.create_timeline_section(main_container)
        
        # 底部：列表和按钮
        self.create_list_section(main_container)

    def create_file_section(self, parent):
        frame = ctk.CTkFrame(parent, fg_color="#FFFFFF", corner_radius=10)
        frame.pack(fill="x", pady=(0, 10))
        
        header = ctk.CTkFrame(frame, fg_color="transparent")
        header.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(header, text="1. 选择音频文件", font=ctk.CTkFont(size=14, weight="bold")).pack(side="left")
        ctk.CTkButton(header, text="浏览...", width=80, command=self.select_file).pack(side="right")
        
        self.file_label = ctk.CTkLabel(frame, text="未选择文件", text_color="gray", wraplength=600, justify="left")
        self.file_label.pack(pady=(0, 10))

    def create_timeline_section(self, parent):
        frame = ctk.CTkFrame(parent, fg_color="#FFFFFF", corner_radius=10)
        frame.pack(fill="x", pady=(0, 10))
        
        header = ctk.CTkFrame(frame, fg_color="transparent")
        header.pack(fill="x", padx=10, pady=5)
        ctk.CTkLabel(header, text="2. 选择分割区域 (点击波形图)", font=ctk.CTkFont(size=14, weight="bold")).pack(side="left")
        
        self.status_label = ctk.CTkLabel(header, text="等待文件加载...", text_color="gray")
        self.status_label.pack(side="right")
        
        # 波形容器
        self.wave_container = ctk.CTkFrame(frame, fg_color="#F8F9FA", height=150)
        self.wave_container.pack(fill="x", padx=20, pady=10)
        self.wave_container.pack_propagate(False)
        
        # Canvas 用于绘制波形和选区
        self.canvas_height = 150
        self.timeline_canvas = ctk.CTkCanvas(
            self.wave_container, 
            height=self.canvas_height, 
            bg="#F8F9FA", 
            highlightthickness=0
        )
        self.timeline_canvas.pack(fill="both", expand=True)
        self.timeline_canvas.bind("<Button-1>", self.on_timeline_click)
        
        # 时间标签
        time_frame = ctk.CTkFrame(frame, fg_color="transparent")
        time_frame.pack(fill="x", padx=20, pady=(0, 10))
        self.start_time_label = ctk.CTkLabel(time_frame, text="00:00:00", font=ctk.CTkFont(size=10))
        self.start_time_label.pack(side="left")
        self.end_time_label = ctk.CTkLabel(time_frame, text="00:00:00", font=ctk.CTkFont(size=10))
        self.end_time_label.pack(side="right")

    def create_list_section(self, parent):
        frame = ctk.CTkFrame(parent, fg_color="#FFFFFF", corner_radius=10)
        frame.pack(fill="both", expand=True, pady=10)
        
        header = ctk.CTkFrame(frame, fg_color="transparent")
        header.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(header, text="3. 已选片段", font=ctk.CTkFont(size=14, weight="bold")).pack(side="left")
        
        btn_box = ctk.CTkFrame(header, fg_color="transparent")
        btn_box.pack(side="right")
        
        ctk.CTkButton(btn_box, text="重置", width=60, fg_color="#6c757d", command=self.reset_points).pack(side="left", padx=5)
        
        self.points_list_frame = ctk.CTkScrollableFrame(frame, fg_color="#F8F9FA")
        self.points_list_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        # 底部确认按钮
        btn_frame = ctk.CTkFrame(self.window, fg_color="transparent")
        btn_frame.pack(side="bottom", fill="x", pady=10, padx=20)
        
        ctk.CTkButton(btn_frame, text="确定添加", width=120, fg_color="#28a745", hover_color="#218838", command=self.confirm).pack(side="right", padx=10)
        ctk.CTkButton(btn_frame, text="取消", width=100, fg_color="#6c757d", hover_color="#5a6268", command=self.on_close).pack(side="right", padx=10)

    def select_file(self):
        initial_dir = self.app.config.get("default_input_dir", "")
        file = filedialog.askopenfilename(
            parent=self.window,
            initialdir=initial_dir,
            title="选择音频文件",
            filetypes=[("Audio files", "*.mp3 *.wav *.aac *.flac *.m4a"), ("All files", "*.*")]
        )
        if file:
            self.selected_file = file
            self.file_label.configure(text=os.path.basename(file), text_color="#333333")
            self.status_label.configure(text="正在生成波形...", text_color="gray")
            self.reset_points()
            
            threading.Thread(target=self.process_audio_file, daemon=True).start()

    def process_audio_file(self):
        """处理音频：获取时长和波形"""
        try:
            # 1. 获取时长
            cmd_info = [
                'ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'default=noprint_wrappers=1:nokey=1',
                self.selected_file
            ]
            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            
            proc = subprocess.Popen(cmd_info, stdout=subprocess.PIPE, stderr=subprocess.PIPE, startupinfo=startupinfo)
            out, _ = proc.communicate()
            self.duration = float(out.strip())
            
            # 2. 生成波形图
            width = 800 # 估计宽度
            height = 150
            cmd_wave = [
                'ffmpeg', '-y', '-i', self.selected_file,
                '-filter_complex', f'showwavespic=s={width}x{height}:colors=#4a4a4a', # 深灰色波形作为背景
                '-frames:v', '1',
                '-f', 'image2',
                '-'
            ]
            
            proc_wave = subprocess.Popen(cmd_wave, stdout=subprocess.PIPE, stderr=subprocess.PIPE, startupinfo=startupinfo)
            wave_data, _ = proc_wave.communicate()
            
            if wave_data:
                image = Image.open(io.BytesIO(wave_data))
                self.wave_image = ImageTk.PhotoImage(image) # 保存引用
                
                def update_ui():
                    if self.window.winfo_exists():
                        self.end_time_label.configure(text=self.format_time(self.duration))
                        self.status_label.configure(text="请设置片段 1 起点", text_color="#0066CC")
                        self.draw_timeline()
                
                self.window.after(0, update_ui)
                
        except Exception as e:
            print(f"Error: {e}")

    def format_time(self, seconds):
        h = int(seconds // 3600)
        m = int((seconds % 3600) // 60)
        s = int(seconds % 60)
        return f"{h:02d}:{m:02d}:{s:02d}"

    def draw_timeline(self):
        self.timeline_canvas.delete("all")
        width = self.timeline_canvas.winfo_width()
        
        # 1. 绘制波形背景
        if hasattr(self, 'wave_image'):
            self.timeline_canvas.create_image(width/2, self.canvas_height/2, image=self.wave_image)
        
        # 2. 绘制已完成的片段
        for i in range(0, len(self.split_points), 2):
            if i + 1 < len(self.split_points):
                start = self.split_points[i]
                end = self.split_points[i+1]
                
                x1 = (start / self.duration) * width
                x2 = (end / self.duration) * width
                
                color = self.colors[(i//2) % len(self.colors)]
                self.timeline_canvas.create_rectangle(x1, 0, x2, self.canvas_height, fill=color, stipple="gray50", outline="")
                self.timeline_canvas.create_rectangle(x1, 0, x2, self.canvas_height, outline=color, width=2)
                
                if x2 - x1 > 20:
                    self.timeline_canvas.create_text((x1+x2)/2, 10, text=f"P{i//2+1}", fill="white", font=("Arial", 10, "bold"))

        # 3. 绘制正在选择的起点
        if self.waiting_for_end and self.current_start is not None:
            x = (self.current_start / self.duration) * width
            self.timeline_canvas.create_line(x, 0, x, self.canvas_height, fill="yellow", width=2, dash=(4, 2))
            self.timeline_canvas.create_text(x, 20, text="Start", fill="yellow", anchor="s")

    def on_timeline_click(self, event):
        if not hasattr(self, 'duration') or self.duration == 0: return
            
        width = self.timeline_canvas.winfo_width()
        click_time = (event.x / width) * self.duration
        
        current_segments = len(self.split_points) // 2
        if not self.waiting_for_end and current_segments >= self.max_segments:
            CTkMessagebox(master=self.window, title="提示", message=f"已达到最大分割数量 ({self.max_segments})", icon="warning")
            return

        if not self.waiting_for_end:
            # 设置起点
            self.current_start = click_time
            self.waiting_for_end = True
            self.status_label.configure(text=f"请设置片段 {current_segments + 1} 终点", text_color="#CC9900")
        else:
            # 设置终点
            if click_time <= self.current_start:
                self.app.log("❌ 终点必须大于起点")
                return
                
            self.split_points.append(self.current_start)
            self.split_points.append(click_time)
            
            self.waiting_for_end = False
            self.current_start = None
            self.status_label.configure(text=f"请设置片段 {current_segments + 2} 起点", text_color="#0066CC")
            
            self.update_points_list()
        
        self.draw_timeline()

    def update_points_list(self):
        for widget in self.points_list_frame.winfo_children():
            widget.destroy()
        
        self.segment_buttons = {} # 重置按钮映射
            
        for i in range(0, len(self.split_points), 2):
            if i + 1 < len(self.split_points):
                start = self.split_points[i]
                end = self.split_points[i+1]
                duration = end - start
                idx = i // 2
                
                row = ctk.CTkFrame(self.points_list_frame, fg_color="transparent")
                row.pack(fill="x", padx=5, pady=2)
                
                color = self.colors[idx % len(self.colors)]
                ctk.CTkLabel(row, text="  ", fg_color=color, width=10, height=10).pack(side="left", padx=(5, 10))
                
                text = f"片段 {idx+1}: {self.format_time(start)} - {self.format_time(end)} ({duration:.1f}s)"
                ctk.CTkLabel(row, text=text).pack(side="left")
                
                # 播放/停止按钮
                is_playing = (self.playing_index == idx)
                btn_text = "⏹️ 停止" if is_playing else "▶️ 试听"
                btn_color = "#dc3545" if is_playing else "#17a2b8"
                btn_hover = "#c82333" if is_playing else "#138496"
                
                btn = ctk.CTkButton(
                    row, 
                    text=btn_text, 
                    width=60, 
                    height=24,
                    font=ctk.CTkFont(size=11),
                    fg_color=btn_color,
                    hover_color=btn_hover,
                    command=lambda idx=idx, s=start, e=end: self.toggle_play(idx, s, e)
                )
                btn.pack(side="right", padx=10)
                self.segment_buttons[idx] = btn

    def toggle_play(self, index, start, end):
        """切换播放状态"""
        if self.playing_index == index:
            self.stop_preview()
            self.update_btn_state(index, False)
            self.playing_index = None
        else:
            if self.playing_index is not None:
                self.stop_preview()
                self.update_btn_state(self.playing_index, False)
            
            self.play_segment(index, start, end)
            self.update_btn_state(index, True)
            self.playing_index = index

    def update_btn_state(self, index, is_playing):
        """更新按钮外观"""
        if index in self.segment_buttons and self.window.winfo_exists():
            btn = self.segment_buttons[index]
            if is_playing:
                btn.configure(text="⏹️ 停止", fg_color="#dc3545", hover_color="#c82333")
            else:
                btn.configure(text="▶️ 试听", fg_color="#17a2b8", hover_color="#138496")

    def play_segment(self, index, start, end):
        """执行播放"""
        duration = end - start
        cmd = [
            'ffplay', '-nodisp', '-autoexit',
            '-ss', str(start),
            '-t', str(duration),
            self.selected_file
        ]
        
        startupinfo = subprocess.STARTUPINFO()
        startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        
        self.play_process = subprocess.Popen(cmd, startupinfo=startupinfo)
        
        # 记录播放时间信息
        self.is_playing = True
        self.play_start_sys_time = time.time()
        self.play_start_audio_time = start
        self.play_end_audio_time = end
        
        # 启动进度条更新
        self.update_progress_bar()
        
        # 监控播放结束
        threading.Thread(target=self.monitor_playback, args=(self.play_process, index), daemon=True).start()

    def update_progress_bar(self):
        """更新播放进度条"""
        if not self.is_playing or not self.window.winfo_exists():
            return
            
        # 计算当前播放位置
        elapsed = time.time() - self.play_start_sys_time
        current_audio_time = self.play_start_audio_time + elapsed
        
        if current_audio_time >= self.play_end_audio_time:
            self.is_playing = False
            self.timeline_canvas.delete("playback_line")
            return
            
        # 绘制进度条
        width = self.timeline_canvas.winfo_width()
        x = (current_audio_time / self.duration) * width
        
        self.timeline_canvas.delete("playback_line")
        self.timeline_canvas.create_line(x, 0, x, self.canvas_height, fill="red", width=2, tags="playback_line")
        
        # 继续更新 (约30fps)
        self.window.after(33, self.update_progress_bar)

    def monitor_playback(self, process, index):
        """监控播放进程结束"""
        process.wait()
        
        self.is_playing = False
        
        if self.playing_index == index:
            def reset():
                if self.window.winfo_exists():
                    self.update_btn_state(index, False)
                    self.playing_index = None
                    self.timeline_canvas.delete("playback_line")
            self.window.after(0, reset)

    def stop_preview(self):
        """强制停止播放"""
        self.is_playing = False
        if self.play_process:
            self.play_process.terminate()
            self.play_process = None
        
        if self.window.winfo_exists():
            self.timeline_canvas.delete("playback_line")

    def reset_points(self):
        self.stop_preview()
        self.playing_index = None
        self.split_points = []
        self.waiting_for_end = False
        self.current_start = None
        self.status_label.configure(text="请设置片段 1 起点", text_color="#0066CC")
        self.draw_timeline()
        self.update_points_list()

    def on_close(self):
        self.stop_preview()
        self.window.destroy()

    def confirm(self):
        if not self.selected_file:
            CTkMessagebox(master=self.window, title="提示", message="请先选择文件！", icon="warning")
            return
            
        segments = []
        for i in range(0, len(self.split_points), 2):
            if i + 1 < len(self.split_points):
                segments.append({
                    "start": self.split_points[i],
                    "end": self.split_points[i+1]
                })
        
        if not segments:
            CTkMessagebox(master=self.window, title="提示", message="请至少设置一个分割片段！", icon="warning")
            return

        self.app.create_task_item(
            file_path=self.selected_file,
            operation="音频分割",
            config={"segments": segments},
            description=f"分割为 {len(segments)} 个音频片段"
        )
        
        self.app.log(f"✅ 已添加音频分割任务")
        self.on_close()
