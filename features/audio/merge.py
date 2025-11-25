"""
音频合并功能模块
"""
import customtkinter as ctk
from tkinter import filedialog
from CTkMessagebox import CTkMessagebox
import os

class AudioMergeFeature:
    """音频合并功能类"""
    
    def __init__(self, app):
        self.app = app
    
    def show_config_dialog(self):
        """显示配置对话框"""
        self.window = ctk.CTkToplevel(self.app)
        self.window.title("配置音频合并任务")
        self.window.geometry("600x450")
        
        # 居中显示
        self.window.update_idletasks()
        x = self.app.winfo_x() + (self.app.winfo_width() - 600) // 2
        y = self.app.winfo_y() + (self.app.winfo_height() - 450) // 2
        self.window.geometry(f"600x450+{x}+{y}")
        self.window.transient(self.app)
        self.window.grab_set()
        
        # 1. 视频文件
        ctk.CTkLabel(self.window, text="1. 选择视频文件", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=20, pady=(20, 5))
        
        video_frame = ctk.CTkFrame(self.window, fg_color="transparent")
        video_frame.pack(fill="x", padx=20)
        
        self.video_label = ctk.CTkLabel(video_frame, text="未选择文件", text_color="gray", anchor="w", wraplength=400, justify="left")
        self.video_label.pack(side="left", fill="x", expand=True)
        
        ctk.CTkButton(video_frame, text="浏览...", width=80, command=self.select_video).pack(side="right")
        
        # 2. 音频文件
        ctk.CTkLabel(self.window, text="2. 选择音频文件 (将替换原音频)", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=20, pady=(20, 5))
        
        audio_frame = ctk.CTkFrame(self.window, fg_color="transparent")
        audio_frame.pack(fill="x", padx=20)
        
        self.audio_label = ctk.CTkLabel(audio_frame, text="未选择文件", text_color="gray", anchor="w", wraplength=400, justify="left")
        self.audio_label.pack(side="left", fill="x", expand=True)
        
        ctk.CTkButton(audio_frame, text="浏览...", width=80, command=self.select_audio).pack(side="right")
        
        # 底部按钮
        btn_frame = ctk.CTkFrame(self.window, fg_color="transparent")
        btn_frame.pack(side="bottom", fill="x", pady=20, padx=20)
        
        ctk.CTkButton(btn_frame, text="确定添加", width=120, fg_color="#28a745", hover_color="#218838", command=self.confirm).pack(side="right", padx=10)
        ctk.CTkButton(btn_frame, text="取消", width=100, fg_color="#6c757d", hover_color="#5a6268", command=self.window.destroy).pack(side="right", padx=10)

    def select_video(self):
        initial_dir = self.app.config.get("default_input_dir", "")
        file = filedialog.askopenfilename(
            parent=self.window,
            initialdir=initial_dir,
            title="选择视频文件",
            filetypes=[("Video files", "*.mp4 *.mkv *.avi *.mov *.flv *.wmv"), ("All files", "*.*")]
        )
        if file:
            self.selected_video = file
            self.video_label.configure(text=os.path.basename(file), text_color="#333333")

    def select_audio(self):
        initial_dir = self.app.config.get("default_input_dir", "")
        file = filedialog.askopenfilename(
            parent=self.window,
            initialdir=initial_dir,
            title="选择音频文件",
            filetypes=[("Audio files", "*.mp3 *.wav *.aac *.flac *.m4a"), ("All files", "*.*")]
        )
        if file:
            self.selected_audio = file
            self.audio_label.configure(text=os.path.basename(file), text_color="#333333")

    def confirm(self):
        if not hasattr(self, 'selected_video') or not hasattr(self, 'selected_audio'):
            CTkMessagebox(master=self.window, title="提示", message="请选择视频和音频文件！", icon="warning")
            return
            
        self.app.create_task_item(
            file_path=self.selected_video,
            operation="音频合并",
            config={"audio_path": self.selected_audio},
            description=f"替换音频: {os.path.basename(self.selected_audio)}"
        )
        
        self.app.log(f"✅ 已添加音频合并任务")
        self.window.destroy()
