"""
视频合并功能模块
"""
import customtkinter as ctk
from tkinter import filedialog
from CTkMessagebox import CTkMessagebox
import os

class MergeFeature:
    """视频合并功能类"""
    
    def __init__(self, app):
        self.app = app
    
    def show_config_dialog(self):
        """显示配置对话框"""
        config_window = ctk.CTkToplevel(self.app)
        config_window.title("配置视频合并任务")
        config_window.geometry("600x450")
        
        # 居中显示
        config_window.update_idletasks()
        x = self.app.winfo_x() + (self.app.winfo_width() - 600) // 2
        y = self.app.winfo_y() + (self.app.winfo_height() - 450) // 2
        config_window.geometry(f"600x450+{x}+{y}")
        config_window.transient(self.app)
        config_window.grab_set()
        
        # 文件选择
        ctk.CTkLabel(config_window, text="选择要合并的视频文件:", font=ctk.CTkFont(size=14, weight="bold")).pack(pady=(20, 5))
        ctk.CTkLabel(config_window, text="(按住Ctrl可多选，文件将按选择顺序合并)", font=ctk.CTkFont(size=11), text_color="gray").pack(pady=5)
        
        file_frame = ctk.CTkFrame(config_window, fg_color="transparent")
        file_frame.pack(pady=5)
        
        file_label = ctk.CTkLabel(file_frame, text="未选择文件", width=300)
        file_label.pack(side="left", padx=5)
        
        selected_files = []
        
        def select_files():
            files = filedialog.askopenfilenames(
                parent=config_window,
                title="选择要合并的视频文件",
                filetypes=[("Video files", "*.mp4 *.mkv *.avi *.mov *.flv *.wmv"), ("All files", "*.*")]
            )
            if files:
                selected_files.clear()
                selected_files.extend(files)
                file_label.configure(text=f"已选择 {len(files)} 个文件")
        
        ctk.CTkButton(file_frame, text="浏览...", width=80, command=select_files).pack(side="left", padx=5)
        
        # 合并选项
        ctk.CTkLabel(config_window, text="合并选项:", font=ctk.CTkFont(size=14, weight="bold")).pack(pady=(20, 5))
        
        reencode_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(config_window, text="重新编码（慢但兼容性好）", variable=reencode_var).pack(pady=5)
        
        # 确认按钮
        def confirm():
            if not selected_files or len(selected_files) < 2:
                CTkMessagebox(master=config_window, title="提示", message="请至少选择2个文件！", icon="warning")
                return
            
            self.app.create_task_item(
                file_path=selected_files[0],
                operation="视频合并",
                config={"files": selected_files, "reencode": reencode_var.get()},
                description=f"合并{len(selected_files)}个文件"
            )
            
            self.app.log(f"✅ 已添加视频合并任务（{len(selected_files)}个文件）")
            config_window.destroy()
        
        btn_frame = ctk.CTkFrame(config_window, fg_color="transparent")
        btn_frame.pack(side="bottom", pady=20)
        
        ctk.CTkButton(btn_frame, text="确定", width=120, fg_color="green", command=confirm).pack(side="left", padx=10)
        ctk.CTkButton(btn_frame, text="取消", width=120, fg_color="gray", command=config_window.destroy).pack(side="left", padx=10)
