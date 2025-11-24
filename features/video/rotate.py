"""
视频旋转功能模块
"""
import customtkinter as ctk
from tkinter import filedialog
from CTkMessagebox import CTkMessagebox
import os

class RotateFeature:
    """视频旋转功能类"""
    
    def __init__(self, app):
        self.app = app
    
    def show_config_dialog(self):
        """显示配置对话框"""
        config_window = ctk.CTkToplevel(self.app)
        config_window.title("配置视频旋转任务")
        config_window.geometry("600x450")
        
        # 居中显示
        config_window.update_idletasks()
        x = self.app.winfo_x() + (self.app.winfo_width() - 600) // 2
        y = self.app.winfo_y() + (self.app.winfo_height() - 450) // 2
        config_window.geometry(f"600x450+{x}+{y}")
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
        
        # 旋转选项
        ctk.CTkLabel(config_window, text="旋转方式:", font=ctk.CTkFont(size=14, weight="bold")).pack(pady=(20, 5))
        
        rotate_var = ctk.StringVar(value="90")
        rotate_frame = ctk.CTkFrame(config_window, fg_color="transparent")
        rotate_frame.pack(pady=5)
        
        options = [
            ("顺时针90°", "90"),
            ("180°", "180"),
            ("逆时针90°", "270"),
            ("水平翻转", "hflip"),
            ("垂直翻转", "vflip")
        ]
        
        for text, value in options:
            ctk.CTkRadioButton(rotate_frame, text=text, variable=rotate_var, value=value).pack(anchor="w", padx=20, pady=5)
        
        # 确认按钮
        def confirm():
            if not selected_file:
                CTkMessagebox(master=config_window, title="提示", message="请先选择文件！", icon="warning")
                return
            
            rotate_type = rotate_var.get()
            
            # 值映射：UI值 -> Transcoder值
            mode_mapping = {
                "90": "90_cw",
                "270": "90_ccw",
                "180": "180",
                "hflip": "hflip",
                "vflip": "vflip"
            }
            
            rotate_names = {
                "90": "顺时针90°",
                "180": "180°",
                "270": "逆时针90°",
                "hflip": "水平翻转",
                "vflip": "垂直翻转"
            }
            
            self.app.create_task_item(
                file_path=selected_file[0],
                operation="视频旋转",
                config={"mode": mode_mapping.get(rotate_type, rotate_type)},  # 使用映射后的值
                description=rotate_names.get(rotate_type, rotate_type)
            )
            
            self.app.log(f"✅ 已添加视频旋转任务")
            config_window.destroy()
        
        btn_frame = ctk.CTkFrame(config_window, fg_color="transparent")
        btn_frame.pack(side="bottom", pady=20)
        
        ctk.CTkButton(btn_frame, text="确定", width=120, fg_color="green", command=confirm).pack(side="left", padx=10)
        ctk.CTkButton(btn_frame, text="取消", width=120, fg_color="gray", command=config_window.destroy).pack(side="left", padx=10)
