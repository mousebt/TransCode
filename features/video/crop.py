"""
视频裁剪功能模块
"""
import customtkinter as ctk
from tkinter import filedialog
from CTkMessagebox import CTkMessagebox
import os
import subprocess
import json

class CropFeature:
    """视频裁剪功能类"""
    
    def __init__(self, app):
        self.app = app
        self.video_width = 0
        self.video_height = 0
        
    def get_video_resolution(self, file_path):
        """获取视频分辨率"""
        try:
            cmd = [
                'ffprobe',
                '-v', 'error',
                '-select_streams', 'v:0',
                '-show_entries', 'stream=width,height',
                '-of', 'json',
                file_path
            ]
            # Windows下隐藏控制台窗口
            startupinfo = None
            if os.name == 'nt':
                startupinfo = subprocess.STARTUPINFO()
                startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                
            result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, startupinfo=startupinfo)
            data = json.loads(result.stdout)
            if 'streams' in data and len(data['streams']) > 0:
                stream = data['streams'][0]
                return int(stream['width']), int(stream['height'])
            return 0, 0
        except Exception as e:
            print(f"Error getting resolution: {e}")
            return 0, 0
    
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
        
        file_label = ctk.CTkLabel(file_frame, text="未选择文件", width=200)
        file_label.pack(side="left", padx=5)
        
        res_label = ctk.CTkLabel(file_frame, text="", text_color="gray", width=100)
        res_label.pack(side="left", padx=5)
        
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
                
                # 获取并显示分辨率
                w, h = self.get_video_resolution(file)
                self.video_width = w
                self.video_height = h
                if w > 0 and h > 0:
                    res_label.configure(text=f"({w}x{h})")
        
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
        size_frame = ctk.CTkFrame(config_window, fg_color="transparent")
        size_frame.pack(pady=10)
        
        ctk.CTkLabel(size_frame, text="宽度:").grid(row=0, column=0, padx=5, pady=5)
        width_entry = ctk.CTkEntry(size_frame, width=80)
        width_entry.insert(0, "1920")
        width_entry.grid(row=0, column=1, padx=5, pady=5)
        
        ctk.CTkLabel(size_frame, text="高度:").grid(row=0, column=2, padx=5, pady=5)
        height_entry = ctk.CTkEntry(size_frame, width=80)
        height_entry.insert(0, "1080")
        height_entry.grid(row=0, column=3, padx=5, pady=5)
        
        # 坐标输入
        coord_frame = ctk.CTkFrame(config_window, fg_color="transparent")
        coord_frame.pack(pady=5)
        
        ctk.CTkLabel(coord_frame, text="X坐标:").grid(row=0, column=0, padx=5, pady=5)
        x_entry = ctk.CTkEntry(coord_frame, width=80)
        x_entry.insert(0, "0")
        x_entry.grid(row=0, column=1, padx=5, pady=5)
        
        ctk.CTkLabel(coord_frame, text="Y坐标:").grid(row=0, column=2, padx=5, pady=5)
        y_entry = ctk.CTkEntry(coord_frame, width=80)
        y_entry.insert(0, "0")
        y_entry.grid(row=0, column=3, padx=5, pady=5)
        
        # 自动计算宽度逻辑
        def update_width(*args):
            if ratio_var.get() == "自定义":
                return
            
            try:
                h_str = height_var.get()
                if not h_str: return
                h = int(h_str)
                
                ratio_str = ratio_var.get()
                w_ratio, h_ratio = map(int, ratio_str.split(':'))
                w = int(h * w_ratio / h_ratio)
                
                width_entry.configure(state="normal")
                width_entry.delete(0, "end")
                width_entry.insert(0, str(w))
                width_entry.configure(state="disabled")
            except:
                pass

        def on_ratio_change(*args):
            if ratio_var.get() == "自定义":
                width_entry.configure(state="normal")
            else:
                update_width()
                width_entry.configure(state="disabled")
        
        # 绑定事件
        height_var = ctk.StringVar(value="1080")
        height_entry.configure(textvariable=height_var)
        height_var.trace("w", update_width)
        ratio_var.trace("w", on_ratio_change)
        
        # 初始化状态
        on_ratio_change()
        
        # 确认按钮
        def confirm():
            if not selected_file:
                CTkMessagebox(master=config_window, title="提示", message="请先选择文件！", icon="warning")
                return
            
            ratio = ratio_var.get()
            
            # 获取宽高
            try:
                if ratio == "自定义":
                    width = int(width_entry.get())
                else:
                    # 如果不是自定义，宽度可能被禁用，直接重新计算或获取
                    # 这里为了保险，重新计算一下，或者临时启用获取
                    width_entry.configure(state="normal")
                    width = int(width_entry.get())
                    width_entry.configure(state="disabled")
                
                height = int(height_entry.get())
            except ValueError:
                CTkMessagebox(master=config_window, title="错误", message="宽高必须是整数！", icon="cancel")
                return

            # 获取坐标
            try:
                x_val = int(x_entry.get()) if x_entry.get() else 0
                y_val = int(y_entry.get()) if y_entry.get() else 0
            except ValueError:
                CTkMessagebox(master=config_window, title="错误", message="坐标必须是整数！", icon="cancel")
                return
            
            # 验证尺寸
            if self.video_width > 0 and self.video_height > 0:
                if width > self.video_width or height > self.video_height:
                    CTkMessagebox(master=config_window, title="错误", 
                                message=f"裁剪尺寸 ({width}x{height}) 不能大于原视频尺寸 ({self.video_width}x{self.video_height})！", 
                                icon="cancel")
                    return
                
                if x_val + width > self.video_width or y_val + height > self.video_height:
                    CTkMessagebox(master=config_window, title="错误", 
                                message=f"裁剪区域超出原视频范围！\n(X+Width={x_val+width}, Y+Height={y_val+height})\n原视频: {self.video_width}x{self.video_height}", 
                                icon="cancel")
                    return
            
            self.app.create_task_item(
                file_path=selected_file[0],
                operation="视频裁剪",
                config={
                    "ratio": ratio,
                    "width": width,
                    "height": height,
                    "x": x_val,
                    "y": y_val
                },
                description=f"裁剪为{width}x{height}"
            )
            
            self.app.log(f"✅ 已添加视频裁剪任务")
            config_window.destroy()
        
        btn_frame = ctk.CTkFrame(config_window, fg_color="transparent")
        btn_frame.pack(side="bottom", pady=20)
        
        ctk.CTkButton(btn_frame, text="确定", width=120, fg_color="green", command=confirm).pack(side="left", padx=10)
        ctk.CTkButton(btn_frame, text="取消", width=120, fg_color="gray", command=config_window.destroy).pack(side="left", padx=10)
