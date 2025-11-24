"""
右侧任务面板模块
"""
import customtkinter as ctk
import os
from ui.components.task_item import TaskItem


class TaskPanel(ctk.CTkFrame):
    """任务面板类"""
    
    def __init__(self, parent, main_window):
        super().__init__(parent, fg_color="transparent")
        self.main_window = main_window
        
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        self.create_widgets()
    
    def create_widgets(self):
        """创建控件"""
        # 任务队列区域
        self.create_task_queue_section()
        
        # 任务详情区域
        self.create_task_detail_section()
        
        # 日志输出区域
        self.create_log_section()
    
    def create_task_queue_section(self):
        """创建任务队列区域"""
        section = ctk.CTkFrame(self, fg_color="#2b2b2b")
        section.grid(row=0, column=0, sticky="nsew", pady=(0, 10))
        section.grid_columnconfigure(0, weight=1)
        
        # 标题栏
        header = ctk.CTkFrame(section, fg_color="#1e1e1e", height=40)
        header.grid(row=0, column=0, sticky="ew")
        header.grid_propagate(False)
        header.grid_columnconfigure(0, weight=1)
        
        title = ctk.CTkLabel(
            header,
            text="📝 任务队列",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        title.grid(row=0, column=0, sticky="w", padx=15)
        
        # 任务列表（可滚动）
        self.task_list_frame = ctk.CTkScrollableFrame(
            section,
            fg_color="#2b2b2b",
            height=200
        )
        self.task_list_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
        self.task_list_frame.grid_columnconfigure(0, weight=1)
        
        # 初始提示
        self.empty_label = ctk.CTkLabel(
            self.task_list_frame,
            text="暂无任务，选择左侧功能开始添加任务",
            text_color="gray"
        )
        self.empty_label.grid(row=0, column=0, pady=50)
        
        # 任务列表
        self.task_items = []
    
    def create_task_detail_section(self):
        """创建任务详情区域"""
        section = ctk.CTkFrame(self, fg_color="#2b2b2b", height=150)
        section.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        section.grid_propagate(False)
        section.grid_columnconfigure(0, weight=1)
        
        # 标题
        title = ctk.CTkLabel(
            section,
            text="📊 当前任务详情",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        title.grid(row=0, column=0, sticky="w", padx=15, pady=(10, 5))
        
        # 详情内容
        detail_frame = ctk.CTkFrame(section, fg_color="#1e1e1e")
        detail_frame.grid(row=1, column=0, sticky="ew", padx=15, pady=(0, 10))
        detail_frame.grid_columnconfigure(0, weight=1)
        
        self.current_task_label = ctk.CTkLabel(
            detail_frame,
            text="当前任务: 无",
            font=ctk.CTkFont(size=12),
            anchor="w"
        )
        self.current_task_label.grid(row=0, column=0, sticky="w", padx=10, pady=5)
        
        # 进度条
        self.progress_bar = ctk.CTkProgressBar(detail_frame)
        self.progress_bar.grid(row=1, column=0, sticky="ew", padx=10, pady=5)
        self.progress_bar.set(0)
        
        # 统计信息
        stats_frame = ctk.CTkFrame(detail_frame, fg_color="transparent")
        stats_frame.grid(row=2, column=0, sticky="ew", padx=10, pady=5)
        
        self.speed_label = ctk.CTkLabel(stats_frame, text="速度: -", font=ctk.CTkFont(size=11))
        self.speed_label.pack(side="left", padx=10)
        
        self.fps_label = ctk.CTkLabel(stats_frame, text="FPS: -", font=ctk.CTkFont(size=11))
        self.fps_label.pack(side="left", padx=10)
        
        self.time_label = ctk.CTkLabel(stats_frame, text="时间: -", font=ctk.CTkFont(size=11))
        self.time_label.pack(side="left", padx=10)
    
    def create_log_section(self):
        """创建日志输出区域"""
        section = ctk.CTkFrame(self, fg_color="#2b2b2b")
        section.grid(row=2, column=0, sticky="nsew")
        section.grid_columnconfigure(0, weight=1)
        section.grid_rowconfigure(1, weight=1)
        
        # 标题
        title = ctk.CTkLabel(
            section,
            text="📋 日志输出",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        title.grid(row=0, column=0, sticky="w", padx=15, pady=10)
        
        # 日志文本框
        self.log_textbox = ctk.CTkTextbox(
            section,
            font=ctk.CTkFont(family="Consolas", size=11),
            fg_color="#1e1e1e"
        )
        self.log_textbox.grid(row=1, column=0, sticky="nsew", padx=15, pady=(0, 15))
    
    def add_log(self, message):
        """添加日志"""
        import datetime
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        self.log_textbox.insert("end", f"[{timestamp}] {message}\n")
        self.log_textbox.see("end")
    
    def clear_log(self):
        """清空日志"""
        self.log_textbox.delete("1.0", "end")
    
    def create_task_item(self, file_path, operation, config, description):
        """创建任务项"""
        # 移除空提示
        if hasattr(self, 'empty_label') and self.empty_label.winfo_exists():
            self.empty_label.destroy()
        
        # 生成输出路径
        output_path = self.generate_output_path(file_path, operation, config)
        
        # 添加任务到 BatchProcessor
        task_id = self.main_window.batch_processor.add_task(
            input_path=file_path,
            output_path=output_path,
            operation=operation,
            config=config
        )
        
        # 创建 UI 任务项
        task_item = TaskItem(
            self.task_list_frame,
            file_path,
            operation,
            config,
            description,
            task_id=task_id  # 传递 task_id 以便后续关联
        )
        task_item.grid(sticky="ew", pady=5)
        
        self.task_items.append(task_item)
    
    def generate_output_path(self, file_path, operation, config):
        """生成输出文件路径"""
        output_dir = self.main_window.output_dir
        basename = os.path.basename(file_path)
        name, ext = os.path.splitext(basename)
        
        # 根据操作类型调整输出扩展名和文件名
        if operation == "视频转GIF":
            return os.path.join(output_dir, f"{name}.gif")
        elif operation in ["音频提取", "音频转换"]:
            fmt = config.get('format', 'mp3')
            return os.path.join(output_dir, f"{name}.{fmt}")
        elif operation in ["视频截图", "批量截图"]:
            return os.path.join(output_dir, f"{name}.jpg")
        elif operation in ["视频分割", "音频分割"]:
            # 分割操作输出到子目录
            return os.path.join(output_dir, f"{name}_split", f"{name}_part001{ext}")
        elif operation == "图片序列转视频":
            return os.path.join(output_dir, f"{os.path.basename(file_path)}_video.mp4")
        else:
            # 默认：添加 _output 后缀
            return os.path.join(output_dir, f"{name}_output{ext}")
    
    def clear_completed(self):
        """清空已完成任务"""
        for task_item in self.task_items[:]:
            if task_item.is_completed():
                task_item.destroy()
                self.task_items.remove(task_item)
        
        # 如果没有任务了，显示提示
        if not self.task_items:
            self.empty_label = ctk.CTkLabel(
                self.task_list_frame,
                text="暂无任务，选择左侧功能开始添加任务",
                text_color="gray"
            )
            self.empty_label.grid(row=0, column=0, pady=50)
    
    def update_progress(self, progress, speed=None, fps=None, time=None):
        """更新进度"""
        self.progress_bar.set(progress / 100)
        
        if speed:
            self.speed_label.configure(text=f"速度: {speed}")
        if fps:
            self.fps_label.configure(text=f"FPS: {fps}")
        if time:
            self.time_label.configure(text=f"时间: {time}")
