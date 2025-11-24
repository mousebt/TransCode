"""
视频截图功能模块
"""
import customtkinter as ctk
from tkinter import filedialog
from CTkMessagebox import CTkMessagebox
import os

class VideoSnapshotFeature:
    """视频截图功能类"""
    
    def __init__(self, app):
        self.app = app
    
    def show_config_dialog(self):
        """显示配置对话框"""
        self.window = ctk.CTkToplevel(self.app)
        self.window.title("配置视频截图任务")
        self.window.geometry("600x400")
        
        # 居中显示
        self.window.update_idletasks()
        x = self.app.winfo_x() + (self.app.winfo_width() - 600) // 2
        y = self.app.winfo_y() + (self.app.winfo_height() - 400) // 2
        self.window.geometry(f"600x400+{x}+{y}")
        self.window.transient(self.app)
        self.window.grab_set()
        
        # 1. 文件选择
        ctk.CTkLabel(self.window, text="1. 选择视频文件", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=20, pady=(20, 5))
        
        file_frame = ctk.CTkFrame(self.window, fg_color="transparent")
        file_frame.pack(fill="x", padx=20)
        
        self.file_label = ctk.CTkLabel(file_frame, text="未选择文件", text_color="gray", anchor="w")
        self.file_label.pack(side="left", fill="x", expand=True)
        
        ctk.CTkButton(file_frame, text="浏览...", width=80, command=self.select_file).pack(side="right")
        
        # 2. 截图时间点
        ctk.CTkLabel(self.window, text="2. 截图时间点 (秒)", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=20, pady=(20, 5))
        
        time_frame = ctk.CTkFrame(self.window, fg_color="transparent")
        time_frame.pack(fill="x", padx=20)
        
        self.time_entry = ctk.CTkEntry(time_frame, width=100)
        self.time_entry.insert(0, "0")
        self.time_entry.pack(side="left", padx=5)
        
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
            CTkMessagebox(master=self.window, title="提示", message="请先选择文件！", icon="warning")
            return
            
        try:
            time_pos = float(self.time_entry.get())
            
            self.app.create_task_item(
                file_path=self.selected_file,
                operation="视频截图",
                config={"time": time_pos},
                description=f"截图 @ {time_pos}s"
            )
            
            self.app.log(f"✅ 已添加视频截图任务")
            self.window.destroy()
        except ValueError:
            CTkMessagebox(master=self.window, title="错误", message="时间格式不正确", icon="cancel")
