"""
嵌入字幕功能模块
"""
import customtkinter as ctk
from tkinter import filedialog
from CTkMessagebox import CTkMessagebox
import os

class SubtitleEmbedFeature:
    """嵌入字幕功能类"""
    
    def __init__(self, app):
        self.app = app
    
    def show_config_dialog(self):
        """显示配置对话框"""
        self.window = ctk.CTkToplevel(self.app)
        self.window.title("配置嵌入字幕任务")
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
        
        # 2. 字幕文件
        ctk.CTkLabel(self.window, text="2. 选择字幕文件 (.srt, .ass)", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=20, pady=(20, 5))
        
        sub_frame = ctk.CTkFrame(self.window, fg_color="transparent")
        sub_frame.pack(fill="x", padx=20)
        
        self.sub_label = ctk.CTkLabel(sub_frame, text="未选择文件", text_color="gray", anchor="w", wraplength=400, justify="left")
        self.sub_label.pack(side="left", fill="x", expand=True)
        
        ctk.CTkButton(sub_frame, text="浏览...", width=80, command=self.select_subtitle).pack(side="right")
        
        # 3. 嵌入模式
        ctk.CTkLabel(self.window, text="3. 嵌入模式", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=20, pady=(20, 5))
        
        self.mode_var = ctk.StringVar(value="burn")
        mode_frame = ctk.CTkFrame(self.window, fg_color="transparent")
        mode_frame.pack(fill="x", padx=20)
        
        ctk.CTkRadioButton(mode_frame, text="硬字幕 (烧录到画面)", variable=self.mode_var, value="burn", command=self.update_position_visibility).pack(side="left", padx=10)
        ctk.CTkRadioButton(mode_frame, text="软字幕 (封装到容器)", variable=self.mode_var, value="soft", command=self.update_position_visibility).pack(side="left", padx=10)
        
        # 4. 字幕位置 (仅硬字幕有效)
        self.pos_frame = ctk.CTkFrame(self.window, fg_color="transparent")
        self.pos_frame.pack(fill="x", padx=20, pady=(10, 0))
        
        ctk.CTkLabel(self.pos_frame, text="4. 字幕位置 (硬字幕)", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", pady=(10, 5))
        
        self.pos_var = ctk.StringVar(value="bottom")
        pos_opts = ctk.CTkFrame(self.pos_frame, fg_color="transparent")
        pos_opts.pack(fill="x")
        
        ctk.CTkRadioButton(pos_opts, text="底部居中", variable=self.pos_var, value="bottom").pack(side="left", padx=10)
        ctk.CTkRadioButton(pos_opts, text="顶部居中", variable=self.pos_var, value="top").pack(side="left", padx=10)
        ctk.CTkRadioButton(pos_opts, text="画面中心", variable=self.pos_var, value="center").pack(side="left", padx=10)
        
        # 垂直边距
        margin_frame = ctk.CTkFrame(self.pos_frame, fg_color="transparent")
        margin_frame.pack(fill="x", pady=5)
        ctk.CTkLabel(margin_frame, text="垂直边距 (像素):").pack(side="left", padx=(10, 5))
        self.margin_entry = ctk.CTkEntry(margin_frame, width=60)
        self.margin_entry.insert(0, "20")
        self.margin_entry.pack(side="left")
        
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

    def select_subtitle(self):
        initial_dir = self.app.config.get("default_input_dir", "")
        file = filedialog.askopenfilename(
            parent=self.window,
            initialdir=initial_dir,
            title="选择字幕文件",
            filetypes=[("Subtitle files", "*.srt *.ass *.vtt"), ("All files", "*.*")]
        )
        if file:
            self.selected_subtitle = file
            self.sub_label.configure(text=os.path.basename(file), text_color="#333333")

    def update_position_visibility(self):
        if self.mode_var.get() == "burn":
            self.pos_frame.pack(fill="x", padx=20, pady=(10, 0))
        else:
            self.pos_frame.pack_forget()

    def confirm(self):
        if not hasattr(self, 'selected_video') or not hasattr(self, 'selected_subtitle'):
            CTkMessagebox(master=self.window, title="提示", message="请选择视频和字幕文件！", icon="warning")
            return
            
        mode = self.mode_var.get()
        position = self.pos_var.get()
        try:
            margin = int(self.margin_entry.get())
        except:
            margin = 20
            
        config = {
            "subtitle_path": self.selected_subtitle,
            "mode": mode
        }
        
        if mode == "burn":
            config["position"] = position
            config["margin_v"] = margin
        
        self.app.create_task_item(
            file_path=self.selected_video,
            operation="嵌入字幕",
            config=config,
            description=f"嵌入字幕 ({'硬' if mode == 'burn' else '软'}, {position if mode == 'burn' else 'N/A'})"
        )
        
        self.app.log(f"✅ 已添加嵌入字幕任务")
        self.window.destroy()
