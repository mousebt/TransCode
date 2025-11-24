"""
NVENC Transcoder Pro - 新版界面
采用任务队列式设计，更清晰的操作流程
"""
import customtkinter as ctk
import os
import sys
import threading
import asyncio
from tkinter import filedialog
from core.transcoder import Transcoder
from core.preset_manager import PresetManager
from core.batch_processor import BatchProcessor, BatchTask, TaskStatus
from video_features import VideoFeatures
import datetime
from CTkMessagebox import CTkMessagebox
from languages import TRANSLATIONS
import json

# Set theme
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class TaskQueueApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # Window setup
        self.title("🎬 NVENC Transcoder Pro")
        self.geometry("1400x900")
        
        # Initialize core
        self.transcoder = Transcoder()
        self.preset_manager = PresetManager()
        self.batch_processor = BatchProcessor(self.transcoder)
        self.video_features = VideoFeatures(self)
        self.current_operation = "单视频转码"
        
        # Config
        self.load_config()
        
        # Create UI
        self.create_ui()
        
        # Center window
        self.update_idletasks()
        self.center_window(1400, 900)
    
    def load_config(self):
        """加载配置"""
        try:
            with open("config.json", "r", encoding="utf-8") as f:
                config = json.load(f)
                self.lang = config.get("language", "zh")
                self.output_dir = config.get("output_dir", "E:\\OUTPUT")
        except:
            self.lang = "zh"
            self.output_dir = "E:\\OUTPUT"
        
        if not os.path.exists(self.output_dir):
            try:
                os.makedirs(self.output_dir)
            except:
                self.output_dir = os.getcwd()
    
    def center_window(self, width, height):
        """居中窗口"""
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        self.geometry(f"{width}x{height}+{x}+{y}")
    
    def create_ui(self):
        """创建UI"""
        # 顶部工具栏
        self.create_toolbar()
        
        # 主内容区域
        main_container = ctk.CTkFrame(self, fg_color="transparent")
        main_container.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        main_container.grid_columnconfigure(1, weight=1)
        main_container.grid_rowconfigure(0, weight=1)
        
        # 左侧操作类型面板
        self.create_operation_panel(main_container)
        
        # 右侧任务队列面板
        self.create_task_panel(main_container)
    
    def create_toolbar(self):
        """创建顶部工具栏"""
        toolbar = ctk.CTkFrame(self, height=60, fg_color="#2b2b2b")
        toolbar.pack(fill="x", padx=10, pady=10)
        toolbar.pack_propagate(False)
        
        # 左侧：标题
        title_label = ctk.CTkLabel(
            toolbar, 
            text="🎬 NVENC Transcoder Pro", 
            font=ctk.CTkFont(size=18, weight="bold")
        )
        title_label.pack(side="left", padx=20)
        
        # 右侧：控制按钮
        btn_frame = ctk.CTkFrame(toolbar, fg_color="transparent")
        btn_frame.pack(side="right", padx=20)
        
        self.btn_start = ctk.CTkButton(
            btn_frame,
            text="▶️ 开始",
            width=100,
            height=35,
            fg_color="#28a745",
            hover_color="#218838",
            command=self.start_processing
        )
        self.btn_start.pack(side="left", padx=5)
        
        self.btn_pause = ctk.CTkButton(
            btn_frame,
            text="⏸ 暂停",
            width=100,
            height=35,
            fg_color="#ffc107",
            hover_color="#e0a800",
            command=self.pause_processing,
            state="disabled"
        )
        self.btn_pause.pack(side="left", padx=5)
        
        self.btn_stop = ctk.CTkButton(
            btn_frame,
            text="⏹ 停止",
            width=100,
            height=35,
            fg_color="#dc3545",
            hover_color="#c82333",
            command=self.stop_processing,
            state="disabled"
        )
        self.btn_stop.pack(side="left", padx=5)
        
        self.btn_clear = ctk.CTkButton(
            btn_frame,
            text="🗑️ 清空",
            width=100,
            height=35,
            fg_color="#6c757d",
            hover_color="#5a6268",
            command=self.clear_completed
        )
        self.btn_clear.pack(side="left", padx=5)
    
    def create_operation_panel(self, parent):
        """创建左侧操作类型面板"""
        panel = ctk.CTkFrame(parent, width=280, fg_color="#2b2b2b")
        panel.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        panel.grid_propagate(False)
        
        # 标题
        title = ctk.CTkLabel(
            panel,
            text="📋 功能分类",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        title.pack(pady=20)
        
        # 创建可滚动框架
        scroll_frame = ctk.CTkScrollableFrame(panel, fg_color="transparent")
        scroll_frame.pack(fill="both", expand=True, padx=10)
        
        # 定义分类和子功能
        self.categories = {
            "🎬 视频": {
                "icon": "🎬",
                "expanded": True,
                "operations": [
                    ("单视频转码", "单视频转码"),
                    ("批量转码", "批量转码"),
                    ("视频分割", "视频分割"),
                    ("视频合并", "视频合并"),
                    ("视频裁剪", "视频裁剪"),
                    ("视频旋转", "视频旋转"),
                    ("添加水印", "添加水印"),
                ]
            },
            "🎵 音频": {
                "icon": "🎵",
                "expanded": False,
                "operations": [
                    ("音频提取", "音频提取"),
                    ("音频合并", "音频合并"),
                    ("音频标准化", "音频标准化"),
                    ("音频转换", "音频转换"),
                    ("音频剪辑", "音频剪辑"),
                ]
            },
            "🖼️ 图片": {
                "icon": "🖼️",
                "expanded": False,
                "operations": [
                    ("视频转GIF", "视频转GIF"),
                    ("视频截图", "视频截图"),
                    ("批量截图", "批量截图"),
                    ("图片序列转视频", "图片序列转视频"),
                ]
            },
            "📝 字幕": {
                "icon": "📝",
                "expanded": False,
                "operations": [
                    ("AI字幕生成", "AI字幕生成"),
                    ("字幕烧录", "字幕烧录"),
                    ("字幕提取", "字幕提取"),
                    ("字幕翻译", "字幕翻译"),
                ]
            }
        }
        
        self.operation_buttons = {}
        self.category_frames = {}
        
        # 创建分类和子功能
        for category_name, category_data in self.categories.items():
            self.create_category(scroll_frame, category_name, category_data)
    
    def create_category(self, parent, category_name, category_data):
        """创建一个分类及其子功能"""
        # 分类容器
        category_container = ctk.CTkFrame(parent, fg_color="transparent")
        category_container.pack(fill="x", pady=5)
        
        # 分类标题按钮（可点击展开/折叠）
        category_btn = ctk.CTkButton(
            category_container,
            text=f"{'▼' if category_data['expanded'] else '▶'} {category_name}",
            width=250,
            height=40,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#3a3a3a",
            hover_color="#4a4a4a",
            anchor="w",
            command=lambda: self.toggle_category(category_name)
        )
        category_btn.pack(fill="x")
        
        # 子功能容器
        operations_frame = ctk.CTkFrame(category_container, fg_color="transparent")
        if category_data['expanded']:
            operations_frame.pack(fill="x", pady=(5, 0))
        
        # 保存引用
        self.category_frames[category_name] = {
            'button': category_btn,
            'frame': operations_frame,
            'expanded': category_data['expanded']
        }
        
        # 创建子功能按钮
        for op_text, op_name in category_data['operations']:
            op_btn = ctk.CTkButton(
                operations_frame,
                text=f"  • {op_text}",
                width=240,
                height=35,
                font=ctk.CTkFont(size=13),
                fg_color="#2b2b2b" if op_name != "单视频转码" else "#0066CC",
                hover_color="#3a3a3a",
                anchor="w",
                command=lambda op=op_name: self.select_operation(op)
            )
            op_btn.pack(fill="x", pady=2, padx=(10, 0))
            self.operation_buttons[op_name] = op_btn
    
    def toggle_category(self, category_name):
        """展开/折叠分类"""
        category = self.category_frames[category_name]
        
        if category['expanded']:
            # 折叠
            category['frame'].pack_forget()
            category['button'].configure(text=f"▶ {category_name}")
            category['expanded'] = False
        else:
            # 展开
            category['frame'].pack(fill="x", pady=(5, 0))
            category['button'].configure(text=f"▼ {category_name}")
            category['expanded'] = True
    
    def create_task_panel(self, parent):
        """创建右侧任务队列面板"""
        panel = ctk.CTkFrame(parent, fg_color="transparent")
        panel.grid(row=0, column=1, sticky="nsew")
        panel.grid_rowconfigure(1, weight=1)
        panel.grid_columnconfigure(0, weight=1)
        
        # 任务队列区域
        self.create_task_queue_section(panel)
        
        # 任务详情区域
        self.create_task_detail_section(panel)
        
        # 日志输出区域
        self.create_log_section(panel)
    
    def create_task_queue_section(self, parent):
        """创建任务队列区域"""
        section = ctk.CTkFrame(parent, fg_color="#2b2b2b")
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
        
        # 添加任务按钮
        add_btn = ctk.CTkButton(
            header,
            text="➕ 添加任务",
            width=100,
            height=30,
            fg_color="#0066CC",
            command=self.add_task
        )
        add_btn.grid(row=0, column=1, padx=15)
        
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
            text="暂无任务，点击上方'➕ 添加任务'开始",
            text_color="gray"
        )
        self.empty_label.grid(row=0, column=0, pady=50)
    
    def create_task_detail_section(self, parent):
        """创建任务详情区域"""
        section = ctk.CTkFrame(parent, fg_color="#2b2b2b", height=150)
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
    
    def create_log_section(self, parent):
        """创建日志输出区域"""
        section = ctk.CTkFrame(parent, fg_color="#2b2b2b")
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
        self.log("🚀 NVENC Transcoder Pro 已启动")
        self.log(f"📁 输出目录: {self.output_dir}")
    
    def log(self, message):
        """添加日志"""
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        self.log_textbox.insert("end", f"[{timestamp}] {message}\n")
        self.log_textbox.see("end")
    
    def select_operation(self, operation):
        """选择操作类型"""
        self.current_operation = operation
        
        # 更新按钮颜色
        for op_name, btn in self.operation_buttons.items():
            if op_name == operation:
                btn.configure(fg_color="#0066CC")
            else:
                btn.configure(fg_color="#3a3a3a")
        
        self.log(f"✅ 已选择操作: {operation}")
    
            self.add_audio_merge_task()
        elif op == "音频标准化":
            self.add_normalize_task()
        elif op == "音频转换":
            CTkMessagebox(master=self, title="提示", message="音频转换功能开发中...", icon="info")
        elif op == "音频剪辑":
            CTkMessagebox(master=self, title="提示", message="音频剪辑功能开发中...", icon="info")
        
        # 图片类
        elif op == "视频转GIF":
            CTkMessagebox(master=self, title="提示", message="视频转GIF功能开发中...", icon="info")
        elif op == "视频截图":
            CTkMessagebox(master=self, title="提示", message="视频截图功能开发中...", icon="info")
        elif op == "批量截图":
            CTkMessagebox(master=self, title="提示", message="批量截图功能开发中...", icon="info")
        elif op == "图片序列转视频":
            CTkMessagebox(master=self, title="提示", message="图片序列转视频功能开发中...", icon="info")
        
        # 字幕类
        elif op == "AI字幕生成":
            self.add_subtitle_task()
        elif op == "字幕烧录":
            CTkMessagebox(master=self, title="提示", message="字幕烧录功能开发中...", icon="info")
        elif op == "字幕提取":
            CTkMessagebox(master=self, title="提示", message="字幕提取功能开发中...", icon="info")
        elif op == "字幕翻译":
            CTkMessagebox(master=self, title="提示", message="字幕翻译功能开发中...", icon="info")
        
        else:
            CTkMessagebox(master=self, title="提示", message=f"功能 '{op}' 开发中...", icon="info")
    
    def add_transcode_task(self):
        """添加转码任务"""
        # 创建配置窗口
        config_window = ctk.CTkToplevel(self)
        config_window.title("配置转码任务")
        config_window.geometry("600x500")
        
        # 居中显示
        config_window.update_idletasks()
        x = self.winfo_x() + (self.winfo_width() - 600) // 2
        y = self.winfo_y() + (self.winfo_height() - 500) // 2
        config_window.geometry(f"600x500+{x}+{y}")
        
        # 预设选择
        ctk.CTkLabel(config_window, text="预设方案:", font=ctk.CTkFont(size=14, weight="bold")).pack(pady=(20, 5))
        preset_var = ctk.StringVar(value="快速转码 (H.264)")
        preset_menu = ctk.CTkOptionMenu(
            config_window,
            variable=preset_var,
            values=self.preset_manager.get_preset_names(),
            width=400
        )
        preset_menu.pack(pady=5)
        
        # 文件选择
        ctk.CTkLabel(config_window, text="选择文件:", font=ctk.CTkFont(size=14, weight="bold")).pack(pady=(20, 5))
        
        file_frame = ctk.CTkFrame(config_window, fg_color="transparent")
        file_frame.pack(pady=5)
        
        file_label = ctk.CTkLabel(file_frame, text="未选择文件", width=300)
        file_label.pack(side="left", padx=5)
        
        selected_files = []
        
        def select_files():
            files = filedialog.askopenfilenames(
                parent=config_window,
                title="选择视频文件",
                filetypes=[("Video files", "*.mp4 *.mkv *.avi *.mov *.flv *.wmv"), ("All files", "*.*")]
            )
            if files:
                selected_files.clear()
                selected_files.extend(files)
                file_label.configure(text=f"已选择 {len(files)} 个文件")
        
        ctk.CTkButton(file_frame, text="浏览...", width=80, command=select_files).pack(side="left", padx=5)
        
        # 确认按钮
        def confirm():
            if not selected_files:
                CTkMessagebox(master=config_window, title="提示", message="请先选择文件！", icon="warning")
                return
            
            preset_name = preset_var.get()
            preset = self.preset_manager.get_preset(preset_name)
            
            for file_path in selected_files:
                self.create_task_item(
                    file_path=file_path,
                    operation="视频转码",
                    config=preset,
                    description=f"{preset_name}"
                )
            
            self.log(f"✅ 已添加 {len(selected_files)} 个转码任务")
            config_window.destroy()
        
        btn_frame = ctk.CTkFrame(config_window, fg_color="transparent")
        """添加音频合并任务"""
        CTkMessagebox(master=self, title="提示", message="音频合并功能开发中...", icon="info")
    
    def add_normalize_task(self):
        """添加音频标准化任务"""
        CTkMessagebox(master=self, title="提示", message="音频标准化功能开发中...", icon="info")
    
    def add_subtitle_task(self):
        """添加字幕生成任务"""
        CTkMessagebox(master=self, title="提示", message="AI字幕生成功能开发中...", icon="info")
    
    def create_task_item(self, file_path, operation, config, description):
        """创建任务项"""
        # 移除空提示
        if hasattr(self, 'empty_label'):
            self.empty_label.destroy()
        
        # 创建任务框
        task_frame = ctk.CTkFrame(self.task_list_frame, fg_color="#1e1e1e", height=60)
        task_frame.grid(sticky="ew", pady=5)
        task_frame.grid_propagate(False)
        task_frame.grid_columnconfigure(1, weight=1)
        
        # 复选框
        checkbox = ctk.CTkCheckBox(task_frame, text="", width=20)
        checkbox.grid(row=0, column=0, padx=10)
        
        # 文件信息
        info_frame = ctk.CTkFrame(task_frame, fg_color="transparent")
        info_frame.grid(row=0, column=1, sticky="ew", padx=10)
        
        filename = os.path.basename(file_path)
        file_label = ctk.CTkLabel(
            info_frame,
            text=filename,
            font=ctk.CTkFont(size=12, weight="bold"),
            anchor="w"
        )
        file_label.pack(anchor="w")
        
        desc_label = ctk.CTkLabel(
            info_frame,
            text=f"{operation} - {description}",
            font=ctk.CTkFont(size=10),
            text_color="gray",
            anchor="w"
        )
        desc_label.pack(anchor="w")
        
        # 状态标签
        status_label = ctk.CTkLabel(
            task_frame,
            text="⚪ 待处理",
            width=100,
            font=ctk.CTkFont(size=11)
        )
        status_label.grid(row=0, column=2, padx=10)
        
        # 删除按钮
        del_btn = ctk.CTkButton(
            task_frame,
            text="🗑️",
            width=40,
            fg_color="transparent",
            hover_color="#dc3545",
            command=lambda: task_frame.destroy()
        )
        del_btn.grid(row=0, column=3, padx=10)
    
    def start_processing(self):
        """开始处理"""
        self.log("▶️ 开始处理任务队列...")
        self.btn_start.configure(state="disabled")
        self.btn_pause.configure(state="normal")
        self.btn_stop.configure(state="normal")
    
    def pause_processing(self):
        """暂停处理"""
        self.log("⏸ 暂停处理")
        self.btn_pause.configure(text="▶️ 继续")
    
    def stop_processing(self):
        """停止处理"""
        self.log("⏹ 停止处理")
        self.btn_start.configure(state="normal")
        self.btn_pause.configure(state="disabled")
        self.btn_stop.configure(state="disabled")
    
    def clear_completed(self):
        """清空已完成任务"""
        self.log("🗑️ 清空已完成任务")

if __name__ == "__main__":
    app = TaskQueueApp()
    app.mainloop()
