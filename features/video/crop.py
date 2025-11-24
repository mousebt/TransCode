"""
视频裁剪功能模块
"""
import customtkinter as ctk
from tkinter import filedialog
from CTkMessagebox import CTkMessagebox
import os

class CropFeature:
    """视频裁剪功能类"""
    
    def __init__(self, app):
        self.app = app
    
    def show_config_dialog(self):
        """显示配置对话框"""
        config_window = ctk.CTkToplevel(self.app)
        config_window.title("配置视频裁剪任务")
        config_window.geometry("600x500")
        
        # 居中显示
        config_window.update_idletasks()
        x = self.app.winfo_x() + (self.app.winfo_width() - 600) // 2
        y = self.app.winfo_y() + (self.app.winfo_height() - 500) // 2
        config_window.geometry(f"600x500+{x}+{y}")
        config_window.transient(self.app)
        config_window.grab_set()
        
        # 文件选择
        ctk.CTkLabel(config_window, text="选择视频文件:", font=ctk.CTkFont(size=14, weight="bold")).pack(pady=(20, 5))
        
        file_frame = ctk.CTkFrame(config_window, fg_color="transparent")
        file_frame.pack(pady=5)
        
        file_label = ctk.CTkLabel(file_frame, text="未选择文件", width=300)
        file_label.pack(side="left", padx=5)
        
        selected_file = []
        
        def select_file():
            file = filedialog.askopenfilename(
                parent=config_window,
                title="选择视频文件",
                filetypes=[("Video files", "*.mp4 *.mkv *.avi *.mov *.flv *.wmv"), ("All files", "*.*")]
            )
            if file:
                selected_file.clear()
                selected_file.append(file)
                file_label.configure(text=os.path.basename(file))
        
        ctk.CTkButton(file_frame, text="浏览...", width=80, command=select_file).pack(side="left", padx=5)
        
        # 裁剪比例
        ctk.CTkLabel(config_window, text="裁剪比例:", font=ctk.CTkFont(size=14, weight="bold")).pack(pady=(20, 5))
        
        ratio_var = ctk.StringVar(value="16:9")
        ratio_frame = ctk.CTkFrame(config_window, fg_color="transparent")
        ratio_frame.pack(pady=5)
        
        ratios = ["16:9", "4:3", "1:1", "21:9", "自定义"]
        for ratio in ratios:
            ctk.CTkRadioButton(ratio_frame, text=ratio, variable=ratio_var, value=ratio).pack(side="left", padx=5)
        
        # 自定义尺寸
        custom_frame = ctk.CTkFrame(config_window, fg_color="transparent")
        custom_frame.pack(pady=10)
        
        ctk.CTkLabel(custom_frame, text="宽度:").pack(side="left", padx=5)
        width_entry = ctk.CTkEntry(custom_frame, width=80)
        width_entry.insert(0, "1920")
        width_entry.pack(side="left", padx=5)
        
        ctk.CTkLabel(custom_frame, text="高度:").pack(side="left", padx=5)
        height_entry = ctk.CTkEntry(custom_frame, width=80)
        height_entry.insert(0, "1080")
        height_entry.pack(side="left", padx=5)
        
        # 确认按钮
        def confirm():
            if not selected_file:
                CTkMessagebox(master=config_window, title="提示", message="请先选择文件！", icon="warning")
                return
            
            ratio = ratio_var.get()
            width = int(width_entry.get()) if width_entry.get().isdigit() else 1920
            height = int(height_entry.get()) if height_entry.get().isdigit() else 1080
            
            self.app.create_task_item(
                file_path=selected_file[0],
                operation="视频裁剪",
                config={"ratio": ratio, "width": width, "height": height},
                description=f"裁剪为{ratio}"
            )
            
            self.app.log(f"✅ 已添加视频裁剪任务")
            config_window.destroy()
        
        btn_frame = ctk.CTkFrame(config_window, fg_color="transparent")
        btn_frame.pack(side="bottom", pady=20)
        
        ctk.CTkButton(btn_frame, text="确定", width=120, fg_color="green", command=confirm).pack(side="left", padx=10)
        ctk.CTkButton(btn_frame, text="取消", width=120, fg_color="gray", command=config_window.destroy).pack(side="left", padx=10)
