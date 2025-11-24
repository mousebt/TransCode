"""
视频功能模块
包含所有视频相关的任务配置界面
"""
import customtkinter as ctk
import os
from tkinter import filedialog
from CTkMessagebox import CTkMessagebox


class VideoFeatures:
    """视频功能类"""
    
    def __init__(self, parent_app):
        self.app = parent_app
        self.preset_manager = parent_app.preset_manager
    
    def add_transcode_task(self):
        """添加转码任务"""
        config_window = ctk.CTkToplevel(self.app)
        config_window.title("配置转码任务")
        config_window.geometry("600x500")
        
        # 居中显示
        config_window.update_idletasks()
        x = self.app.winfo_x() + (self.app.winfo_width() - 600) // 2
        y = self.app.winfo_y() + (self.app.winfo_height() - 500) // 2
        config_window.geometry(f"600x500+{x}+{y}")
        
        # 预设选择
        ctk.CTkLabel(config_window, text="预设方案:", font=ctk.CTkFont(size=14, weight="bold")).pack(pady=(20, 5))
        preset_var = ctk.StringVar(value="快速转码 (H.264)")
        preset_menu = ctk.CTkOptionMenu(
            config_window,
            variable=preset_var,
            values=self.preset_manager.get_preset_names(),
            width=400
        )
        preset_menu.pack(pady=5)
        
        # 文件选择
        ctk.CTkLabel(config_window, text="选择文件:", font=ctk.CTkFont(size=14, weight="bold")).pack(pady=(20, 5))
        
        file_frame = ctk.CTkFrame(config_window, fg_color="transparent")
        file_frame.pack(pady=5)
        
        file_label = ctk.CTkLabel(file_frame, text="未选择文件", width=300)
        file_label.pack(side="left", padx=5)
        
        selected_files = []
        
        def select_files():
            files = filedialog.askopenfilenames(
                parent=config_window,
                title="选择视频文件",
                filetypes=[("Video files", "*.mp4 *.mkv *.avi *.mov *.flv *.wmv"), ("All files", "*.*")]
            )
            if files:
                selected_files.clear()
                selected_files.extend(files)
                file_label.configure(text=f"已选择 {len(files)} 个文件")
        
        ctk.CTkButton(file_frame, text="浏览...", width=80, command=select_files).pack(side="left", padx=5)
        
        # 确认按钮
        def confirm():
            if not selected_files:
                CTkMessagebox(master=config_window, title="提示", message="请先选择文件！", icon="warning")
                return
            
            preset_name = preset_var.get()
            preset = self.preset_manager.get_preset(preset_name)
            
            for file_path in selected_files:
                self.app.create_task_item(
                    file_path=file_path,
                    operation="视频转码",
                    config=preset,
                    description=f"{preset_name}"
                )
            
            self.app.log(f"✅ 已添加 {len(selected_files)} 个转码任务")
            config_window.destroy()
        
        btn_frame = ctk.CTkFrame(config_window, fg_color="transparent")
        btn_frame.pack(side="bottom", pady=20)
        
        ctk.CTkButton(btn_frame, text="确定", width=120, fg_color="green", command=confirm).pack(side="left", padx=10)
        ctk.CTkButton(btn_frame, text="取消", width=120, fg_color="gray", command=config_window.destroy).pack(side="left", padx=10)
    
    def add_split_task(self):
        """添加分割任务"""
        config_window = ctk.CTkToplevel(self.app)
        config_window.title("配置视频分割任务")
        config_window.geometry("600x450")
        
        # 居中显示
        config_window.update_idletasks()
        x = self.app.winfo_x() + (self.app.winfo_width() - 600) // 2
        y = self.app.winfo_y() + (self.app.winfo_height() - 450) // 2
        config_window.geometry(f"600x450+{x}+{y}")
        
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
        
        # 分割方式
        ctk.CTkLabel(config_window, text="分割方式:", font=ctk.CTkFont(size=14, weight="bold")).pack(pady=(20, 5))
        
        split_mode = ctk.StringVar(value="duration")
        mode_frame = ctk.CTkFrame(config_window, fg_color="transparent")
        mode_frame.pack(pady=5)
        
        ctk.CTkRadioButton(mode_frame, text="按时长分割", variable=split_mode, value="duration").pack(side="left", padx=10)
        ctk.CTkRadioButton(mode_frame, text="按数量分割", variable=split_mode, value="count").pack(side="left", padx=10)
        
        # 参数输入
        param_frame = ctk.CTkFrame(config_window, fg_color="transparent")
        param_frame.pack(pady=10)
        
        ctk.CTkLabel(param_frame, text="每段时长(秒):").pack(side="left", padx=5)
        duration_entry = ctk.CTkEntry(param_frame, width=100)
        duration_entry.insert(0, "600")
        duration_entry.pack(side="left", padx=5)
        
        # 确认按钮
        def confirm():
            if not selected_file:
                CTkMessagebox(master=config_window, title="提示", message="请先选择文件！", icon="warning")
                return
            
            duration = int(duration_entry.get()) if duration_entry.get().isdigit() else 600
            
            self.app.create_task_item(
                file_path=selected_file[0],
                operation="视频分割",
                config={"duration": duration},
                description=f"每段{duration}秒"
            )
            
            self.app.log(f"✅ 已添加视频分割任务")
            config_window.destroy()
        
        btn_frame = ctk.CTkFrame(config_window, fg_color="transparent")
        btn_frame.pack(side="bottom", pady=20)
        
        ctk.CTkButton(btn_frame, text="确定", width=120, fg_color="green", command=confirm).pack(side="left", padx=10)
        ctk.CTkButton(btn_frame, text="取消", width=120, fg_color="gray", command=config_window.destroy).pack(side="left", padx=10)
    
    def add_merge_task(self):
        """添加合并任务"""
        config_window = ctk.CTkToplevel(self.app)
        config_window.title("配置视频合并任务")
        config_window.geometry("600x450")
        
        # 居中显示
        config_window.update_idletasks()
        x = self.app.winfo_x() + (self.app.winfo_width() - 600) // 2
        y = self.app.winfo_y() + (self.app.winfo_height() - 450) // 2
        config_window.geometry(f"600x450+{x}+{y}")
        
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
    
    def add_crop_task(self):
        """添加裁剪任务"""
        config_window = ctk.CTkToplevel(self.app)
        config_window.title("配置视频裁剪任务")
        config_window.geometry("600x500")
        
        # 居中显示
        config_window.update_idletasks()
        x = self.app.winfo_x() + (self.app.winfo_width() - 600) // 2
        y = self.app.winfo_y() + (self.app.winfo_height() - 500) // 2
        config_window.geometry(f"600x500+{x}+{y}")
        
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
    
    def add_rotate_task(self):
        """添加旋转任务"""
        config_window = ctk.CTkToplevel(self.app)
        config_window.title("配置视频旋转任务")
        config_window.geometry("600x450")
        
        # 居中显示
        config_window.update_idletasks()
        x = self.app.winfo_x() + (self.app.winfo_width() - 600) // 2
        y = self.app.winfo_y() + (self.app.winfo_height() - 450) // 2
        config_window.geometry(f"600x450+{x}+{y}")
        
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
                config={"rotate": rotate_type},
                description=rotate_names.get(rotate_type, rotate_type)
            )
            
            self.app.log(f"✅ 已添加视频旋转任务")
            config_window.destroy()
        
        btn_frame = ctk.CTkFrame(config_window, fg_color="transparent")
        btn_frame.pack(side="bottom", pady=20)
        
        ctk.CTkButton(btn_frame, text="确定", width=120, fg_color="green", command=confirm).pack(side="left", padx=10)
        ctk.CTkButton(btn_frame, text="取消", width=120, fg_color="gray", command=config_window.destroy).pack(side="left", padx=10)
    
    def add_watermark_task(self):
        """添加水印任务"""
        config_window = ctk.CTkToplevel(self.app)
        config_window.title("配置添加水印任务")
        config_window.geometry("600x550")
        
        # 居中显示
        config_window.update_idletasks()
        x = self.app.winfo_x() + (self.app.winfo_width() - 600) // 2
        y = self.app.winfo_y() + (self.app.winfo_height() - 550) // 2
        config_window.geometry(f"600x550+{x}+{y}")
        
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
        
        ctk.CTkLabel(text_frame, text="水印文字:").pack(side="left", padx=5)
        text_entry = ctk.CTkEntry(text_frame, width=300)
        text_entry.insert(0, "Copyright © 2025")
        text_entry.pack(side="left", padx=5)
        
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
            
            config = {
                "type": wm_type,
                "position": position_var.get(),
                "opacity": int(opacity_slider.get())
            }
            
            if wm_type == "image":
                config["image"] = selected_image[0]
                desc = f"图片水印-{position_var.get()}"
            else:
                config["text"] = text_entry.get()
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
