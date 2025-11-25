"""
指定大小压缩功能模块
"""
import customtkinter as ctk
from tkinter import filedialog
from CTkMessagebox import CTkMessagebox
import os

class TargetSizeCompressFeature:
    """指定大小压缩功能类"""
    
    def __init__(self, app):
        self.app = app
    
    def show_config_dialog(self):
        """显示配置对话框"""
        self.window = ctk.CTkToplevel(self.app)
        self.window.title("指定大小压缩")
        self.window.geometry("500x350")
        
        # 居中显示
        self.window.update_idletasks()
        x = self.app.winfo_x() + (self.app.winfo_width() - 500) // 2
        y = self.app.winfo_y() + (self.app.winfo_height() - 350) // 2
        self.window.geometry(f"500x350+{x}+{y}")
        self.window.transient(self.app)
        self.window.grab_set()
        
        # 1. 选择文件
        ctk.CTkLabel(self.window, text="1. 选择视频文件", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=20, pady=(20, 5))
        
        file_frame = ctk.CTkFrame(self.window, fg_color="transparent")
        file_frame.pack(fill="x", padx=20)
        
        self.file_label = ctk.CTkLabel(file_frame, text="未选择文件", text_color="gray", anchor="w")
        self.file_label.pack(side="left", fill="x", expand=True)
        
        ctk.CTkButton(file_frame, text="浏览...", width=80, command=self.select_file).pack(side="right")
        
        # 2. 目标大小
        ctk.CTkLabel(self.window, text="2. 目标大小 (MB)", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=20, pady=(20, 5))
        
        size_frame = ctk.CTkFrame(self.window, fg_color="transparent")
        size_frame.pack(fill="x", padx=20)
        
        self.size_entry = ctk.CTkEntry(size_frame, placeholder_text="例如: 20")
        self.size_entry.pack(side="left", fill="x", expand=True)
        self.size_entry.insert(0, "20")
        
        ctk.CTkLabel(size_frame, text="MB").pack(side="left", padx=10)
        
        # 说明
        ctk.CTkLabel(self.window, text="注意：程序将自动计算码率以接近目标大小，\n实际大小可能会有微小偏差。", text_color="gray", justify="left").pack(anchor="w", padx=20, pady=10)
        
        # 底部按钮
        btn_frame = ctk.CTkFrame(self.window, fg_color="transparent")
        btn_frame.pack(side="bottom", fill="x", pady=20, padx=20)
        
        ctk.CTkButton(btn_frame, text="确定添加", width=120, fg_color="#28a745", hover_color="#218838", command=self.confirm).pack(side="right", padx=10)
        ctk.CTkButton(btn_frame, text="取消", width=100, fg_color="#6c757d", hover_color="#5a6268", command=self.window.destroy).pack(side="right", padx=10)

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
            self.file_label.configure(text=os.path.basename(file), text_color="white")

    def confirm(self):
        if not hasattr(self, 'selected_file'):
            CTkMessagebox(master=self.window, title="提示", message="请选择视频文件！", icon="warning")
            return
            
        try:
            target_size = float(self.size_entry.get())
            if target_size <= 0:
                raise ValueError
        except:
            CTkMessagebox(master=self.window, title="错误", message="请输入有效的目标大小（正数）！", icon="error")
            return
            
        self.app.create_task_item(
            file_path=self.selected_file,
            operation="指定大小压缩",
            config={"target_size_mb": target_size},
            description=f"压缩至 {target_size} MB"
        )
        
        self.app.log(f"✅ 已添加指定大小压缩任务")
        self.window.destroy()
