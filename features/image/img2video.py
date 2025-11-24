"""
图片序列转视频功能模块
"""
import customtkinter as ctk
from tkinter import filedialog
from CTkMessagebox import CTkMessagebox
import os

class ImgToVideoFeature:
    """图片序列转视频功能类"""
    
    def __init__(self, app):
        self.app = app
    
    def show_config_dialog(self):
        """显示配置对话框"""
        self.window = ctk.CTkToplevel(self.app)
        self.window.title("配置图片转视频任务")
        self.window.geometry("600x450")
        
        # 居中显示
        self.window.update_idletasks()
        x = self.app.winfo_x() + (self.app.winfo_width() - 600) // 2
        y = self.app.winfo_y() + (self.app.winfo_height() - 450) // 2
        self.window.geometry(f"600x450+{x}+{y}")
        self.window.transient(self.app)
        self.window.grab_set()
        
        # 1. 文件夹选择
        ctk.CTkLabel(self.window, text="1. 选择图片所在文件夹", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=20, pady=(20, 5))
        
        dir_frame = ctk.CTkFrame(self.window, fg_color="transparent")
        dir_frame.pack(fill="x", padx=20)
        
        self.dir_label = ctk.CTkLabel(dir_frame, text="未选择文件夹", text_color="gray", anchor="w")
        self.dir_label.pack(side="left", fill="x", expand=True)
        
        ctk.CTkButton(dir_frame, text="浏览...", width=80, command=self.select_dir).pack(side="right")
        
        # 2. 参数设置
        ctk.CTkLabel(self.window, text="2. 视频参数", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=20, pady=(20, 5))
        
        param_frame = ctk.CTkFrame(self.window, fg_color="transparent")
        param_frame.pack(fill="x", padx=20)
        
        ctk.CTkLabel(param_frame, text="帧率 (FPS):").grid(row=0, column=0, padx=10, pady=10, sticky="w")
        self.fps_entry = ctk.CTkEntry(param_frame, width=80)
        self.fps_entry.insert(0, "30")
        self.fps_entry.grid(row=0, column=1, padx=10, pady=10, sticky="w")
        
        ctk.CTkLabel(param_frame, text="图片格式:").grid(row=1, column=0, padx=10, pady=10, sticky="w")
        self.ext_var = ctk.StringVar(value="jpg")
        ctk.CTkOptionMenu(param_frame, variable=self.ext_var, values=["jpg", "png", "bmp"]).grid(row=1, column=1, padx=10, pady=10, sticky="w")
        
        # 底部按钮
        btn_frame = ctk.CTkFrame(self.window, fg_color="transparent")
        btn_frame.pack(side="bottom", fill="x", pady=20, padx=20)
        
        ctk.CTkButton(btn_frame, text="确定添加", width=120, fg_color="#28a745", hover_color="#218838", command=self.confirm).pack(side="right", padx=10)
        ctk.CTkButton(btn_frame, text="取消", width=100, fg_color="#6c757d", hover_color="#5a6268", command=self.window.destroy).pack(side="right", padx=10)

    def select_dir(self):
        initial_dir = self.app.config.get("default_input_dir", "")
        path = filedialog.askdirectory(
            parent=self.window,
            initialdir=initial_dir,
            title="选择图片所在文件夹"
        )
        if path:
            self.selected_dir = path
            self.dir_label.configure(text=path, text_color="white")

    def confirm(self):
        if not hasattr(self, 'selected_dir'):
            CTkMessagebox(master=self.window, title="提示", message="请先选择文件夹！", icon="warning")
            return
            
        try:
            fps = int(self.fps_entry.get())
            ext = self.ext_var.get()
            
            # 这是一个特殊的任务，file_path 指向文件夹
            self.app.create_task_item(
                file_path=self.selected_dir,
                operation="图片序列转视频",
                config={"fps": fps, "ext": ext},
                description=f"图片转视频 ({ext}, {fps}fps)"
            )
            
            self.app.log(f"✅ 已添加图片转视频任务")
            self.window.destroy()
        except ValueError:
            CTkMessagebox(master=self.window, title="错误", message="帧率必须是整数", icon="cancel")
