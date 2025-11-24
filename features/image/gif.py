"""
视频转GIF功能模块
"""
import customtkinter as ctk
from tkinter import filedialog
from CTkMessagebox import CTkMessagebox
import os

class VideoToGifFeature:
    """视频转GIF功能类"""
    
    def __init__(self, app):
        self.app = app
    
    def show_config_dialog(self):
        """显示配置对话框"""
        self.window = ctk.CTkToplevel(self.app)
        self.window.title("配置视频转GIF任务")
        self.window.geometry("600x450")
        
        # 居中显示
        self.window.update_idletasks()
        x = self.app.winfo_x() + (self.app.winfo_width() - 600) // 2
        y = self.app.winfo_y() + (self.app.winfo_height() - 450) // 2
        self.window.geometry(f"600x450+{x}+{y}")
        self.window.transient(self.app)
        self.window.grab_set()
        
        # 1. 文件选择
        ctk.CTkLabel(self.window, text="1. 选择视频文件", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=20, pady=(20, 5))
        
        file_frame = ctk.CTkFrame(self.window, fg_color="transparent")
        file_frame.pack(fill="x", padx=20)
        
        self.file_label = ctk.CTkLabel(file_frame, text="未选择文件", text_color="gray", anchor="w")
        self.file_label.pack(side="left", fill="x", expand=True)
        
        ctk.CTkButton(file_frame, text="浏览...", width=80, command=self.select_file).pack(side="right")
        
        # 2. 参数设置
        ctk.CTkLabel(self.window, text="2. GIF参数设置", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=20, pady=(20, 5))
        
        param_frame = ctk.CTkFrame(self.window, fg_color="transparent")
        param_frame.pack(fill="x", padx=20)
        
        # 帧率
        ctk.CTkLabel(param_frame, text="帧率 (FPS):").grid(row=0, column=0, padx=10, pady=10, sticky="w")
        self.fps_slider = ctk.CTkSlider(param_frame, from_=5, to=30, number_of_steps=25)
        self.fps_slider.set(15)
        self.fps_slider.grid(row=0, column=1, padx=10, pady=10, sticky="ew")
        self.fps_label = ctk.CTkLabel(param_frame, text="15 FPS")
        self.fps_label.grid(row=0, column=2, padx=10)
        
        self.fps_slider.configure(command=lambda v: self.fps_label.configure(text=f"{int(v)} FPS"))
        
        # 宽度
        ctk.CTkLabel(param_frame, text="宽度 (px):").grid(row=1, column=0, padx=10, pady=10, sticky="w")
        self.width_entry = ctk.CTkEntry(param_frame, width=100)
        self.width_entry.insert(0, "480")
        self.width_entry.grid(row=1, column=1, padx=10, pady=10, sticky="w")
        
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
            fps = int(self.fps_slider.get())
            width = int(self.width_entry.get())
            
            self.app.create_task_item(
                file_path=self.selected_file,
                operation="视频转GIF",
                config={"fps": fps, "width": width},
                description=f"GIF {width}px @ {fps}fps"
            )
            
            self.app.log(f"✅ 已添加视频转GIF任务")
            self.window.destroy()
        except ValueError:
            CTkMessagebox(master=self.window, title="错误", message="宽度必须是整数", icon="cancel")
