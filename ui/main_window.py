"""
主窗口模块
"""
import customtkinter as ctk
import json
import os
from ui.toolbar import Toolbar
from ui.operation_panel import OperationPanel
from ui.task_panel import TaskPanel
from core.transcoder import Transcoder
from core.preset_manager import PresetManager
from core.batch_processor import BatchProcessor
from utils.logger import Logger


class MainWindow(ctk.CTk):
    """主窗口类"""
    
    def __init__(self):
        super().__init__(fg_color="#F0F2F5")
        
        # 强制浅色模式
        ctk.set_appearance_mode("Light")
        
        # 窗口设置
        self.title("🎬 NVENC Transcoder Pro v4.0")
        self.geometry("1400x900")
        
        # 初始化核心模块
        self.transcoder = Transcoder()
        self.preset_manager = PresetManager()
        self.batch_processor = BatchProcessor(self.transcoder)
        self.logger = Logger()
        
        # 加载配置
        self.load_config()
        
        # 当前选中的操作
        self.current_operation = "单视频转码"
        
        # 创建UI
        self.create_ui()
        
        # 居中窗口
        self.update_idletasks()
        self.center_window(1400, 900)
        
        # 记录启动日志
        self.log("🚀 NVENC Transcoder Pro v4.0 已启动")
        self.log(f"📁 输出目录: {self.output_dir}")
    
    def load_config(self):
        """加载配置"""
        self.config_file = "config.json"
        self.config = {
            "language": "zh",
            "theme": "Dark",
            "output_dir": "E:\\OUTPUT",
            "default_input_dir": "",
            "max_split_segments": 10,
            "api_key": "",
            "default_resolutions": [
                "original",
                "3840x2160 (4K)",
                "2560x1440 (2K)",
                "1920x1080 (1080p)",
                "1280x720 (720p)",
                "854x480 (480p)"
            ],
            "default_codecs": [
                "h264_nvenc (NVIDIA H.264)",
                "hevc_nvenc (NVIDIA H.265)",
                "libx264 (CPU H.264)",
                "libx265 (CPU H.265)",
                "mpeg4"
            ]
        }
        
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, "r", encoding="utf-8") as f:
                    loaded_config = json.load(f)
                    self.config.update(loaded_config)
            except Exception as e:
                self.logger.error(f"Failed to load config: {e}")
        
        # 应用配置
        ctk.set_appearance_mode(self.config["theme"])
        self.output_dir = self.config["output_dir"]
        
        if not os.path.exists(self.output_dir):
            try:
                os.makedirs(self.output_dir)
            except:
                self.output_dir = os.getcwd()

    def save_config(self):
        """保存配置"""
        try:
            with open(self.config_file, "w", encoding="utf-8") as f:
                json.dump(self.config, f, indent=4, ensure_ascii=False)
            self.logger.info("Config saved successfully")
        except Exception as e:
            self.logger.error(f"Failed to save config: {e}")

    def update_config(self, new_config):
        """更新配置"""
        self.config.update(new_config)
        self.save_config()
        
        # 立即应用部分设置
        ctk.set_appearance_mode(self.config["theme"])
        self.output_dir = self.config["output_dir"]
        self.log("⚙️ 全局设置已更新")

    def open_settings(self):
        """打开设置对话框"""
        from ui.settings_dialog import SettingsDialog
        SettingsDialog(self)

    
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
        self.toolbar = Toolbar(self)
        self.toolbar.pack(fill="x", padx=10, pady=10)
        
        # 主内容区域
        main_container = ctk.CTkFrame(self, fg_color="transparent")
        main_container.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        main_container.grid_columnconfigure(1, weight=1)
        main_container.grid_rowconfigure(0, weight=1)
        
        # 左侧操作面板
        self.operation_panel = OperationPanel(main_container, self)
        self.operation_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        
        # 右侧任务面板
        self.task_panel = TaskPanel(main_container, self)
        self.task_panel.grid(row=0, column=1, sticky="nsew")
    
    def log(self, message):
        """添加日志"""
        self.logger.log(message)
        if hasattr(self, 'task_panel'):
            self.task_panel.add_log(message)
    
    def select_operation(self, operation):
        """选择操作"""
        self.current_operation = operation
        self.log(f"✅ 已选择操作: {operation}")
    
    def add_task(self):
        """添加任务 - 由operation_panel调用"""
        pass  # 由各功能模块实现
    
    def create_task_item(self, file_path, operation, config, description):
        """创建任务项"""
        self.task_panel.create_task_item(file_path, operation, config, description)
    
    def start_processing(self):
        """开始处理"""
        # 清空之前的日志
        self.task_panel.clear_log()
        
        self.log("▶️ 开始处理任务队列...")
        self.toolbar.set_processing_state(True)
        self.operation_panel.set_enabled(False)  # 禁用操作面板
        self.task_panel.set_enabled(False)  # 禁用任务面板操作
        
        # 设置回调函数
        self.batch_processor.on_task_start = self.on_task_start
        self.batch_processor.on_task_progress = self.on_task_progress
        self.batch_processor.on_task_complete = self.on_task_complete
        self.batch_processor.on_task_error = self.on_task_error
        self.batch_processor.on_all_complete = self.on_all_complete
        
        # 在新线程中启动处理
        import threading
        import asyncio
        
        def run_processor():
            asyncio.run(self.batch_processor.process_all())
        
        self.processing_thread = threading.Thread(target=run_processor, daemon=True)
        self.processing_thread.start()
    
    
    def on_task_start(self, task):
        """任务开始回调"""
        def update_ui():
            self.log(f"🔵 开始处理: {os.path.basename(task.input_path)}")
            # 更新对应的 TaskItem 状态
            for task_item in self.task_panel.task_items:
                if task_item.task_id == task.id:
                    task_item.set_status("running")
                    break
            # 更新统计
            self.task_panel.update_statistics()
        
        self.after(0, update_ui)
    
    def on_task_progress(self, task, progress_data):
        """任务进度回调"""
        def update_ui():
            # 更新对应 TaskItem 的进度
            percent = progress_data.get('percent', 0)
            speed = progress_data.get('speed', '-')
            fps = progress_data.get('fps', '-')
            time_str = progress_data.get('time', '-')
            
            for task_item in self.task_panel.task_items:
                if task_item.task_id == task.id:
                    task_item.update_progress(percent, speed, fps, time_str)
                    break
            
            if 'log' in progress_data:
                self.task_panel.add_log(progress_data['log'])
                print(f"[DEBUG] {progress_data['log']}")
        self.after(0, update_ui)
    
    def on_task_complete(self, task):
        """任务完成回调"""
        def update_ui():
            self.log(f"✅ 完成: {os.path.basename(task.input_path)}")
            # 更新对应的 TaskItem 状态
            for task_item in self.task_panel.task_items:
                if task_item.task_id == task.id:
                    task_item.set_status("completed")
                    break
            # 更新统计
            self.task_panel.update_statistics()
        
        self.after(0, update_ui)
    
    def on_task_error(self, task, error):
        """任务错误回调"""
        def update_ui():
            self.log(f"❌ 失败: {os.path.basename(task.input_path)} - {error}")
            # 更新对应的 TaskItem 状态
            for task_item in self.task_panel.task_items:
                if task_item.task_id == task.id:
                    task_item.set_status("failed")
                    break
            # 更新统计
            self.task_panel.update_statistics()
        
        self.after(0, update_ui)
    
    def on_all_complete(self, stats):
        """所有任务完成回调"""
        def update_ui():
            self.log(f"🎉 所有任务处理完成！成功: {stats['completed']}, 失败: {stats['failed']}")
            self.toolbar.set_processing_state(False)
            self.operation_panel.set_enabled(True)  # 启用操作面板
            self.task_panel.set_enabled(True)  # 启用任务面板操作
        
        self.after(0, update_ui)
    
    def pause_processing(self):
        """暂停处理"""
        self.log("⏸ 暂停处理")
    
    def stop_processing(self):
        """停止处理"""
        self.log("⏹ 停止处理")
        self.batch_processor.stop()  # 停止后台处理
        self.toolbar.set_processing_state(False)
        self.operation_panel.set_enabled(True)  # 启用操作面板
        self.task_panel.set_enabled(True)  # 启用任务面板操作
    
    def clear_completed(self):
        """清空已完成任务"""
        self.log("🗑️ 清空已完成任务")
        self.task_panel.clear_completed()
