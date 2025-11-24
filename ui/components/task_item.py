"""
任务项组件
"""
import customtkinter as ctk
import os


class TaskItem(ctk.CTkFrame):
    """任务项类"""
    
    def __init__(self, parent, file_path, operation, config, description, task_id=None):
        super().__init__(parent, fg_color="#1e1e1e", height=60)
        
        self.file_path = file_path
        self.operation = operation
        self.config = config
        self.description = description
        self.task_id = task_id  # 关联的 BatchProcessor 任务 ID
        self.status = "pending"  # pending, running, completed, failed
        
        self.grid_propagate(False)
        self.grid_columnconfigure(1, weight=1)
        
        self.create_widgets()
    
    def create_widgets(self):
        """创建控件"""
        # 复选框
        self.checkbox = ctk.CTkCheckBox(self, text="", width=20)
        self.checkbox.grid(row=0, column=0, padx=10)
        
        # 文件信息
        info_frame = ctk.CTkFrame(self, fg_color="transparent")
        info_frame.grid(row=0, column=1, sticky="ew", padx=10)
        
        filename = os.path.basename(self.file_path)
        file_label = ctk.CTkLabel(
            info_frame,
            text=filename,
            font=ctk.CTkFont(size=12, weight="bold"),
            anchor="w"
        )
        file_label.pack(anchor="w")
        
        desc_label = ctk.CTkLabel(
            info_frame,
            text=f"{self.operation} - {self.description}",
            font=ctk.CTkFont(size=10),
            text_color="gray",
            anchor="w"
        )
        desc_label.pack(anchor="w")
        
        # 状态标签
        self.status_label = ctk.CTkLabel(
            self,
            text="⚪ 待处理",
            width=100,
            font=ctk.CTkFont(size=11)
        )
        self.status_label.grid(row=0, column=2, padx=10)
        
        # 删除按钮
        del_btn = ctk.CTkButton(
            self,
            text="🗑️",
            width=40,
            fg_color="transparent",
            hover_color="#dc3545",
            command=self.delete_self
        )
        del_btn.grid(row=0, column=3, padx=10)
    
    def set_status(self, status):
        """设置状态"""
        self.status = status
        
        status_map = {
            "pending": ("⚪ 待处理", "gray"),
            "running": ("🔵 处理中", "blue"),
            "completed": ("✅ 完成", "green"),
            "failed": ("❌ 失败", "red"),
            "cancelled": ("🟠 已取消", "orange")
        }
        
        if status in status_map:
            text, color = status_map[status]
            self.status_label.configure(text=text, text_color=color)
    
    def is_completed(self):
        """是否已完成"""
        return self.status in ["completed", "failed", "cancelled"]
    
    def delete_self(self):
        """删除自己"""
        self.destroy()
