import customtkinter as ctk
import os
import sys
import threading
import asyncio
from tkinter import filedialog
from core.transcoder import Transcoder
from core.preset_manager import PresetManager
from core.batch_processor import BatchProcessor, BatchTask, TaskStatus
import datetime
import cv2
from PIL import Image, ImageTk
from CTkMessagebox import CTkMessagebox
from languages import TRANSLATIONS
import json

# Set theme
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Window setup
        # Load Config
        self.load_config()
        
        # Window setup
        self.title(self.tr("app_title"))
        # Set initial geometry, will be centered after window is created
        self.geometry("1100x900")
        
        
        # Initialize core
        self.transcoder = Transcoder()
        self.preset_manager = PresetManager()
        self.batch_processor = BatchProcessor(self.transcoder)
        
        self.current_file_path = None
        self.video_info = None
        self.output_dir = "E:\\OUTPUT"
        if not os.path.exists(self.output_dir):
            try:
                os.makedirs(self.output_dir)
            except:
                self.output_dir = os.getcwd()
        
        # Preview & Split variables
        self.cap = None
        self.playing = False
        self.preview_thread = None
        self.split_points = []
        self.total_duration = 0
        self.current_frame_pos = 0
        
        # Merge videos list
        self.merge_video_list = []
        
        # Grid layout (2 columns)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- Sidebar ---
        self.sidebar_frame = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(7, weight=1)

        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="NVENC\nTranscoder", font=ctk.CTkFont(size=24, weight="bold"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))

        self.sidebar_btn_transcode = ctk.CTkButton(self.sidebar_frame, text=self.tr("sidebar_transcode"), command=lambda: self.show_frame("transcode"))
        self.sidebar_btn_transcode.grid(row=1, column=0, padx=20, pady=10)
        
        self.sidebar_btn_split = ctk.CTkButton(self.sidebar_frame, text=self.tr("sidebar_split"), command=lambda: self.show_frame("split"))
        self.sidebar_btn_split.grid(row=2, column=0, padx=20, pady=10)
        
        self.sidebar_btn_audio = ctk.CTkButton(self.sidebar_frame, text=self.tr("sidebar_audio"), command=lambda: self.show_frame("audio"))
        self.sidebar_btn_audio.grid(row=3, column=0, padx=20, pady=10)
        
        self.sidebar_btn_subtitle = ctk.CTkButton(self.sidebar_frame, text=self.tr("sidebar_subtitle"), command=lambda: self.show_frame("subtitle"))
        self.sidebar_btn_subtitle.grid(row=4, column=0, padx=20, pady=10)

        self.sidebar_btn_gif = ctk.CTkButton(self.sidebar_frame, text=self.tr("sidebar_gif"), command=lambda: self.show_frame("gif"))
        self.sidebar_btn_gif.grid(row=5, column=0, padx=20, pady=10)

        self.sidebar_btn_merge = ctk.CTkButton(self.sidebar_frame, text=self.tr("sidebar_merge"), command=lambda: self.show_frame("merge"))
        self.sidebar_btn_merge.grid(row=6, column=0, padx=20, pady=10)
        
        self.sidebar_btn_settings = ctk.CTkButton(self.sidebar_frame, text=self.tr("sidebar_settings"), fg_color="#555555", command=lambda: self.show_frame("settings"))
        self.sidebar_btn_settings.grid(row=7, column=0, padx=20, pady=(10, 20), sticky="s")

        # --- Main Content Area ---
        self.main_frame = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.main_frame.grid(row=0, column=1, sticky="nsew")
        self.main_frame.grid_rowconfigure(1, weight=1) # Content expands
        self.main_frame.grid_columnconfigure(0, weight=1)

        # File Selection Header (Always visible)
        self.header_frame = ctk.CTkFrame(self.main_frame, height=100)
        self.header_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=20)
        self.header_frame.grid_columnconfigure(1, weight=1)

        # Row 0: Input File
        self.btn_select_file = ctk.CTkButton(self.header_frame, text=self.tr("btn_select_file"), width=150, command=self.select_file)
        self.btn_select_file.grid(row=0, column=0, padx=20, pady=(20, 10))

        self.lbl_file_info = ctk.CTkLabel(self.header_frame, text=self.tr("lbl_no_file"), font=ctk.CTkFont(size=14))
        self.lbl_file_info.grid(row=0, column=1, padx=20, pady=(20, 10), sticky="w")



        # Content Frames Container
        self.content_container = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.content_container.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 20))
        self.content_container.grid_columnconfigure(0, weight=1)
        self.content_container.grid_rowconfigure(0, weight=1)

        # --- Log Console (Bottom) ---
        self.log_frame = ctk.CTkFrame(self.main_frame, height=120)
        self.log_frame.grid(row=2, column=0, sticky="ew", padx=20, pady=(0, 20))
        self.log_frame.grid_columnconfigure(0, weight=1)
        
        self.log_textbox = ctk.CTkTextbox(self.log_frame, height=120, font=ctk.CTkFont(family="Consolas", size=11))
        self.log_textbox.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        self.log_textbox.insert("0.0", "🚀 NVENC Transcoder Pro Ready...\n")
        self.log_textbox.configure(state="disabled")

        # Initialize Frames
        self.frames = {}
        self.create_transcode_frame()
        self.create_split_frame()
        self.create_audio_frame()
        self.create_subtitle_frame()
        self.create_gif_frame()
        self.create_gif_frame()
        self.create_merge_frame()
        self.create_settings_frame()
        
        self.show_frame("transcode")
        
        # Center window after all widgets are created
        self.update_idletasks()  # Ensure window is fully rendered
        self.center_window(1100, 900)

    def load_config(self):
        try:
            with open("config.json", "r", encoding="utf-8") as f:
                config = json.load(f)
                self.lang = config.get("language", "en")
                theme = config.get("theme", "Dark")
                self.output_dir = config.get("output_dir", "E:\\OUTPUT")
                ctk.set_appearance_mode(theme)
        except:
            self.lang = "en"
            ctk.set_appearance_mode("Dark")
            self.output_dir = "E:\\OUTPUT"

    def tr(self, key):
        return TRANSLATIONS.get(self.lang, TRANSLATIONS["en"]).get(key, key)

    def log(self, message):
        self.log_textbox.configure(state="normal")
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        self.log_textbox.insert("end", f"[{timestamp}] {message}\n")
        self.log_textbox.see("end")
        self.log_textbox.configure(state="disabled")
        # Also print to terminal for debugging
        print(message)

    def center_window(self, width, height):
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        self.geometry(f"{width}x{height}+{x}+{y}")

    def select_file(self):
        file_path = filedialog.askopenfilename(
            parent=self,
            title="Select Video File",
            filetypes=[("Video files", "*.mp4 *.mkv *.avi *.mov *.flv *.wmv"), ("All files", "*.*")]
        )
        if file_path:
            self.current_file_path = file_path
            self.lbl_file_info.configure(text=f"📄 {os.path.basename(file_path)}")
            self.log(f"Selected file: {file_path}")
            
            # Get video info in background
            threading.Thread(target=self.get_video_info, args=(file_path,), daemon=True).start()

    def select_output_dir(self):
        dir_path = filedialog.askdirectory(parent=self, title="Select Output Directory")
        if dir_path:
            self.output_dir = dir_path
            self.lbl_output_dir.configure(text=self.output_dir)
            self.log(f"Output directory set to: {self.output_dir}")

    def get_video_info(self, file_path):
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        info = loop.run_until_complete(self.transcoder.get_video_info(file_path))
        
        self.video_info = info
        info_text = f"📄 {os.path.basename(file_path)} | ⏱️ {info.get('duration', 'N/A')}s | 📺 {info.get('width')}x{info.get('height')} | 📦 {info.get('codec')} | 📊 {info.get('bitrate_kbps')} kbps"
        self.lbl_file_info.configure(text=info_text)
        self.log(f"Video Info: {info}")
        
        # Update split preview if active
        if self.frames.get("split") and self.frames["split"].winfo_viewable():
            self.load_video_preview()
            
        loop.close()

    def show_frame(self, name):
        # Hide all frames
        for frame in self.frames.values():
            frame.grid_forget()
        
        # Show selected frame
        if name in self.frames:
            self.frames[name].grid(row=0, column=0, sticky="nsew")
            
            # Special handling for split frame preview
            if name == "split":
                self.load_video_preview()
        
        # Toggle Single File Header Visibility
        if name in ["merge", "settings", "audio"]:
            self.btn_select_file.grid_remove()
            self.lbl_file_info.grid_remove()
        else:
            self.btn_select_file.grid()
            self.lbl_file_info.grid()

    def load_video_preview(self):
        if not self.current_file_path: return
        
        if self.cap:
            self.cap.release()
            
        self.cap = cv2.VideoCapture(self.current_file_path)
        self.total_duration = self.video_info.get('duration', 0)
        
        # Show first frame
        ret, frame = self.cap.read()
        if ret:
            self.display_frame(frame)
            
        self.draw_timeline()

    def display_frame(self, frame):
        # Resize to fit 640x360
        h, w = frame.shape[:2]
        ratio = min(640/w, 360/h)
        new_w, new_h = int(w*ratio), int(h*ratio)
        
        frame = cv2.resize(frame, (new_w, new_h))
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img = Image.fromarray(frame)
        imgtk = ImageTk.PhotoImage(image=img)
        
        self.preview_label.configure(image=imgtk, text="")
        self.preview_label.image = imgtk # Keep reference

    def toggle_play(self):
        if not self.cap: return
        
        if self.playing:
            self.playing = False
            self.btn_play.configure(text="▶ Play")
        else:
            self.playing = True
            self.btn_play.configure(text="⏸ Pause")
            threading.Thread(target=self.play_loop, daemon=True).start()

    def play_loop(self):
        while self.playing and self.cap.isOpened():
            ret, frame = self.cap.read()
            if not ret:
                self.playing = False
                self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                break
                
            self.after(0, self.display_frame, frame)
            
            # Update progress bar position
            pos = self.cap.get(cv2.CAP_PROP_POS_MSEC) / 1000
            self.after(0, self.update_timeline_cursor, pos)
            
            # Simple sync (assuming 30fps)
            import time
            time.sleep(1/30)
            
        self.after(0, lambda: self.btn_play.configure(text="▶ Play"))

    def on_timeline_click(self, event):
        if not self.total_duration: return
        
        width = self.timeline_canvas.winfo_width()
        click_pos = event.x
        time_pos = (click_pos / width) * self.total_duration
        
        # Logic: Start1 -> End1 -> Start2 -> End2 ...
        # Check if valid (must be after last point)
        if self.split_points and time_pos <= self.split_points[-1]:
            self.log(f"❌ Invalid point: Must be after {self.split_points[-1]:.2f}s")
            return
            
        if len(self.split_points) >= 8: # 4 parts * 2
            self.log("❌ Max 4 parts allowed")
            return
            
        self.split_points.append(time_pos)
        self.draw_timeline()
        self.update_split_instr()
        
        # Seek video to this point
        if self.cap:
            self.cap.set(cv2.CAP_PROP_POS_MSEC, time_pos * 1000)
            ret, frame = self.cap.read()
            if ret:
                self.display_frame(frame)

    def reset_splits(self):
        self.split_points = []
        self.draw_timeline()
        self.update_split_instr()

    def update_split_instr(self):
        count = len(self.split_points)
        part = (count // 2) + 1
        is_start = (count % 2) == 0
        
        if count >= 8:
            self.lbl_split_instr.configure(text="Max parts reached")
        else:
            action = "Start" if is_start else "End"
            self.lbl_split_instr.configure(text=f"Click timeline to set Part {part} {action}")

    def draw_timeline(self):
        self.timeline_canvas.delete("all")
        width = self.timeline_canvas.winfo_width()
        height = self.timeline_canvas.winfo_height()
        
        # Draw background
        self.timeline_canvas.create_rectangle(0, 0, width, height, fill="#333333", width=0)
        
        if not self.total_duration: return
        
        # Draw segments
        colors = ["#4CAF50", "#2196F3", "#FFC107", "#9C27B0"] # Green, Blue, Amber, Purple
        
        for i in range(0, len(self.split_points), 2):
            start = self.split_points[i]
            end = self.split_points[i+1] if i+1 < len(self.split_points) else self.total_duration
            
            x1 = (start / self.total_duration) * width
            x2 = (end / self.total_duration) * width
            
            color = colors[(i//2) % len(colors)]
            self.timeline_canvas.create_rectangle(x1, 0, x2, height, fill=color, width=0, stipple="gray50" if i+1 >= len(self.split_points) else "")
            
            # Draw markers
            self.timeline_canvas.create_line(x1, 0, x1, height, fill="white", width=2)
            if i+1 < len(self.split_points):
                self.timeline_canvas.create_line(x2, 0, x2, height, fill="white", width=2)

    def update_timeline_cursor(self, time_pos):
        if not self.total_duration: return
        width = self.timeline_canvas.winfo_width()
        x = (time_pos / self.total_duration) * width
        
        self.timeline_canvas.delete("cursor")
        self.timeline_canvas.create_line(x, 0, x, 40, fill="red", width=2, tags="cursor")

    def create_transcode_frame(self):
        frame = ctk.CTkFrame(self.content_container, fg_color="transparent")
        self.frames["transcode"] = frame
        frame.grid_columnconfigure(0, weight=1)
        
        # Settings
        lbl = ctk.CTkLabel(frame, text=self.tr("tab_transcode_title"), font=ctk.CTkFont(size=18, weight="bold"))
        lbl.grid(row=0, column=0, sticky="w", pady=(0, 20))
        
        # Preset Selection
        preset_frame = ctk.CTkFrame(frame, fg_color="transparent")
        preset_frame.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 15))
        preset_frame.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(preset_frame, text="📋 预设方案:", font=ctk.CTkFont(size=14, weight="bold")).grid(row=0, column=0, sticky="w", padx=(0, 10))
        
        self.preset_var = ctk.StringVar(value="自定义")
        preset_names = ["自定义"] + self.preset_manager.get_preset_names()
        self.preset_menu = ctk.CTkOptionMenu(
            preset_frame, 
            variable=self.preset_var, 
            values=preset_names,
            command=self.apply_preset,
            width=250
        )
        self.preset_menu.grid(row=0, column=1, sticky="w", padx=5)
        
        ctk.CTkButton(preset_frame, text="💾 保存", width=60, command=self.save_current_as_preset).grid(row=0, column=2, padx=5)
        ctk.CTkButton(preset_frame, text="🗑️ 删除", width=60, command=self.delete_preset).grid(row=0, column=3, padx=5)
        
        # Separator
        separator = ctk.CTkFrame(frame, height=2, fg_color="#404040")
        separator.grid(row=2, column=0, columnspan=2, sticky="ew", pady=10)
        
        # Codec Mapping
        self.codec_map = {
            "H.264 (NVIDIA NVENC) - Fast & Compatible": "h264_nvenc",
            "H.265 (NVIDIA NVENC) - High Efficiency": "hevc_nvenc",
            "H.264 (CPU) - Standard": "libx264",
            "H.265 (CPU) - Smallest Size": "libx265",
        }
        
        # Codec
        self.codec_var = ctk.StringVar(value="H.264 (NVIDIA NVENC) - Fast & Compatible")
        ctk.CTkLabel(frame, text=self.tr("lbl_codec")).grid(row=3, column=0, sticky="w")
        codec_menu = ctk.CTkOptionMenu(frame, variable=self.codec_var, values=list(self.codec_map.keys()), width=250)
        codec_menu.grid(row=3, column=1, sticky="w", padx=10, pady=10)
        
        # Resolution
        self.resolution_var = ctk.StringVar(value="original")
        ctk.CTkLabel(frame, text=self.tr("lbl_resolution")).grid(row=2, column=0, sticky="w")
        res_menu = ctk.CTkOptionMenu(frame, variable=self.resolution_var, values=["original", "3840x2160", "2560x1440", "1920x1080", "1280x720", "854x480"])
        res_menu.grid(row=2, column=1, sticky="w", padx=10, pady=10)
        
        # Control Mode (Quality vs Bitrate)
        self.control_mode_var = ctk.StringVar(value="quality")
        ctk.CTkLabel(frame, text=self.tr("lbl_control_mode")).grid(row=3, column=0, sticky="w")
        
        mode_frame = ctk.CTkFrame(frame, fg_color="transparent")
        mode_frame.grid(row=3, column=1, sticky="w", padx=10, pady=10)
        ctk.CTkRadioButton(mode_frame, text=self.tr("rb_quality"), variable=self.control_mode_var, value="quality", command=self.toggle_bitrate_ui).grid(row=0, column=0, padx=(0, 10))
        ctk.CTkRadioButton(mode_frame, text=self.tr("rb_bitrate"), variable=self.control_mode_var, value="bitrate", command=self.toggle_bitrate_ui).grid(row=0, column=1)
        
        # Quality Slider
        self.quality_frame = ctk.CTkFrame(frame, fg_color="transparent")
        self.quality_frame.grid(row=4, column=0, columnspan=2, sticky="ew")
        
        self.quality_var = ctk.IntVar(value=23)
        ctk.CTkLabel(self.quality_frame, text=self.tr("lbl_quality_slider")).grid(row=0, column=0, sticky="w")
        slider = ctk.CTkSlider(self.quality_frame, from_=0, to=51, variable=self.quality_var, number_of_steps=51)
        slider.grid(row=0, column=1, sticky="ew", padx=10, pady=10)
        self.lbl_quality = ctk.CTkLabel(self.quality_frame, text="23")
        self.lbl_quality.grid(row=0, column=2, padx=10)
        slider.configure(command=lambda v: self.lbl_quality.configure(text=str(int(v))))
        
        # Bitrate Entry
        self.bitrate_frame = ctk.CTkFrame(frame, fg_color="transparent")
        # Hidden by default
        
        self.bitrate_var = ctk.StringVar(value="5000")
        ctk.CTkLabel(self.bitrate_frame, text=self.tr("lbl_bitrate_input")).grid(row=0, column=0, sticky="w")
        self.entry_bitrate = ctk.CTkEntry(self.bitrate_frame, textvariable=self.bitrate_var, width=100)
        self.entry_bitrate.grid(row=0, column=1, sticky="w", padx=10, pady=10)
        self.entry_bitrate.bind("<KeyRelease>", self.check_bitrate_warning)
        
        self.lbl_bitrate_warning = ctk.CTkLabel(self.bitrate_frame, text="", text_color="orange")
        self.lbl_bitrate_warning.grid(row=0, column=2, padx=10)
        
        # Hardware Decode
        self.hw_decode_var = ctk.BooleanVar(value=True)
        hw_check = ctk.CTkCheckBox(frame, text=self.tr("chk_hw_decode"), variable=self.hw_decode_var)
        hw_check.grid(row=5, column=0, columnspan=2, sticky="w", padx=10, pady=10)
        
        # Progress Section
        self.progress_frame = ctk.CTkFrame(frame, fg_color="transparent")
        self.progress_frame.grid(row=8, column=0, columnspan=2, sticky="ew", pady=(20, 0))
        self.progress_frame.grid_columnconfigure(0, weight=1)
        
        self.progress_bar = ctk.CTkProgressBar(self.progress_frame)
        self.progress_bar.grid(row=0, column=0, columnspan=4, sticky="ew", pady=(0, 10))
        self.progress_bar.set(0)
        
        self.lbl_progress_percent = ctk.CTkLabel(self.progress_frame, text="0%")
        self.lbl_progress_percent.grid(row=0, column=4, padx=10)
        
        self.lbl_fps = ctk.CTkLabel(self.progress_frame, text="FPS: -")
        self.lbl_fps.grid(row=1, column=0)
        
        self.lbl_time = ctk.CTkLabel(self.progress_frame, text="Time: -")
        self.lbl_time.grid(row=1, column=1)
        
        self.lbl_speed = ctk.CTkLabel(self.progress_frame, text="Speed: -")
        self.lbl_speed.grid(row=1, column=2)
        
        
        # Start Buttons
        btn_frame = ctk.CTkFrame(frame, fg_color="transparent")
        btn_frame.grid(row=10, column=0, columnspan=2, sticky="ew", pady=40)
        btn_frame.grid_columnconfigure(0, weight=1)
        btn_frame.grid_columnconfigure(1, weight=1)
        
        self.btn_start_transcode = ctk.CTkButton(btn_frame, text=self.tr("btn_start_transcode") if hasattr(self, 'tr') else "🎬 转码当前文件", fg_color="green", height=40, command=self.start_transcoding)
        self.btn_start_transcode.grid(row=0, column=0, sticky="ew", padx=(0, 5))
        
        self.btn_batch_transcode = ctk.CTkButton(btn_frame, text="📦 批量转码", fg_color="#0066CC", height=40, command=self.start_batch_transcode)
        self.btn_batch_transcode.grid(row=0, column=1, sticky="ew", padx=(5, 0))

    def toggle_bitrate_ui(self):
        mode = self.control_mode_var.get()
        if mode == "quality":
            self.bitrate_frame.grid_forget()
            self.quality_frame.grid(row=4, column=0, columnspan=2, sticky="ew")
        else:
            self.quality_frame.grid_forget()
            self.bitrate_frame.grid(row=4, column=0, columnspan=2, sticky="ew")
            self.check_bitrate_warning()

    def check_bitrate_warning(self, event=None):
        if not self.video_info: return
        try:
            target = int(self.bitrate_var.get())
            original = self.video_info.get('bitrate_kbps', 0)
            if original > 0 and target > original:
                self.lbl_bitrate_warning.configure(text=f"⚠️ Warning: Target > Original ({original:.0f} kbps). File size will increase!")
            else:
                self.lbl_bitrate_warning.configure(text="")
        except ValueError:
            pass
            
    def update_transcode_progress(self, data):
        percent = data.get('percent', 0)
        
        # Progress bar expects 0-1, but data has 0-100
        self.progress_bar.set(percent / 100)
        self.lbl_progress_percent.configure(text=f"{int(percent)}%")
        self.lbl_fps.configure(text=f"FPS: {data.get('fps', '-')}")
        self.lbl_time.configure(text=f"Time: {data.get('time', '-')}")
        self.lbl_speed.configure(text=f" | Speed: {data.get('speed', '-')}x")

    def create_split_frame(self):
        frame = ctk.CTkFrame(self.content_container, fg_color="transparent")
        self.frames["split"] = frame
        frame.grid_columnconfigure(0, weight=1)
        frame.grid_rowconfigure(1, weight=1)  # Preview area can expand
        
        lbl = ctk.CTkLabel(frame, text=self.tr("tab_split_title"), font=ctk.CTkFont(size=18, weight="bold"))
        lbl.grid(row=0, column=0, sticky="w", pady=(0, 10))
        
        # Preview Area - 缩小高度以腾出空间
        self.preview_label = ctk.CTkLabel(frame, text="No Video Loaded", width=640, height=280, fg_color="black")
        self.preview_label.grid(row=1, column=0, pady=10, sticky="ew")
        
        # Controls
        ctrl_frame = ctk.CTkFrame(frame, fg_color="transparent")
        ctrl_frame.grid(row=2, column=0, pady=5)
        
        self.btn_play = ctk.CTkButton(ctrl_frame, text=self.tr("btn_play"), width=80, command=self.toggle_play)
        self.btn_play.grid(row=0, column=0, padx=5)
        
        ctk.CTkButton(ctrl_frame, text=self.tr("btn_reset_splits"), width=80, fg_color="red", command=self.reset_splits).grid(row=0, column=1, padx=5)
        
        # Timeline Canvas
        self.timeline_canvas = ctk.CTkCanvas(frame, height=40, bg="#333333", highlightthickness=0)
        self.timeline_canvas.grid(row=3, column=0, sticky="ew", padx=20, pady=10)
        self.timeline_canvas.bind("<Button-1>", self.on_timeline_click)
        
        # Instructions
        self.lbl_split_instr = ctk.CTkLabel(frame, text="Click timeline to set Part 1 Start")
        self.lbl_split_instr.grid(row=4, column=0, pady=5)
        
        # Start Button - 固定在底部，不会被日志框遮挡
        self.btn_split = ctk.CTkButton(frame, text=self.tr("btn_start_split"), fg_color="green", height=45, 
                                       font=ctk.CTkFont(size=15, weight="bold"), command=self.start_splitting)
        self.btn_split.grid(row=5, column=0, sticky="ew", padx=20, pady=15)

    def create_audio_frame(self):
        frame = ctk.CTkFrame(self.content_container, fg_color="transparent")
        self.frames["audio"] = frame
        frame.grid_columnconfigure(0, weight=1)
        
        lbl = ctk.CTkLabel(frame, text=self.tr("tab_audio_title"), font=ctk.CTkFont(size=18, weight="bold"))
        lbl.grid(row=0, column=0, sticky="w", pady=(0, 20))
        
        # Extract Audio
        ctk.CTkLabel(frame, text=self.tr("lbl_extract_audio"), font=ctk.CTkFont(size=14, weight="bold")).grid(row=1, column=0, sticky="w", pady=(10, 5))
        
        self.extract_file_path = None
        self.btn_select_extract_file = ctk.CTkButton(frame, text=self.tr("btn_select_file"), command=self.select_extract_file)
        self.btn_select_extract_file.grid(row=2, column=0, sticky="w", padx=10)
        self.lbl_extract_file = ctk.CTkLabel(frame, text=self.tr("lbl_no_file"))
        self.lbl_extract_file.grid(row=2, column=1, sticky="w", padx=10)
        
        self.audio_format_var = ctk.StringVar(value="mp3")
        ctk.CTkOptionMenu(frame, variable=self.audio_format_var, values=["mp3", "aac", "wav", "flac"]).grid(row=3, column=0, sticky="w", padx=10, pady=5)
        self.btn_extract_audio = ctk.CTkButton(frame, text=self.tr("btn_extract"), command=self.start_extract_audio)
        self.btn_extract_audio.grid(row=3, column=1, sticky="w", padx=10)
        
        # Merge Audio
        ctk.CTkLabel(frame, text=self.tr("lbl_merge_audio"), font=ctk.CTkFont(size=14, weight="bold")).grid(row=4, column=0, sticky="w", pady=(20, 5))
        
        # Video Selection for Merge
        self.merge_video_path = None
        ctk.CTkButton(frame, text="1. Select Video", command=self.select_merge_video_file).grid(row=5, column=0, sticky="w", padx=10)
        self.lbl_merge_video = ctk.CTkLabel(frame, text=self.tr("lbl_no_file"))
        self.lbl_merge_video.grid(row=5, column=1, sticky="w", padx=10)
        
        # Audio Selection for Merge
        self.merge_audio_path = None
        self.btn_select_audio = ctk.CTkButton(frame, text="2. Select Audio", command=self.select_audio_file)
        self.btn_select_audio.grid(row=6, column=0, sticky="w", padx=10, pady=5)
        self.lbl_audio_file = ctk.CTkLabel(frame, text=self.tr("lbl_no_audio"))
        self.lbl_audio_file.grid(row=6, column=1, sticky="w", padx=10)
        
        self.btn_merge_audio = ctk.CTkButton(frame, text=self.tr("btn_merge_replace"), fg_color="green", command=self.start_merge_audio)
        self.btn_merge_audio.grid(row=7, column=0, columnspan=2, sticky="ew", pady=20)

        # Normalize Audio
        ctk.CTkLabel(frame, text=self.tr("lbl_normalize_audio"), font=ctk.CTkFont(size=14, weight="bold")).grid(row=8, column=0, sticky="w", pady=(20, 5))
        
        self.normalize_file_path = None
        self.normalize_file_path = None
        self.btn_select_norm_file = ctk.CTkButton(frame, text=self.tr("btn_select_media"), command=self.select_normalize_file)
        self.btn_select_norm_file.grid(row=9, column=0, sticky="w", padx=10)
        self.btn_select_norm_file.grid(row=9, column=0, sticky="w", padx=10)
        
        self.lbl_norm_file = ctk.CTkLabel(frame, text=self.tr("lbl_no_file"))
        self.lbl_norm_file.grid(row=9, column=1, sticky="w", padx=10)
        
        self.btn_normalize_audio = ctk.CTkButton(frame, text=self.tr("btn_normalize"), fg_color="#0097A7", command=self.start_normalize_audio)
        self.btn_normalize_audio.grid(row=10, column=0, columnspan=2, sticky="ew", pady=20, padx=10)

    def create_subtitle_frame(self):
        frame = ctk.CTkFrame(self.content_container, fg_color="transparent")
        self.frames["subtitle"] = frame
        frame.grid_columnconfigure(0, weight=1)
        
        lbl = ctk.CTkLabel(frame, text=self.tr("tab_subtitle_title"), font=ctk.CTkFont(size=18, weight="bold"))
        lbl.grid(row=0, column=0, sticky="w", pady=(0, 20))
        
        # Provider
        self.provider_var = ctk.StringVar(value="groq")
        ctk.CTkLabel(frame, text=self.tr("lbl_provider")).grid(row=1, column=0, sticky="w")
        provider_menu = ctk.CTkOptionMenu(frame, variable=self.provider_var, values=["openai", "groq", "aliyun"])
        provider_menu.grid(row=1, column=1, sticky="w", padx=10, pady=10)
        
        # API Key
        ctk.CTkLabel(frame, text=self.tr("lbl_api_key")).grid(row=2, column=0, sticky="w")
        self.api_key_entry = ctk.CTkEntry(frame, width=300, placeholder_text="sk-...", show="*")
        self.api_key_entry.grid(row=2, column=1, sticky="w", padx=10, pady=10)
        
        # Generate Button
        self.btn_gen_subtitle = ctk.CTkButton(frame, text=self.tr("btn_gen_subtitle"), height=40, command=self.start_subtitle_gen)
        self.btn_gen_subtitle.grid(row=3, column=0, columnspan=2, sticky="ew", pady=20)
        
        # Preview Area
        self.sub_preview = ctk.CTkTextbox(frame, height=200)
        self.sub_preview.grid(row=4, column=0, columnspan=2, sticky="nsew", pady=10)
        
        # Action Buttons
        btn_frame = ctk.CTkFrame(frame, fg_color="transparent")
        btn_frame.grid(row=5, column=0, columnspan=2, sticky="ew", pady=10)
        btn_frame.grid_columnconfigure(0, weight=1)
        btn_frame.grid_columnconfigure(1, weight=1)
        
        btn_save = ctk.CTkButton(btn_frame, text=self.tr("btn_save_srt"), command=self.save_subtitle_file)
        btn_save.grid(row=0, column=0, padx=5, sticky="ew")
        
        btn_burn = ctk.CTkButton(btn_frame, text=self.tr("btn_burn_sub"), fg_color="#D32F2F", command=self.burn_subtitles)
        btn_burn.grid(row=0, column=1, padx=5, sticky="ew")

    # --- Actions ---
    
    def select_audio_file(self):
        path = filedialog.askopenfilename(parent=self, filetypes=[("Audio", "*.mp3 *.wav *.aac *.m4a *.flac")])
        if path:
            self.merge_audio_path = path
            self.lbl_audio_file.configure(text=os.path.basename(path))

    def save_subtitle_file(self):
        content = self.sub_preview.get("0.0", "end")
        if len(content) < 10: return
        
        save_path = filedialog.asksaveasfilename(parent=self, defaultextension=".srt", filetypes=[("Subtitle", "*.srt")])
        if save_path:
            with open(save_path, "w", encoding="utf-8") as f:
                f.write(content)
            self.log(f"✅ Subtitle saved to {save_path}")

    def start_splitting(self):
        if not self.current_file_path: return
        
        # Check if we have split points
        if not self.split_points:
            self.log("❌ Please set split points on the timeline!")
            return
            
        segments = []
        for i in range(0, len(self.split_points), 2):
            start = self.split_points[i]
            if i + 1 < len(self.split_points):
                end = self.split_points[i+1]
                segments.append({"start": start, "end": end})
            else:
                self.log(f"⚠️ Ignoring last start point at {start:.2f}s (no end point set)")
        
        if not segments:
            self.log("❌ No complete segments to split!")
            return

        # Clear log
        self.log_textbox.configure(state="normal")
        self.log_textbox.delete("1.0", "end")
        self.log_textbox.configure(state="disabled")
        
        self.log(f"✂️ Splitting into {len(segments)} parts...")
        self.btn_split.configure(state="disabled", text="Splitting...")
        
        threading.Thread(target=self._run_split_custom, args=(segments,), daemon=True).start()

    def _run_split_custom(self, segments):
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        start_time = datetime.datetime.now()
        output_files = []
        
        async def run():
            nonlocal output_files
            basename = os.path.basename(self.current_file_path)
            name, ext = os.path.splitext(basename)
            
            for i in range(len(segments)):
                output_files.append(f"{name}_part{i+1:03d}{ext}")
            
            async for update in self.transcoder.split_video_custom(self.current_file_path, self.output_dir, segments):
                if update['type'] == 'log': self.after(0, self.log, update['data'])
                elif update['type'] == 'progress': self.after(0, self.log, update['data'].get('log', ''))
                elif update['type'] == 'complete': self.after(0, self.log, f"✅ {update['data']}")
                elif update['type'] == 'error': self.after(0, self.log, f"❌ {update['data']}")
        
        loop.run_until_complete(run())
        loop.close()
        
        end_time = datetime.datetime.now()
        duration = end_time - start_time
        duration_str = str(duration).split('.')[0]  # 去掉微秒
        
        self.after(0, lambda: self.btn_split.configure(state="normal", text="🚀 Start Splitting"))
        
            
        # Show detailed completion popup
        file_list = "\n".join([f"  • {f}" for f in output_files])
        msg = f"✅ Splitting Complete!\n\n📁 Saved to:\n{self.output_dir}\n\n📄 Files created:\n{file_list}\n\n⏱️ Time elapsed: {duration_str}"
        self.after(0, lambda: CTkMessagebox(master=self, title="Task Complete", message=msg, icon="check"))

    def select_extract_file(self):
        file_path = filedialog.askopenfilename(
            parent=self,
            title="Select Video to Extract Audio",
            filetypes=[("Video files", "*.mp4 *.mkv *.avi *.mov *.flv *.wmv"), ("All files", "*.*")]
        )
        if file_path:
            self.extract_file_path = file_path
            self.lbl_extract_file.configure(text=os.path.basename(file_path))

    def start_extract_audio(self):
        if not self.extract_file_path:
            CTkMessagebox(master=self, title="Error", message="Please select a video file first!", icon="cancel")
            return
        
        # Lock button
        self.btn_extract_audio.configure(state="disabled", text=self.tr("btn_extracting") if hasattr(self, 'tr') else "Extracting...")
        
        fmt = self.audio_format_var.get()
        self.log(f"🎵 Extracting audio ({fmt}) from {os.path.basename(self.extract_file_path)}...")
        threading.Thread(target=self._run_extract, args=(fmt,), daemon=True).start()

    def _run_extract(self, fmt):
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        start_time = datetime.datetime.now()
        basename = os.path.basename(self.extract_file_path)
        name = os.path.splitext(basename)[0]
        output_filename = f"{name}.{fmt}"
        
        async def run():
            async for update in self.transcoder.extract_audio(self.extract_file_path, self.output_dir, fmt):
                if update['type'] == 'log': self.after(0, self.log, update['data'])
        
        try:
            loop.run_until_complete(run())
            loop.close()
            
            end_time = datetime.datetime.now()
            duration_str = str(end_time - start_time).split('.')[0]
            
            msg = f"✅ Audio Extraction Complete!\n\n📁 Saved to:\n{self.output_dir}\n\n📄 File created:\n  • {output_filename}\n\n⏱️ Time elapsed: {duration_str}"
            self.after(0, lambda: CTkMessagebox(master=self, title="Task Complete", message=msg, icon="check"))
        except Exception as e:
            self.after(0, lambda: CTkMessagebox(master=self, title="Error", message=f"Extraction failed:\n{str(e)}", icon="cancel"))
        finally:
            # Unlock button
            self.after(0, lambda: self.btn_extract_audio.configure(state="normal", text=self.tr("btn_extract") if hasattr(self, 'tr') else "Extract Audio"))

    def select_merge_video_file(self):
        file_path = filedialog.askopenfilename(
            parent=self,
            title="Select Video File",
            filetypes=[("Video files", "*.mp4 *.mkv *.avi *.mov *.flv *.wmv"), ("All files", "*.*")]
        )
        if file_path:
            self.merge_video_path = file_path
            self.lbl_merge_video.configure(text=os.path.basename(file_path))

    def select_audio_file(self):
        file_path = filedialog.askopenfilename(
            parent=self,
            title="Select Audio File",
            filetypes=[("Audio files", "*.mp3 *.wav *.aac *.flac *.m4a"), ("All files", "*.*")]
        )
        if file_path:
            self.merge_audio_path = file_path
            self.lbl_audio_file.configure(text=os.path.basename(file_path))
            
    def start_merge_audio(self):
        if not self.merge_video_path:
            CTkMessagebox(master=self, title="Error", message="Please select a video file!", icon="cancel")
            return
        if not self.merge_audio_path:
            CTkMessagebox(master=self, title="Error", message="Please select an audio file!", icon="cancel")
            return
        
        # Lock button
        self.btn_merge_audio.configure(state="disabled", text=self.tr("btn_merging") if hasattr(self, 'tr') else "Merging...")
            
        self.log(f"🎵 Merging audio into {os.path.basename(self.merge_video_path)}...")
        threading.Thread(target=self._run_merge, daemon=True).start()
        
    def _run_merge(self):
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        start_time = datetime.datetime.now()
        output_filename = "merged_" + os.path.basename(self.merge_video_path)
        
        async def run():
            async for update in self.transcoder.merge_audio(self.merge_video_path, self.merge_audio_path, self.output_dir):
                if update['type'] == 'log': self.after(0, self.log, update['data'])
        
        try:
            loop.run_until_complete(run())
            loop.close()
            
            end_time = datetime.datetime.now()
            duration_str = str(end_time - start_time).split('.')[0]
            
            msg = f"✅ Audio Merge Complete!\n\n📁 Saved to:\n{self.output_dir}\n\n📄 File created:\n  • {output_filename}\n\n⏱️ Time elapsed: {duration_str}"
            self.after(0, lambda: CTkMessagebox(master=self, title="Task Complete", message=msg, icon="check"))
        except Exception as e:
            self.after(0, lambda: CTkMessagebox(master=self, title="Error", message=f"Merge failed:\n{str(e)}", icon="cancel"))
        finally:
            # Unlock button
            self.after(0, lambda: self.btn_merge_audio.configure(state="normal", text=self.tr("btn_merge_replace") if hasattr(self, 'tr') else "Merge Audio"))

    def select_normalize_file(self):
        file_path = filedialog.askopenfilename(
            parent=self,
            title="Select File to Normalize",
            filetypes=[("Media files", "*.mp4 *.mkv *.avi *.mp3 *.wav *.aac *.flac *.m4a"), ("All files", "*.*")]
        )
        if file_path:
            self.normalize_file_path = file_path
            self.lbl_norm_file.configure(text=os.path.basename(file_path))

    def start_normalize_audio(self):
        target_file = self.normalize_file_path or self.current_file_path
        
        if not target_file:
            CTkMessagebox(master=self, title="Error", message="Please select a file to normalize!", icon="cancel")
            return
        
        # Lock button
        self.btn_normalize_audio.configure(state="disabled", text=self.tr("btn_normalizing") if hasattr(self, 'tr') else "Normalizing...")
            
        self.log(f"🔊 Normalizing audio (EBU R128): {os.path.basename(target_file)}...")
        threading.Thread(target=self._run_normalize, args=(target_file,), daemon=True).start()

    def _run_normalize(self, input_path):
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        start_time = datetime.datetime.now()
        basename = os.path.basename(input_path)
        name, ext = os.path.splitext(basename)
        output_filename = f"{name}_normalized{ext}"
        
        async def run():
            async for update in self.transcoder.normalize_audio(input_path, self.output_dir):
                if update['type'] == 'log': self.after(0, self.log, update['data'])
        
        try:
            loop.run_until_complete(run())
            loop.close()
            
            end_time = datetime.datetime.now()
            duration_str = str(end_time - start_time).split('.')[0]
            
            msg = f"✅ Audio Normalization Complete!\n\n📁 Saved to:\n{self.output_dir}\n\n📄 File created:\n  • {output_filename}\n\n⏱️ Time elapsed: {duration_str}"
            self.after(0, lambda: CTkMessagebox(master=self, title="Task Complete", message=msg, icon="check"))
        except Exception as e:
            self.after(0, lambda: CTkMessagebox(master=self, title="Error", message=f"Normalization failed:\n{str(e)}", icon="cancel"))
        finally:
            # Unlock button
            self.after(0, lambda: self.btn_normalize_audio.configure(state="normal", text=self.tr("btn_normalize") if hasattr(self, 'tr') else "Normalize Audio"))

    def _run_transcode(self):
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        start_time = datetime.datetime.now()
        output_filename = "output_" + os.path.basename(self.current_file_path)
        
        async def run():
            output_path = os.path.join(self.output_dir, output_filename)
            
            # Get internal codec name from map
            codec_name = self.codec_map.get(self.codec_var.get(), "h264_nvenc")
            
            # Determine quality/bitrate
            quality = self.quality_var.get()
            bitrate = None
            
            if self.control_mode_var.get() == "bitrate":
                try:
                    bitrate = int(self.bitrate_var.get())
                except:
                    self.after(0, self.log, "❌ Invalid bitrate! Using default.")
            
            self.after(0, lambda: self.btn_start_transcode.configure(state="disabled", text=self.tr("btn_transcoding")))
            self.after(0, lambda: self.progress_bar.set(0))
            
            async for update in self.transcoder.start_transcode(
                self.current_file_path, 
                output_path,
                codec=codec_name,
                quality=quality,
                bitrate=bitrate,
                resolution=self.resolution_var.get(),
                hw_decode=self.hw_decode_var.get()
            ):
                if update['type'] == 'log':
                    # Use after() to update GUI from thread
                    self.after(0, self.log, update['data'])
                elif update['type'] == 'progress':
                    self.after(0, self.update_transcode_progress, update['data'])
                elif update['type'] == 'complete':
                    self.after(0, self.log, f"✅ {update['data']}")
                    self.after(0, lambda: self.progress_bar.set(1))
                    self.after(0, lambda: self.lbl_progress_percent.configure(text="100%"))
            
            self.after(0, lambda: self.btn_start_transcode.configure(state="normal", text=self.tr("btn_start_transcode")))
        
        loop.run_until_complete(run())
        loop.close()
        
        end_time = datetime.datetime.now()
        duration = end_time - start_time
        duration_str = str(duration).split('.')[0]
        
        # Show completion popup
        msg = f"{self.tr('msg_transcode_complete')}\n\n📁 {self.output_dir}\n📄 {output_filename}\n⏱️ {duration_str}"
        self.after(0, lambda: CTkMessagebox(master=self, title=self.tr("msg_task_complete"), message=msg, icon="check"))

    def start_transcoding(self):
        if not self.current_file_path:
            self.log("❌ Please select a file first!")
            return
        
        # Lock button (will be unlocked in _run_transcode)
        self.btn_start_transcode.configure(state="disabled", text=self.tr("btn_transcoding") if hasattr(self, 'tr') else "Transcoding...")
            
        self.log("🚀 Starting transcoding...")
        # Run in thread
        threading.Thread(target=self._run_transcode, daemon=True).start()

    def _run_transcode(self):
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        start_time = datetime.datetime.now()
        output_filename = "output_" + os.path.basename(self.current_file_path)
        
        async def run():
            output_path = os.path.join(self.output_dir, output_filename)
            
            # Get internal codec name from map
            codec_name = self.codec_map.get(self.codec_var.get(), "h264_nvenc")
            
            # Determine quality/bitrate
            quality = self.quality_var.get()
            bitrate = None
            
            if self.control_mode_var.get() == "bitrate":
                try:
                    bitrate = int(self.bitrate_var.get())
                except:
                    self.after(0, self.log, "❌ Invalid bitrate! Using default.")
            
            self.after(0, lambda: self.btn_start_transcode.configure(state="disabled", text=self.tr("btn_transcoding")))
            self.after(0, lambda: self.progress_bar.set(0))
            
            async for update in self.transcoder.start_transcode(
                self.current_file_path, 
                output_path,
                codec=codec_name,
                quality=quality,
                bitrate=bitrate,
                resolution=self.resolution_var.get(),
                hw_decode=self.hw_decode_var.get()
            ):
                if update['type'] == 'log':
                    # Use after() to update GUI from thread
                    self.after(0, self.log, update['data'])
                elif update['type'] == 'progress':
                    self.after(0, self.update_transcode_progress, update['data'])
                elif update['type'] == 'complete':
                    self.after(0, self.log, f"✅ {update['data']}")
                    self.after(0, lambda: self.progress_bar.set(1))
                    self.after(0, lambda: self.lbl_progress_percent.configure(text="100%"))
            
            self.after(0, lambda: self.btn_start_transcode.configure(state="normal", text=self.tr("btn_start_transcode")))
        
        loop.run_until_complete(run())
        loop.close()
        
        end_time = datetime.datetime.now()
        duration = end_time - start_time
        duration_str = str(duration).split('.')[0]
        
        # Show completion popup
        msg = f"{self.tr('msg_transcode_complete')}\n\n📁 {self.output_dir}\n📄 {output_filename}\n⏱️ {duration_str}"
        self.after(0, lambda: CTkMessagebox(master=self, title=self.tr("msg_task_complete"), message=msg, icon="check"))

    def start_subtitle_gen(self):
        if not self.current_file_path:
            self.log("❌ Please select a file first!")
            return
        
        api_key = self.api_key_entry.get()
        if not api_key:
            self.log("❌ Please enter API Key!")
            return
        
        # Lock button
        self.btn_gen_subtitle.configure(state="disabled", text=self.tr("btn_generating") if hasattr(self, 'tr') else "Generating...")

        self.log("🚀 Starting AI Subtitle Generation...")
        threading.Thread(target=self._run_subtitle_gen, args=(api_key,), daemon=True).start()

    def _run_subtitle_gen(self, api_key):
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        start_time = datetime.datetime.now()
        subtitle_generated = False
        
        async def run():
            nonlocal subtitle_generated
            async for update in self.transcoder.generate_subtitles(
                self.current_file_path,
                api_key=api_key,
                provider=self.provider_var.get()
            ):
                if update['type'] == 'log':
                    self.after(0, self.log, update['data'])
                elif update['type'] == 'subtitle_generated':
                    subtitle_generated = True
                    self.after(0, self.sub_preview.delete, "0.0", "end")
                    self.after(0, self.sub_preview.insert, "0.0", update['content'])
                    self.after(0, self.log, "✅ Subtitles generated!")
                elif update['type'] == 'error':
                    self.after(0, self.log, f"❌ Error: {update['data']}")

        try:
            loop.run_until_complete(run())
            loop.close()
        finally:
            # Unlock button
            self.after(0, lambda: self.btn_gen_subtitle.configure(state="normal", text=self.tr("btn_gen_subtitle") if hasattr(self, 'tr') else "Generate Subtitles"))
    
    def burn_subtitles(self):
        """Burn subtitles into video"""
        if not self.current_file_path:
            self.log("❌ Please select a video file first!")
            return
        
        content = self.sub_preview.get("0.0", "end")
        if len(content) < 10:
            self.log("❌ No subtitles to burn!")
            return
        
        self.log("🔥 Burning subtitles into video...")
        # Implementation would go here
        CTkMessagebox(master=self, title="Info", message="Subtitle burning feature coming soon!", icon="info")
    
    def create_gif_frame(self):
        """Create GIF conversion frame"""
        frame = ctk.CTkFrame(self.content_container, fg_color="transparent")
        self.frames["gif"] = frame
        frame.grid_columnconfigure(0, weight=1)
        
        lbl = ctk.CTkLabel(frame, text=self.tr("tab_gif_title") if hasattr(self, 'tr') else "Convert to GIF", font=ctk.CTkFont(size=18, weight="bold"))
        lbl.grid(row=0, column=0, sticky="w", pady=(0, 20))
        
        ctk.CTkLabel(frame, text="GIF conversion feature coming soon!").grid(row=1, column=0, pady=20)
    
    def create_merge_frame(self):
        """Create video merge frame"""
        frame = ctk.CTkFrame(self.content_container, fg_color="transparent")
        self.frames["merge"] = frame
        frame.grid_columnconfigure(0, weight=1)
        
        lbl = ctk.CTkLabel(frame, text=self.tr("tab_merge_title") if hasattr(self, 'tr') else "Merge Videos", font=ctk.CTkFont(size=18, weight="bold"))
        lbl.grid(row=0, column=0, sticky="w", pady=(0, 20))
        
        ctk.CTkLabel(frame, text="Video merge feature coming soon!").grid(row=1, column=0, pady=20)
    
    def create_settings_frame(self):
        """Create settings frame"""
        frame = ctk.CTkFrame(self.content_container, fg_color="transparent")
        self.frames["settings"] = frame
        frame.grid_columnconfigure(0, weight=1)
        
        lbl = ctk.CTkLabel(frame, text=self.tr("tab_settings_title"), font=ctk.CTkFont(size=18, weight="bold"))
        lbl.grid(row=0, column=0, sticky="w", pady=(0, 20))
        
        # Language
        ctk.CTkLabel(frame, text=self.tr("lbl_language")).grid(row=1, column=0, sticky="w", pady=(10, 5))
        self.lang_var = ctk.StringVar(value=self.lang)
        lang_menu = ctk.CTkOptionMenu(frame, variable=self.lang_var, values=["en", "zh"])
        lang_menu.grid(row=2, column=0, sticky="w", padx=10)
        
        # Theme
        ctk.CTkLabel(frame, text=self.tr("lbl_theme")).grid(row=3, column=0, sticky="w", pady=(20, 5))
        current_theme = ctk.get_appearance_mode()
        self.theme_var = ctk.StringVar(value=current_theme)
        theme_menu = ctk.CTkOptionMenu(frame, variable=self.theme_var, values=["Dark", "Light", "System"])
        theme_menu.grid(row=4, column=0, sticky="w", padx=10)
        
        # Save Button
        # Output Directory
        ctk.CTkLabel(frame, text=self.tr("lbl_output_dir_setting")).grid(row=5, column=0, sticky="w", pady=(20, 5))
        
        out_frame = ctk.CTkFrame(frame, fg_color="transparent")
        out_frame.grid(row=6, column=0, sticky="ew", padx=10)
        
        self.output_dir_var = ctk.StringVar(value=self.output_dir)
        self.entry_output_dir = ctk.CTkEntry(out_frame, textvariable=self.output_dir_var, width=300)
        self.entry_output_dir.grid(row=0, column=0, sticky="w")
        
        ctk.CTkButton(out_frame, text="...", width=40, command=self.select_output_dir_setting).grid(row=0, column=1, padx=5)

        # Save Button
        ctk.CTkButton(frame, text=self.tr("btn_save_settings"), fg_color="green", command=self.save_settings).grid(row=7, column=0, sticky="w", pady=40, padx=10)

    def select_output_dir_setting(self):
        path = filedialog.askdirectory(parent=self)
        if path:
            self.output_dir_var.set(path)

    def save_settings(self):
        new_lang = self.lang_var.get()
        new_theme = self.theme_var.get()
        new_output_dir = self.output_dir_var.get()
        
        config = {
            "language": new_lang,
            "theme": new_theme,
            "output_dir": new_output_dir
        }
        
        try:
            with open("config.json", "w", encoding="utf-8") as f:
                json.dump(config, f, indent=4)
            
            ctk.set_appearance_mode(new_theme)
            self.output_dir = new_output_dir
            
            # Show restart message
            msg = "Settings saved! Please restart the application to apply language changes."
            if new_lang == "zh":
                msg = "设置已保存！请重启应用以应用语言更改。"
            
            CTkMessagebox(master=self, title="Info", message=msg, icon="info")
            
        except Exception as e:
            self.log(f"Error saving settings: {e}")
    
    # ==================== 预设管理方法 ====================
    
    def apply_preset(self, preset_name):
        """应用预设配置"""
        if preset_name == "自定义":
            return
        
        preset = self.preset_manager.get_preset(preset_name)
        if not preset:
            return
        
        # 应用预设到UI
        self.codec_var.set(preset.get('codec', 'H.264 (NVIDIA NVENC) - Fast & Compatible'))
        self.resolution_var.set(preset.get('resolution', 'original'))
        self.control_mode_var.set(preset.get('control_mode', 'quality'))
        self.quality_var.set(preset.get('quality', 23))
        self.bitrate_var.set(str(preset.get('bitrate', 5000)))
        self.hw_decode_var.set(preset.get('hw_decode', True))
        
        # 更新UI显示
        self.toggle_bitrate_ui()
        
        self.log(f"✅ 已应用预设: {preset_name}")
        if 'description' in preset:
            self.log(f"   {preset['description']}")
    
    def save_current_as_preset(self):
        """保存当前配置为预设"""
        # 创建对话框获取预设名称
        dialog = ctk.CTkInputDialog(
            text="请输入预设名称:",
            title="保存预设"
        )
        preset_name = dialog.get_input()
        
        if not preset_name:
            return
        
        # 获取当前配置
        config = {
            "codec": self.codec_var.get(),
            "resolution": self.resolution_var.get(),
            "control_mode": self.control_mode_var.get(),
            "quality": self.quality_var.get(),
            "bitrate": int(self.bitrate_var.get()) if self.bitrate_var.get().isdigit() else 5000,
            "hw_decode": self.hw_decode_var.get(),
            "description": f"用户自定义预设 - {datetime.datetime.now().strftime('%Y-%m-%d')}"
        }
        
        # 保存预设
        self.preset_manager.add_preset(preset_name, config)
        
        # 更新下拉菜单
        preset_names = ["自定义"] + self.preset_manager.get_preset_names()
        self.preset_menu.configure(values=preset_names)
        self.preset_var.set(preset_name)
        
        self.log(f"💾 预设已保存: {preset_name}")
        CTkMessagebox(master=self, title="成功", message=f"预设 '{preset_name}' 已保存！", icon="check")
    
    def delete_preset(self):
        """删除当前选中的预设"""
        preset_name = self.preset_var.get()
        
        if preset_name == "自定义":
            CTkMessagebox(master=self, title="提示", message="无法删除'自定义'选项", icon="info")
            return
        
        # 确认删除
        msg = CTkMessagebox(
            master=self,
            title="确认删除",
            message=f"确定要删除预设 '{preset_name}' 吗？",
            icon="question",
            option_1="取消",
            option_2="删除"
        )
        
        if msg.get() == "删除":
            self.preset_manager.delete_preset(preset_name)
            
            # 更新下拉菜单
            preset_names = ["自定义"] + self.preset_manager.get_preset_names()
            self.preset_menu.configure(values=preset_names)
            self.preset_var.set("自定义")
            
            self.log(f"🗑️ 预设已删除: {preset_name}")
            CTkMessagebox(master=self, title="成功", message=f"预设 '{preset_name}' 已删除！", icon="check")
    
    def get_current_config(self):
        """获取当前转码配置"""
        return {
            "codec": self.codec_map.get(self.codec_var.get(), "h264_nvenc"),
            "resolution": self.resolution_var.get(),
            "quality": self.quality_var.get(),
            "bitrate": int(self.bitrate_var.get()) if self.control_mode_var.get() == "bitrate" and self.bitrate_var.get().isdigit() else None,
            "hw_decode": self.hw_decode_var.get()
        }
    
    # ==================== 批处理方法 ====================
    
    def start_batch_transcode(self):
        """开始批量转码"""
        # 选择多个文件
        file_paths = filedialog.askopenfilenames(
            parent=self,
            title="选择要批量转码的视频文件",
            filetypes=[("Video files", "*.mp4 *.mkv *.avi *.mov *.flv *.wmv"), ("All files", "*.*")]
        )
        
        if not file_paths:
            return
        
        # 获取当前配置
        config = self.get_current_config()
        
        # 添加任务到批处理器
        self.batch_processor.clear_all()
        self.batch_processor.add_tasks(list(file_paths), self.output_dir, config)
        
        # 显示批处理窗口
        self.show_batch_window()
    
    def show_batch_window(self):
        """显示批处理管理窗口"""
        # 创建新窗口
        batch_window = ctk.CTkToplevel(self)
        batch_window.title("批量转码管理")
        batch_window.geometry("800x600")
        
        # 居中显示
        batch_window.update_idletasks()
        x = self.winfo_x() + (self.winfo_width() - 800) // 2
        y = self.winfo_y() + (self.winfo_height() - 600) // 2
        batch_window.geometry(f"800x600+{x}+{y}")
        
        # 标题
        title_label = ctk.CTkLabel(batch_window, text="📦 批量转码任务", font=ctk.CTkFont(size=20, weight="bold"))
        title_label.pack(pady=20)
        
        # 统计信息
        stats_frame = ctk.CTkFrame(batch_window)
        stats_frame.pack(fill="x", padx=20, pady=10)
        
        stats = self.batch_processor.get_statistics()
        stats_text = f"总任务: {stats['total']} | 待处理: {stats['pending']} | 已完成: {stats['completed']} | 失败: {stats['failed']}"
        stats_label = ctk.CTkLabel(stats_frame, text=stats_text, font=ctk.CTkFont(size=14))
        stats_label.pack(pady=10)
        
        # 任务列表
        list_frame = ctk.CTkScrollableFrame(batch_window, height=300)
        list_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        for task in self.batch_processor.tasks:
            task_frame = ctk.CTkFrame(list_frame)
            task_frame.pack(fill="x", pady=5)
            
            # 文件名
            filename_label = ctk.CTkLabel(task_frame, text=task.get_filename(), anchor="w")
            filename_label.pack(side="left", padx=10, fill="x", expand=True)
            
            # 状态
            status_colors = {
                TaskStatus.PENDING: "gray",
                TaskStatus.RUNNING: "blue",
                TaskStatus.COMPLETED: "green",
                TaskStatus.FAILED: "red",
                TaskStatus.CANCELLED: "orange"
            }
            status_label = ctk.CTkLabel(
                task_frame, 
                text=task.status.value.upper(), 
                text_color=status_colors.get(task.status, "white"),
                width=100
            )
            status_label.pack(side="right", padx=10)
        
        # 控制按钮
        btn_frame = ctk.CTkFrame(batch_window)
        btn_frame.pack(fill="x", padx=20, pady=20)
        
        start_btn = ctk.CTkButton(
            btn_frame, 
            text="▶️ 开始处理", 
            fg_color="green",
            command=lambda: self.run_batch_processing(batch_window, stats_label)
        )
        start_btn.pack(side="left", padx=5, expand=True, fill="x")
        
        close_btn = ctk.CTkButton(
            btn_frame, 
            text="❌ 关闭", 
            fg_color="red",
            command=batch_window.destroy
        )
        close_btn.pack(side="right", padx=5, expand=True, fill="x")
    
    def run_batch_processing(self, window, stats_label):
        """运行批处理"""
        def update_stats():
            stats = self.batch_processor.get_statistics()
            stats_text = f"总任务: {stats['total']} | 待处理: {stats['pending']} | 已完成: {stats['completed']} | 失败: {stats['failed']} | 进度: {stats['progress']:.1f}%"
            stats_label.configure(text=stats_text)
            
            if stats['pending'] > 0 or stats['running'] > 0:
                window.after(1000, update_stats)
        
        # 设置回调
        self.batch_processor.on_task_start = lambda task: self.log(f"🎬 开始处理: {task.get_filename()}")
        self.batch_processor.on_task_complete = lambda task: self.log(f"✅ 完成: {task.get_filename()}")
        self.batch_processor.on_task_error = lambda task, error: self.log(f"❌ 失败: {task.get_filename()} - {error}")
        self.batch_processor.on_all_complete = lambda stats: self.log(f"🎉 批处理完成！总计: {stats['total']}, 成功: {stats['completed']}, 失败: {stats['failed']}")
        
        # 启动批处理
        threading.Thread(
            target=lambda: asyncio.run(self.batch_processor.process_all()),
            daemon=True
        ).start()
        
        # 开始更新统计
        update_stats()
        
        self.log("📦 批量转码已启动...")


if __name__ == "__main__":
    app = App()
    app.mainloop()
