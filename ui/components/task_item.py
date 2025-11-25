"""
任务项组件
"""
import customtkinter as ctk
import os
import subprocess
import platform


class TaskItem(ctk.CTkFrame):
    """任务项类"""
    
    def __init__(self, parent, file_path, operation, config, description, task_id=None, on_delete=None, output_path=None):
        super().__init__(parent, fg_color="#FFFFFF", height=70, corner_radius=8, border_width=1, border_color="#E0E0E0")
        
        self.file_path = file_path
        self.output_path = output_path  # 输出文件路径
        self.operation = operation
        self.config = config
        self.description = description
        self.task_id = task_id  # 关联的 BatchProcessor 任务 ID
        self.status = "pending"  # pending, running, completed, failed
        self.on_delete = on_delete
        
        # 布局配置：禁止自动调整大小，配置行列权重以实现居中
        self.grid_propagate(False)
        self.grid_columnconfigure(1, weight=1)  # 中间信息区域可扩展
        self.grid_rowconfigure(0, weight=1)     # 内容垂直居中
        
        self.create_widgets()

    
    def create_widgets(self):
        """创建控件"""
        # 1. 复选框（第0列，垂直居中）
        self.checkbox = ctk.CTkCheckBox(self, text="", width=20)
        self.checkbox.grid(row=0, column=0, padx=10, sticky="")
        
        # 2. 中间信息区域（第1列，水平填充，垂直居中）
        info_frame = ctk.CTkFrame(self, fg_color="transparent")
        info_frame.grid(row=0, column=1, sticky="ew", padx=10)
        info_frame.grid_columnconfigure(1, weight=1)  # 进度条列可扩展
        
        # --- 第一行：文件名 + 进度条 ---
        filename = os.path.basename(self.file_path)
        # 限制文件名长度，超过36个字符截断（约2行）
        if len(filename) > 36:
            filename = filename[:33] + "..."
        
        file_label = ctk.CTkLabel(
            info_frame,
            text=filename,
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color="#333333",
            anchor="w",
            justify="left",
            wraplength=240,
            width=240
        )
        # pady=(4, 2) 稍微减小顶部间距，以容纳可能的双行文件名
        file_label.grid(row=0, column=0, sticky="w", pady=(4, 2))
        
        self.progress_bar = ctk.CTkProgressBar(info_frame, height=16)
        self.progress_bar.grid(row=0, column=1, sticky="ew", padx=(10, 0), pady=(4, 2))
        self.progress_bar.set(0)
        
        # --- 第二行：描述信息 + 进度详情 ---
        # 第二行：视频信息（单行显示）
        info_text = f"{self.operation} - {self.description}"
        if len(info_text) > 55:
            info_text = info_text[:52] + "..."
            
        self.video_info_label = ctk.CTkLabel(
            info_frame,
            text=info_text,
            font=ctk.CTkFont(size=9),
            text_color="#666666",
            anchor="w",
            justify="left",
            wraplength=240,
            width=240
        )
        self.video_info_label.grid(row=1, column=0, sticky="w", pady=(0, 0))
        
        # 右侧容器：百分比 + 转码信息
        right_info = ctk.CTkFrame(info_frame, fg_color="transparent")
        right_info.grid(row=1, column=1, sticky="ew", pady=(0, 0), padx=(10, 0))
        
        self.percent_label = ctk.CTkLabel(
            right_info,
            text="0%",
            font=ctk.CTkFont(size=9),
            text_color="#666666",
            anchor="w"
        )
        self.percent_label.pack(side="left")
        
        self.progress_info_label = ctk.CTkLabel(
            right_info,
            text="",
            font=ctk.CTkFont(size=9),
            text_color="#666666",
            anchor="e"
        )
        self.progress_info_label.pack(side="right")
        
        # 3. 状态标签（第2列，垂直居中）
        self.status_label = ctk.CTkLabel(
            self,
            text="⚪ 待处理",
            width=80,
            font=ctk.CTkFont(size=10),
            text_color="#666666"
        )
        self.status_label.grid(row=0, column=2, padx=(5, 5))
        
        # 4. 打开文件夹按钮（第3列，初始隐藏，垂直居中）
        self.open_folder_btn = ctk.CTkButton(
            self,
            text="📁",
            width=40,
            height=40,
            font=ctk.CTkFont(size=16),
            fg_color="transparent",
            text_color="#1976D2",
            hover_color="#E3F2FD",
            corner_radius=20,
            command=self.open_output_folder
        )
        # 常驻显示
        self.open_folder_btn.grid(row=0, column=3, padx=(0, 5))
        
        # 5. 删除按钮（第4列，固定位置，垂直居中）
        self.del_btn = ctk.CTkButton(
            self,
            text="×",
            width=40,
            height=40,
            font=ctk.CTkFont(size=20),  # 叉号需要大一点
            fg_color="transparent",
            text_color="#dc3545",
            hover_color="#FFE5E5",
            corner_radius=20,           # 正圆
            command=self.delete_self
        )
        self.del_btn.grid(row=0, column=4, padx=(5, 10))
        
    def set_enabled(self, enabled):
        """设置是否启用"""
        state = "normal" if enabled else "disabled"
        try:
            if self.del_btn.winfo_exists():
                self.del_btn.configure(state=state)
            if self.checkbox.winfo_exists():
                self.checkbox.configure(state=state)
        except Exception:
            pass
    
    def set_status(self, status):
        """设置状态"""
        self.status = status
        
        status_map = {
            "pending": ("⚪ 待处理", "#666666"),
            "running": ("🔵 处理中", "#00D9FF"),
            "completed": ("✅ 完成", "#28a745"),
            "failed": ("❌ 失败", "#dc3545"),
            "cancelled": ("🟠 已取消", "#ff9800")
        }
        
        if status in status_map:
            text, color = status_map[status]
            self.status_label.configure(text=text, text_color=color)
            
        if status == "completed":
            self.progress_bar.set(1.0)
            self.percent_label.configure(text="100%")
            self.progress_info_label.configure(text="")
        elif status == "failed":
            self.progress_info_label.configure(text="处理失败", text_color="#dc3545")
    
    def update_progress(self, percent, speed=None, fps=None, time_str=None):
        """更新进度"""
        self.progress_bar.set(percent / 100.0)
        self.percent_label.configure(text=f"{int(percent)}%")
        
        info_parts = []
        if speed:
            info_parts.append(f"速度: {speed}x")
        if fps:
            info_parts.append(f"FPS: {fps}")
        if time_str:
            info_parts.append(f"时间: {time_str}")
        
        if info_parts:
            self.progress_info_label.configure(text=" | ".join(info_parts), text_color="#666666")
    
    def is_completed(self):
        """是否已完成"""
        return self.status in ["completed", "failed", "cancelled"]
    
    def delete_self(self):
        """删除自己"""
        if self.on_delete:
            self.on_delete(self)
        self.destroy()
    
    def open_output_folder(self):
        """打开输出文件夹"""
        try:
            if self.output_path:
                output_dir = os.path.dirname(self.output_path)
            else:
                output_dir = os.path.dirname(self.file_path)
            
            if not os.path.exists(output_dir):
                print(f"输出目录不存在: {output_dir}")
                return
            
            if platform.system() == "Windows":
                os.startfile(output_dir)
            elif platform.system() == "Darwin":
                subprocess.Popen(["open", output_dir])
            else:
                subprocess.Popen(["xdg-open", output_dir])
        except Exception as e:
            print(f"打开文件夹失败: {e}")
