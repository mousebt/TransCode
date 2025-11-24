"""
音频转换功能模块
"""
import customtkinter as ctk
from tkinter import filedialog
from CTkMessagebox import CTkMessagebox
import os

class AudioConvertFeature:
    """音频转换功能类"""
    
    def __init__(self, app):
        self.app = app
    
    def show_config_dialog(self):
        """显示配置对话框"""
        self.window = ctk.CTkToplevel(self.app)
        self.window.title("配置音频转换任务")
        self.window.geometry("600x400")
        
        # 居中显示
        self.window.update_idletasks()
        x = self.app.winfo_x() + (self.app.winfo_width() - 600) // 2
        y = self.app.winfo_y() + (self.app.winfo_height() - 400) // 2
        self.window.geometry(f"600x400+{x}+{y}")
        self.window.transient(self.app)
        self.window.grab_set()
        
        # 1. 文件选择
        ctk.CTkLabel(self.window, text="1. 选择音频文件", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=20, pady=(20, 5))
        
        file_frame = ctk.CTkFrame(self.window, fg_color="transparent")
        file_frame.pack(fill="x", padx=20)
        
        self.file_label = ctk.CTkLabel(file_frame, text="未选择文件", text_color="gray", anchor="w")
        self.file_label.pack(side="left", fill="x", expand=True)
        
        ctk.CTkButton(file_frame, text="浏览...", width=80, command=self.select_file).pack(side="right")
        
        # 2. 格式选择
        ctk.CTkLabel(self.window, text="2. 选择输出格式", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=20, pady=(20, 5))
        
        self.format_var = ctk.StringVar(value="mp3")
        format_frame = ctk.CTkFrame(self.window, fg_color="transparent")
        format_frame.pack(fill="x", padx=20)
        
        formats = ["mp3", "aac", "flac", "wav", "m4a", "ogg"]
        for fmt in formats:
            ctk.CTkRadioButton(format_frame, text=fmt.upper(), variable=self.format_var, value=fmt).pack(side="left", padx=10)
            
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
            title="选择音频文件",
            filetypes=[("Audio files", "*.mp3 *.wav *.aac *.flac *.m4a *.ogg"), ("All files", "*.*")]
        )
        if file:
            self.selected_file = file
            self.file_label.configure(text=os.path.basename(file), text_color="white")

    def confirm(self):
        if not hasattr(self, 'selected_file'):
            CTkMessagebox(master=self.window, title="提示", message="请先选择文件！", icon="warning")
            return
            
        fmt = self.format_var.get()
        
        self.app.create_task_item(
            file_path=self.selected_file,
            operation="音频转换",
            config={"format": fmt},
            description=f"转换为 {fmt.upper()}"
        )
        
        self.app.log(f"✅ 已添加音频转换任务")
        self.window.destroy()
