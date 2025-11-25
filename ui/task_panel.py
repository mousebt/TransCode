"""
右侧任务面板模块
"""
import customtkinter as ctk
import os
from ui.components.task_item import TaskItem


class TaskPanel(ctk.CTkFrame):
    """任务面板类"""
    
    def __init__(self, parent, main_window):
        super().__init__(parent, fg_color="#FFFFFF", corner_radius=15, border_width=1, border_color="#E0E0E0")
        self.main_window = main_window
        
        self.grid_rowconfigure(0, weight=1)  # 任务队列区域可扩展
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
        section = ctk.CTkFrame(self, fg_color="transparent")
        section.grid(row=0, column=0, sticky="nsew", pady=(10, 5), padx=10)  # 增加内边距
        section.grid_rowconfigure(1, weight=1)  # 任务列表可扩展
        section.grid_columnconfigure(0, weight=1)
        
        # 标题栏
        header = ctk.CTkFrame(section, fg_color="#F8F9FA", height=40, corner_radius=8)
        header.grid(row=0, column=0, sticky="ew")
        header.grid_propagate(False)
        header.grid_columnconfigure(0, weight=1)
        
        title = ctk.CTkLabel(
            header,
            text="📑 任务队列",  # 换个图标
            font=ctk.CTkFont(family="Microsoft YaHei UI", size=14, weight="bold"),
            text_color="#1565C0"  # 深蓝色
        )
        title.grid(row=0, column=0, sticky="w", padx=15)
        
        # 任务列表（可滚动，动态高度，美化滚动条）
        self.task_list_frame = ctk.CTkScrollableFrame(
            section,
            fg_color="#FFFFFF",
            scrollbar_button_color="#F0F0F0",
            scrollbar_button_hover_color="#E0E0E0"
        )
        self.task_list_frame._scrollbar.configure(width=8) # 变细
        self.task_list_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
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
        """创建任务统计区域"""
        section = ctk.CTkFrame(self, fg_color="transparent", height=80)
        section.grid(row=1, column=0, sticky="ew", pady=(0, 5), padx=10)
        section.grid_propagate(False)
        section.grid_columnconfigure(0, weight=1)
        
        # 标题
        title = ctk.CTkLabel(
            section,
            text="📈 任务统计",  # 换个图标
            font=ctk.CTkFont(family="Microsoft YaHei UI", size=14, weight="bold"),
            text_color="#1565C0"  # 深蓝色
        )
        title.grid(row=0, column=0, sticky="w", padx=5, pady=(10, 5))
        
        # 统计信息
        stats_frame = ctk.CTkFrame(section, fg_color="#F8F9FA", corner_radius=8)
        stats_frame.grid(row=1, column=0, sticky="ew", padx=15, pady=(0, 10))
        stats_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)
        
        # 总任务数
        self.total_label = ctk.CTkLabel(stats_frame, text="总计: 0", font=ctk.CTkFont(size=11))
        self.total_label.grid(row=0, column=0, padx=10, pady=8)
        
        # 待处理
        self.pending_label = ctk.CTkLabel(stats_frame, text="待处理: 0", font=ctk.CTkFont(size=11), text_color="gray")
        self.pending_label.grid(row=0, column=1, padx=10, pady=8)
        
        # 处理中
        self.running_label = ctk.CTkLabel(stats_frame, text="处理中: 0", font=ctk.CTkFont(size=11), text_color="#007BFF")  # 深蓝色
        self.running_label.grid(row=0, column=2, padx=10, pady=8)
        
        # 已完成
        self.completed_label = ctk.CTkLabel(stats_frame, text="已完成: 0", font=ctk.CTkFont(size=11), text_color="green")
        self.completed_label.grid(row=0, column=3, padx=10, pady=8)
    
    def create_log_section(self):
        """创建日志输出区域"""
        section = ctk.CTkFrame(self, fg_color="transparent")
        section.grid(row=2, column=0, sticky="nsew", padx=10, pady=(0, 10))
        section.grid_columnconfigure(0, weight=1)
        section.grid_rowconfigure(1, weight=1)
        
        # 标题
        title = ctk.CTkLabel(
            section,
            text="📜 日志输出",  # 换个图标
            font=ctk.CTkFont(family="Microsoft YaHei UI", size=14, weight="bold"),
            text_color="#1565C0"  # 深蓝色
        )
        title.grid(row=0, column=0, sticky="w", padx=5, pady=10)
        
        # 日志文本框
        self.log_textbox = ctk.CTkTextbox(
            section,
            font=ctk.CTkFont(family="Consolas", size=11),
            fg_color="#F8F9FA",
            text_color="#333333",
            corner_radius=8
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
            task_id=task_id,  # 传递 task_id 以便后续关联
            on_delete=self.remove_task_item,
            output_path=output_path  # 传递输出路径
        )
        task_item.grid(sticky="ew", pady=5)
        
        self.task_items.append(task_item)
        
        # 更新统计信息
        self.update_statistics()

    def remove_task_item(self, task_item):
        """移除任务项回调"""
        if task_item in self.task_items:
            self.task_items.remove(task_item)
        
        # 从 BatchProcessor 中移除
        if task_item.task_id is not None:
            self.main_window.batch_processor.remove_task(task_item.task_id)
        
        # 更新统计信息
        self.update_statistics()
    
    def generate_output_path(self, file_path, operation, config):
        """生成输出文件路径"""
        output_dir = self.main_window.output_dir
        basename = os.path.basename(file_path)
        name, ext = os.path.splitext(basename)
        
        # 根据操作类型调整输出扩展名和文件名
        if operation == "视频转GIF":
            path = os.path.join(output_dir, f"{name}.gif")
        elif operation in ["音频提取", "音频转换"]:
            fmt = config.get('format', 'mp3')
            path = os.path.join(output_dir, f"{name}.{fmt}")
        elif operation in ["视频截图", "批量截图"]:
            path = os.path.join(output_dir, f"{name}.jpg")
        elif operation in ["视频分割", "音频分割"]:
            # 分割操作输出到子目录
            return os.path.join(output_dir, f"{name}_split", f"{name}_part001{ext}")
        elif operation == "图片序列转视频":
            path = os.path.join(output_dir, f"{os.path.basename(file_path)}_video.mp4")
        elif operation == "AI字幕生成":
            fmt = config.get('format', 'srt')
            path = os.path.join(output_dir, f"{name}.{fmt}")
        elif operation == "字幕提取":
            path = os.path.join(output_dir, f"{name}.srt")
        else:
            # 默认：添加 _output 后缀
            # 默认：添加 _output 后缀
            path = os.path.join(output_dir, f"{name}_output{ext}")
            
        # 自动重命名处理
        if os.path.exists(path):
            base, extension = os.path.splitext(path)
            counter = 1
            new_path = f"{base}_{counter}{extension}"
            while os.path.exists(new_path):
                counter += 1
                new_path = f"{base}_{counter}{extension}"
            return new_path
            
        return path
    
    def clear_completed(self):
        """清空任务列表"""
        # 复制列表进行遍历，因为 remove_task_item 会修改 self.task_items
        for task_item in self.task_items[:]:
            if task_item.status != "running":
                task_item.destroy()
                self.remove_task_item(task_item)
        
        # 如果没有任务了，显示提示
        if not self.task_items:
            self.empty_label = ctk.CTkLabel(
                self.task_list_frame,
                text="暂无任务，选择左侧功能开始添加任务",
                text_color="gray"
            )
            self.empty_label.grid(row=0, column=0, pady=50)
    
    def update_statistics(self):
        """更新任务统计信息"""
        total = len(self.task_items)
        pending = sum(1 for item in self.task_items if item.status == "pending")
        running = sum(1 for item in self.task_items if item.status == "running")
        completed = sum(1 for item in self.task_items if item.status == "completed")
        
        self.total_label.configure(text=f"总计: {total}")
        self.pending_label.configure(text=f"待处理: {pending}")
        self.running_label.configure(text=f"处理中: {running}")
        self.completed_label.configure(text=f"已完成: {completed}")

    def set_enabled(self, enabled):
        """设置是否启用"""
        for item in self.task_items:
            item.set_enabled(enabled)
