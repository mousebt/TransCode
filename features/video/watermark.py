"""
添加水印功能模块
"""
import customtkinter as ctk
from tkinter import filedialog
from CTkMessagebox import CTkMessagebox
import os

class WatermarkFeature:
    """添加水印功能类"""
    
    def __init__(self, app):
        self.app = app
    
    def show_config_dialog(self):
        """显示配置对话框"""
        config_window = ctk.CTkToplevel(self.app)
        config_window.title("配置添加水印任务")
        config_window.geometry("600x700")
        
        # 居中显示
        config_window.update_idletasks()
        x = self.app.winfo_x() + (self.app.winfo_width() - 600) // 2
        y = self.app.winfo_y() + (self.app.winfo_height() - 700) // 2
        config_window.geometry(f"600x700+{x}+{y}")
        config_window.transient(self.app)
        config_window.grab_set()
        
        # 视频文件选择
        ctk.CTkLabel(config_window, text="选择视频文件:", font=ctk.CTkFont(size=14, weight="bold")).pack(pady=(20, 5))
        
        video_frame = ctk.CTkFrame(config_window, fg_color="transparent")
        video_frame.pack(pady=5)
        
        video_label = ctk.CTkLabel(video_frame, text="未选择文件", width=300)
        video_label.pack(side="left", padx=5)
        
        selected_video = []
        
        def select_video():
            file = filedialog.askopenfilename(
                parent=config_window,
                title="选择视频文件",
                filetypes=[("Video files", "*.mp4 *.mkv *.avi *.mov *.flv *.wmv"), ("All files", "*.*")]
            )
            if file:
                selected_video.clear()
                selected_video.append(file)
                video_label.configure(text=os.path.basename(file))
        
        ctk.CTkButton(video_frame, text="浏览...", width=80, command=select_video).pack(side="left", padx=5)
        
        # 水印类型
        ctk.CTkLabel(config_window, text="水印类型:", font=ctk.CTkFont(size=14, weight="bold")).pack(pady=(20, 5))
        
        watermark_type = ctk.StringVar(value="image")
        type_frame = ctk.CTkFrame(config_window, fg_color="transparent")
        type_frame.pack(pady=5)
        
        ctk.CTkRadioButton(type_frame, text="图片水印", variable=watermark_type, value="image").pack(side="left", padx=10)
        ctk.CTkRadioButton(type_frame, text="文字水印", variable=watermark_type, value="text").pack(side="left", padx=10)
        
        # 图片水印选择
        image_frame = ctk.CTkFrame(config_window, fg_color="transparent")
        image_frame.pack(pady=5)
        
        ctk.CTkLabel(image_frame, text="水印图片:").pack(side="left", padx=5)
        image_label = ctk.CTkLabel(image_frame, text="未选择", width=200)
        image_label.pack(side="left", padx=5)
        
        selected_image = []
        
        def select_image():
            file = filedialog.askopenfilename(
                parent=config_window,
                title="选择水印图片",
                filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp"), ("All files", "*.*")]
            )
            if file:
                selected_image.clear()
                selected_image.append(file)
                image_label.configure(text=os.path.basename(file))
        
        ctk.CTkButton(image_frame, text="浏览...", width=80, command=select_image).pack(side="left", padx=5)
        
        # 文字水印
        text_frame = ctk.CTkFrame(config_window, fg_color="transparent")
        text_frame.pack(pady=5)
        
        ctk.CTkLabel(text_frame, text="水印文字:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        text_entry = ctk.CTkEntry(text_frame, width=200)
        text_entry.insert(0, "Copyright © 2025")
        text_entry.grid(row=0, column=1, padx=5, pady=5, sticky="w")
        
        # 字体设置
        ctk.CTkLabel(text_frame, text="字体:").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        font_var = ctk.StringVar(value="Microsoft YaHei")
        font_combo = ctk.CTkComboBox(text_frame, values=["Microsoft YaHei", "SimHei", "Arial", "Times New Roman"], variable=font_var, width=200)
        font_combo.grid(row=1, column=1, padx=5, pady=5, sticky="w")
        
        # 字号设置
        ctk.CTkLabel(text_frame, text="字号:").grid(row=2, column=0, padx=5, pady=5, sticky="e")
        size_var = ctk.StringVar(value="36")
        size_entry = ctk.CTkEntry(text_frame, textvariable=size_var, width=100)
        size_entry.grid(row=2, column=1, padx=5, pady=5, sticky="w")
        
        # 颜色设置
        ctk.CTkLabel(text_frame, text="颜色:").grid(row=3, column=0, padx=5, pady=5, sticky="e")
        color_var = ctk.StringVar(value="white")
        color_combo = ctk.CTkComboBox(text_frame, values=["white", "black", "red", "yellow", "blue", "green"], variable=color_var, width=100)
        color_combo.grid(row=3, column=1, padx=5, pady=5, sticky="w")
        
        # 位置选择
        ctk.CTkLabel(config_window, text="水印位置:", font=ctk.CTkFont(size=14, weight="bold")).pack(pady=(10, 5))
        
        position_var = ctk.StringVar(value="右下")
        position_frame = ctk.CTkFrame(config_window, fg_color="transparent")
        position_frame.pack(pady=5)
        
        positions = ["左上", "右上", "左下", "右下", "居中"]
        for pos in positions:
            ctk.CTkRadioButton(position_frame, text=pos, variable=position_var, value=pos).pack(side="left", padx=5)
        
        # 透明度
        opacity_frame = ctk.CTkFrame(config_window, fg_color="transparent")
        opacity_frame.pack(pady=10)
        
        ctk.CTkLabel(opacity_frame, text="透明度:").pack(side="left", padx=5)
        opacity_slider = ctk.CTkSlider(opacity_frame, from_=0, to=100, width=200)
        opacity_slider.set(80)
        opacity_slider.pack(side="left", padx=5)
        
        opacity_label = ctk.CTkLabel(opacity_frame, text="80%", width=50)
        opacity_label.pack(side="left", padx=5)
        
        def update_opacity(value):
            opacity_label.configure(text=f"{int(value)}%")
        
        opacity_slider.configure(command=update_opacity)
        
        # 确认按钮
        def confirm():
            if not selected_video:
                CTkMessagebox(master=config_window, title="提示", message="请先选择视频文件！", icon="warning")
                return
            
            wm_type = watermark_type.get()
            if wm_type == "image" and not selected_image:
                CTkMessagebox(master=config_window, title="提示", message="请选择水印图片！", icon="warning")
                return
            
            # 位置映射：中文 -> 英文
            position_map = {
                "左上": "tl",
                "右上": "tr",
                "左下": "bl",
                "右下": "br",
                "居中": "center"
            }
            
            config = {
                "type": wm_type,
                "position": position_map.get(position_var.get(), "br"),
                "opacity": int(opacity_slider.get()) / 100.0,  # 转换为 0-1
                "scale": 1.0
            }
            
            if wm_type == "image":
                config["watermark_path"] = selected_image[0]
                desc = f"图片水印-{position_var.get()}"
            else:
                config["text"] = text_entry.get()
                config["font"] = font_var.get()
                config["font_size"] = size_var.get()
                config["font_color"] = color_var.get()
                desc = f"文字水印-{position_var.get()}"
            
            self.app.create_task_item(
                file_path=selected_video[0],
                operation="添加水印",
                config=config,
                description=desc
            )
            
            self.app.log(f"✅ 已添加水印任务")
            config_window.destroy()
        
        btn_frame = ctk.CTkFrame(config_window, fg_color="transparent")
        btn_frame.pack(side="bottom", pady=20)
        
        ctk.CTkButton(btn_frame, text="确定", width=120, fg_color="green", command=confirm).pack(side="left", padx=10)
        ctk.CTkButton(btn_frame, text="取消", width=120, fg_color="gray", command=config_window.destroy).pack(side="left", padx=10)
