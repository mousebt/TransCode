"""
任务项组件
"""
import customtkinter as ctk
import os


class TaskItem(ctk.CTkFrame):
    """任务项类"""
    
    def __init__(self, parent, file_path, operation, config, description, task_id=None, on_delete=None):
        super().__init__(parent, fg_color="#1e1e1e", height=80)  # 增加高度以适应2行文本
        
        self.file_path = file_path
        self.operation = operation
        self.config = config
        self.description = description
        self.task_id = task_id  # 关联的 BatchProcessor 任务 ID
        self.status = "pending"  # pending, running, completed, failed
        self.on_delete = on_delete
        
        self.grid_propagate(False)
        self.grid_columnconfigure(1, weight=1)
        
        self.create_widgets()


    
    def create_widgets(self):
        """创建控件"""
        # 复选框（垂直居中）
        self.checkbox = ctk.CTkCheckBox(self, text="", width=20)
        self.checkbox.grid(row=0, column=0, rowspan=2, padx=10, sticky="")  # 移除sticky="n"实现居中
        
        # 文件信息和进度
        info_frame = ctk.CTkFrame(self, fg_color="transparent")
        info_frame.grid(row=0, column=1, rowspan=2, sticky="nsew", padx=10, pady=3)
        info_frame.grid_columnconfigure(1, weight=1)  # 进度条列可扩展
        
        # 第一行：文件名（支持换行，最多2行）
        filename = os.path.basename(self.file_path)
        file_label = ctk.CTkLabel(
            info_frame,
            text=filename,
            font=ctk.CTkFont(size=11, weight="bold"),
            anchor="w",
            width=200,  # 固定宽度
            wraplength=200,  # 超过200px自动换行
            justify="left",
            height=32  # 固定高度，约2行（每行16px）
        )
        file_label.grid(row=0, column=0, sticky="nw", pady=(5, 0))  # 使用nw对齐
        
        # 进度条（填满剩余空间）
        self.progress_bar = ctk.CTkProgressBar(info_frame, height=16)
        self.progress_bar.grid(row=0, column=1, sticky="ew", padx=(10, 0), pady=(5, 0))
        self.progress_bar.set(0)
        
        # 第二行：视频信息（左，支持换行，最多2行）
        self.video_info_label = ctk.CTkLabel(
            info_frame,
            text=f"{self.operation} - {self.description}",
            font=ctk.CTkFont(size=9),
            text_color="gray",
            anchor="w",
            width=200,  # 固定宽度
            wraplength=200,  # 超过200px自动换行
            justify="left",
            height=24  # 固定高度，约2行（每行12px）
        )
        self.video_info_label.grid(row=1, column=0, sticky="nw", pady=(0, 0))  # 减小上边距
        
        # 右侧容器：百分比 + 转码信息
        right_info = ctk.CTkFrame(info_frame, fg_color="transparent")
        right_info.grid(row=1, column=1, sticky="ew", pady=(0, 0), padx=(10, 0))  # 减小上边距
        
        # 百分比标签（左对齐）
        self.percent_label = ctk.CTkLabel(
            right_info,
            text="0%",
            font=ctk.CTkFont(size=9),
            text_color="gray",
            anchor="w"
        )
        self.percent_label.pack(side="left")
        
        # 转码信息（右对齐）
        self.progress_info_label = ctk.CTkLabel(
            right_info,
            text="",
            font=ctk.CTkFont(size=9),
            text_color="gray",
            anchor="e"
        )
        self.progress_info_label.pack(side="right")
        
        # 状态标签
        self.status_label = ctk.CTkLabel(
            self,
            text="⚪ 待处理",
            width=80,
            font=ctk.CTkFont(size=10)
        )
        self.status_label.grid(row=0, column=2, rowspan=2, padx=10)
        
        # 删除按钮
        # 删除按钮
        self.del_btn = ctk.CTkButton(
            self,
            text="🗑️",
            width=35,
            height=35,
            fg_color="transparent",
            hover_color="#dc3545",
            command=self.delete_self
        )
        self.del_btn.grid(row=0, column=3, rowspan=2, padx=10)
        
    def set_enabled(self, enabled):
        """设置是否启用"""
        state = "normal" if enabled else "disabled"
        try:
            if self.del_btn.winfo_exists():
                self.del_btn.configure(state=state)
            if self.checkbox.winfo_exists():
                self.checkbox.configure(state=state)
        except Exception:
            pass  # 忽略已销毁控件的错误
    
    def set_status(self, status):
        """设置状态"""
        self.status = status
        
        status_map = {
            "pending": ("⚪ 待处理", "gray"),
            "running": ("🔵 处理中", "#00D9FF"),  # 亮青色
            "completed": ("✅ 完成", "green"),
            "failed": ("❌ 失败", "red"),
            "cancelled": ("🟠 已取消", "orange")
        }
        
        if status in status_map:
            text, color = status_map[status]
            self.status_label.configure(text=text, text_color=color)
            
        # 完成时设置进度为100%
        if status == "completed":
            self.progress_bar.set(1.0)
            self.percent_label.configure(text="100%")
            self.progress_info_label.configure(text="")
        elif status == "failed":
            self.progress_info_label.configure(text="处理失败", text_color="red")
    
    def update_progress(self, percent, speed=None, fps=None, time_str=None):
        """更新进度"""
        self.progress_bar.set(percent / 100.0)
        
        # 更新百分比显示
        self.percent_label.configure(text=f"{int(percent)}%")
        
        # 构建进度信息文本
        info_parts = []
        if speed:
            info_parts.append(f"速度: {speed}x")
        if fps:
            info_parts.append(f"FPS: {fps}")
        if time_str:
            info_parts.append(f"时间: {time_str}")
        
        if info_parts:
            self.progress_info_label.configure(text=" | ".join(info_parts), text_color="gray")
    
    def is_completed(self):
        """是否已完成"""
        return self.status in ["completed", "failed", "cancelled"]
    
    def delete_self(self):
        """删除自己"""
        if self.on_delete:
            self.on_delete(self)
        self.destroy()
