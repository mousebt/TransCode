"""
视频分割功能模块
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

class SplitFeature:
    """视频分割功能类"""
    
    def __init__(self, app):
        self.app = app
        self.selected_file = None
        self.video_info = None
        self.split_points = [] # 存储 [start, end, start, end...]
        self.preview_image = None
        
        # 从全局配置读取最大分割数
        self.max_segments = self.app.config.get("max_split_segments", 10)
        
        self.colors = ["#0066CC", "#009933", "#CC9900", "#CC3300", "#6600CC", "#009999"]
        
        # 状态
        self.waiting_for_end = False
        self.current_start = None
    
    def show_config_dialog(self):
        """显示配置对话框"""
        self.window = ctk.CTkToplevel(self.app)
        self.window.title("配置视频分割任务")
        self.window.geometry("900x700")
        
        # 居中显示
        self.window.update_idletasks()
        x = self.app.winfo_x() + (self.app.winfo_width() - 900) // 2
        y = self.app.winfo_y() + (self.app.winfo_height() - 700) // 2
        self.window.geometry(f"900x700+{x}+{y}")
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
        
        # 2. 时间轴
        self.create_timeline_section(left_panel)
        
        # 3. 列表
        self.create_points_section(left_panel)
        
        # --- 右侧内容 ---
        
        # 预览区域
        ctk.CTkLabel(right_panel, text="视频预览", font=ctk.CTkFont(size=14, weight="bold")).pack(pady=10)
        
        self.preview_label = ctk.CTkLabel(right_panel, text="点击时间轴预览", width=300, height=169, fg_color="#E8E8E8", text_color="#666666")
        self.preview_label.pack(padx=10, pady=10)
        
        self.preview_time_label = ctk.CTkLabel(right_panel, text="00:00:00", font=ctk.CTkFont(size=12))
        self.preview_time_label.pack(pady=5)
        
        # 操作说明
        self.instr_label = ctk.CTkLabel(
            right_panel, 
            text=f"操作说明:\n1. 点击时间轴设置起点\n2. 再次点击设置终点\n3. 重复以添加更多片段\n\n当前最大分割数: {self.max_segments}",
            font=ctk.CTkFont(size=12),
            justify="left",
            text_color="gray"
        )
        self.instr_label.pack(pady=20, padx=10, anchor="w")
        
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
        
        # 工具按钮组
        tools_frame = ctk.CTkFrame(header, fg_color="transparent")
        tools_frame.pack(side="right")
        
        ctk.CTkButton(tools_frame, text="浏览...", width=80, command=self.select_file).pack(side="left", padx=5)
        
        self.file_info_label = ctk.CTkLabel(frame, text="未选择文件", text_color="gray")
        self.file_info_label.pack(pady=(0, 10))

    def create_timeline_section(self, parent):
        frame = ctk.CTkFrame(parent, fg_color="#FFFFFF", corner_radius=10)
        frame.pack(fill="x", pady=5)
        
        header = ctk.CTkFrame(frame, fg_color="transparent")
        header.pack(fill="x", padx=10, pady=5)
        ctk.CTkLabel(header, text="2. 选择分割区域", font=ctk.CTkFont(size=14, weight="bold")).pack(side="left")
        
        # 状态提示
        self.status_label = ctk.CTkLabel(header, text="请设置片段 1 起点", text_color="#0066CC")
        self.status_label.pack(side="right")
        
        self.canvas_height = 80
        self.timeline_canvas = ctk.CTkCanvas(
            frame, 
            height=self.canvas_height, 
            bg="#F8F9FA", 
            highlightthickness=0
        )
        self.timeline_canvas.pack(fill="x", padx=20, pady=10)
        self.timeline_canvas.bind("<Button-1>", self.on_timeline_click)
        self.timeline_canvas.bind("<Motion>", self.on_timeline_hover)
        
        time_frame = ctk.CTkFrame(frame, fg_color="transparent")
        time_frame.pack(fill="x", padx=20, pady=(0, 10))
        self.start_time_label = ctk.CTkLabel(time_frame, text="00:00:00", font=ctk.CTkFont(size=10))
        self.start_time_label.pack(side="left")
        self.end_time_label = ctk.CTkLabel(time_frame, text="00:00:00", font=ctk.CTkFont(size=10))
        self.end_time_label.pack(side="right")

    def create_points_section(self, parent):
        frame = ctk.CTkFrame(parent, fg_color="#FFFFFF", corner_radius=10)
        frame.pack(fill="both", expand=True, pady=10)
        
        header = ctk.CTkFrame(frame, fg_color="transparent")
        header.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(header, text="3. 已选片段", font=ctk.CTkFont(size=14, weight="bold")).pack(side="left")
        ctk.CTkButton(header, text="重置", width=60, fg_color="#dc3545", hover_color="#c82333", command=self.reset_points).pack(side="right")
        
        self.points_list_frame = ctk.CTkScrollableFrame(frame, fg_color="#F8F9FA")
        self.points_list_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        self.update_points_list()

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
            self.reset_points()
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
            self.end_time_label.configure(text=self.format_time(self.duration))
            
            self.draw_timeline()
            self.update_preview(0)

    def format_time(self, seconds):
        h = int(seconds // 3600)
        m = int((seconds % 3600) // 60)
        s = int(seconds % 60)
        return f"{h:02d}:{m:02d}:{s:02d}"

    def draw_timeline(self):
        self.timeline_canvas.delete("all")
        width = self.timeline_canvas.winfo_width()
        
        # 背景
        self.timeline_canvas.create_rectangle(0, 0, width, self.canvas_height, fill="#F8F9FA", outline="")
        
        # 绘制已完成的片段 (成对的 start-end)
        for i in range(0, len(self.split_points), 2):
            if i + 1 < len(self.split_points):
                start = self.split_points[i]
                end = self.split_points[i+1]
                
                x1 = (start / self.duration) * width
                x2 = (end / self.duration) * width
                
                color = self.colors[(i//2) % len(self.colors)]
                self.timeline_canvas.create_rectangle(x1, 10, x2, self.canvas_height-10, fill=color, outline="")
                
                # 标签
                if x2 - x1 > 30:
                    self.timeline_canvas.create_text((x1+x2)/2, self.canvas_height/2, text=f"P{i//2+1}", fill="white", font=("Arial", 10, "bold"))
        
        # 绘制正在选择的起点
        if self.waiting_for_end and self.current_start is not None:
            x = (self.current_start / self.duration) * width
            self.timeline_canvas.create_line(x, 0, x, self.canvas_height, fill="yellow", width=2, dash=(4, 2))
            self.timeline_canvas.create_text(x, 5, text="S", fill="yellow", anchor="s")

    def on_timeline_click(self, event):
        if not self.video_info: return
            
        width = self.timeline_canvas.winfo_width()
        click_time = (event.x / width) * self.duration
        
        # 检查最大数量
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
        self.update_preview(click_time)

    def on_timeline_hover(self, event):
        if not self.video_info: return
        # 可以在这里绘制鼠标跟随线
        pass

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

    def reset_points(self):
        self.split_points = []
        self.waiting_for_end = False
        self.current_start = None
        self.status_label.configure(text="请设置片段 1 起点", text_color="#0066CC")
        if self.video_info:
            self.draw_timeline()
        self.update_points_list()

    def update_points_list(self):
        for widget in self.points_list_frame.winfo_children():
            widget.destroy()
            
        if not self.video_info:
            ctk.CTkLabel(self.points_list_frame, text="请先选择视频文件", text_color="gray").pack(pady=20)
            return
            
        for i in range(0, len(self.split_points), 2):
            if i + 1 < len(self.split_points):
                start = self.split_points[i]
                end = self.split_points[i+1]
                duration = end - start
                
                row = ctk.CTkFrame(self.points_list_frame, fg_color="transparent")
                row.pack(fill="x", padx=5, pady=2)
                
                color = self.colors[(i//2) % len(self.colors)]
                ctk.CTkLabel(row, text="  ", fg_color=color, width=10, height=10).pack(side="left", padx=(5, 10))
                ctk.CTkLabel(row, text=f"片段 {i//2+1}: {self.format_time(start)} - {self.format_time(end)} ({duration:.1f}s)").pack(side="left")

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
            operation="视频分割",
            config={"segments": segments, "mode": "custom"},
            description=f"分割为 {len(segments)} 个片段"
        )
        
        self.app.log(f"✅ 已添加视频分割任务")
        self.window.destroy()
