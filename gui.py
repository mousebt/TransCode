import customtkinter as ctk
import os
import sys
import threading
import asyncio
from tkinter import filedialog
from core.transcoder import Transcoder
import datetime
import cv2
from PIL import Image, ImageTk
from CTkMessagebox import CTkMessagebox

# Set theme
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Window setup
        self.title("NVENC Transcoder Pro")
        self.geometry("1100x850")
        
        # Initialize core
        self.transcoder = Transcoder()
        self.current_file_path = None
        self.video_info = None
        self.output_dir = "E:\\OUTPUT"
        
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

        self.sidebar_btn_transcode = ctk.CTkButton(self.sidebar_frame, text="🎬 Transcode", command=lambda: self.show_frame("transcode"))
        self.sidebar_btn_transcode.grid(row=1, column=0, padx=20, pady=10)
        
        self.sidebar_btn_split = ctk.CTkButton(self.sidebar_frame, text="✂️ Split", command=lambda: self.show_frame("split"))
        self.sidebar_btn_split.grid(row=2, column=0, padx=20, pady=10)
        
        self.sidebar_btn_audio = ctk.CTkButton(self.sidebar_frame, text="🎵 Audio Tools", command=lambda: self.show_frame("audio"))
        self.sidebar_btn_audio.grid(row=3, column=0, padx=20, pady=10)
        
        self.sidebar_btn_subtitle = ctk.CTkButton(self.sidebar_frame, text="🤖 AI Subtitles", command=lambda: self.show_frame("subtitle"))
        self.sidebar_btn_subtitle.grid(row=4, column=0, padx=20, pady=10)

        self.sidebar_btn_gif = ctk.CTkButton(self.sidebar_frame, text="🖼️ GIF Maker", command=lambda: self.show_frame("gif"))
        self.sidebar_btn_gif.grid(row=5, column=0, padx=20, pady=10)

        self.sidebar_btn_merge = ctk.CTkButton(self.sidebar_frame, text="🔗 Merge Videos", command=lambda: self.show_frame("merge"))
        self.sidebar_btn_merge.grid(row=6, column=0, padx=20, pady=10)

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
        self.btn_select_file = ctk.CTkButton(self.header_frame, text="📂 Select Video File", width=150, command=self.select_file)
        self.btn_select_file.grid(row=0, column=0, padx=20, pady=(20, 10))

        self.lbl_file_info = ctk.CTkLabel(self.header_frame, text="No file selected", font=ctk.CTkFont(size=14))
        self.lbl_file_info.grid(row=0, column=1, padx=20, pady=(20, 10), sticky="w")

        # Row 1: Output Directory
        self.btn_select_output = ctk.CTkButton(self.header_frame, text="📂 Output Folder", width=150, fg_color="#555555", command=self.select_output_dir)
        self.btn_select_output.grid(row=1, column=0, padx=20, pady=(0, 20))
        
        self.lbl_output_dir = ctk.CTkLabel(self.header_frame, text=self.output_dir, font=ctk.CTkFont(size=12), text_color="gray")
        self.lbl_output_dir.grid(row=1, column=1, padx=20, pady=(0, 20), sticky="w")

        # Content Frames Container
        self.content_container = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.content_container.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 20))
        self.content_container.grid_columnconfigure(0, weight=1)
        self.content_container.grid_rowconfigure(0, weight=1)

        # --- Log Console (Bottom) - 暂时隐藏 ---
        self.log_frame = ctk.CTkFrame(self.main_frame, height=120)
        # self.log_frame.grid(row=2, column=0, sticky="ew", padx=20, pady=(0, 20))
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
        self.create_merge_frame()
        
        self.show_frame("transcode")

    def log(self, message):
        self.log_textbox.configure(state="normal")
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        self.log_textbox.insert("end", f"[{timestamp}] {message}\n")
        self.log_textbox.see("end")
        self.log_textbox.configure(state="disabled")
        # Also print to terminal for debugging
        print(message)

    def select_file(self):
        file_path = filedialog.askopenfilename(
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
        dir_path = filedialog.askdirectory(title="Select Output Directory")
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
        lbl = ctk.CTkLabel(frame, text="Transcode Settings", font=ctk.CTkFont(size=18, weight="bold"))
        lbl.grid(row=0, column=0, sticky="w", pady=(0, 20))
        
        # Codec Mapping
        self.codec_map = {
            "H.264 (NVIDIA NVENC) - Fast & Compatible": "h264_nvenc",
            "H.265 (NVIDIA NVENC) - High Efficiency": "hevc_nvenc",
            "H.264 (CPU) - Standard": "libx264",
            "H.265 (CPU) - Smallest Size": "libx265",
        }
        
        # Codec
        self.codec_var = ctk.StringVar(value="H.264 (NVIDIA NVENC) - Fast & Compatible")
        ctk.CTkLabel(frame, text="Codec:").grid(row=1, column=0, sticky="w")
        codec_menu = ctk.CTkOptionMenu(frame, variable=self.codec_var, values=list(self.codec_map.keys()), width=250)
        codec_menu.grid(row=1, column=1, sticky="w", padx=10, pady=10)
        
        # Resolution
        self.resolution_var = ctk.StringVar(value="original")
        ctk.CTkLabel(frame, text="Resolution:").grid(row=2, column=0, sticky="w")
        res_menu = ctk.CTkOptionMenu(frame, variable=self.resolution_var, values=["original", "3840x2160", "2560x1440", "1920x1080", "1280x720", "854x480"])
        res_menu.grid(row=2, column=1, sticky="w", padx=10, pady=10)
        
        # Control Mode (Quality vs Bitrate)
        self.control_mode_var = ctk.StringVar(value="quality")
        ctk.CTkLabel(frame, text="Control Mode:").grid(row=3, column=0, sticky="w")
        
        mode_frame = ctk.CTkFrame(frame, fg_color="transparent")
        mode_frame.grid(row=3, column=1, sticky="w", padx=10, pady=10)
        ctk.CTkRadioButton(mode_frame, text="Quality (CRF/QP)", variable=self.control_mode_var, value="quality", command=self.toggle_bitrate_ui).grid(row=0, column=0, padx=(0, 10))
        ctk.CTkRadioButton(mode_frame, text="Bitrate (kbps)", variable=self.control_mode_var, value="bitrate", command=self.toggle_bitrate_ui).grid(row=0, column=1)
        
        # Quality Slider
        self.quality_frame = ctk.CTkFrame(frame, fg_color="transparent")
        self.quality_frame.grid(row=4, column=0, columnspan=2, sticky="ew")
        
        self.quality_var = ctk.IntVar(value=23)
        ctk.CTkLabel(self.quality_frame, text="Quality (CRF):").grid(row=0, column=0, sticky="w")
        slider = ctk.CTkSlider(self.quality_frame, from_=0, to=51, variable=self.quality_var, number_of_steps=51)
        slider.grid(row=0, column=1, sticky="ew", padx=10, pady=10)
        self.lbl_quality = ctk.CTkLabel(self.quality_frame, text="23")
        self.lbl_quality.grid(row=0, column=2, padx=10)
        slider.configure(command=lambda v: self.lbl_quality.configure(text=str(int(v))))
        
        # Bitrate Entry
        self.bitrate_frame = ctk.CTkFrame(frame, fg_color="transparent")
        # Hidden by default
        
        self.bitrate_var = ctk.StringVar(value="5000")
        ctk.CTkLabel(self.bitrate_frame, text="Target Bitrate (kbps):").grid(row=0, column=0, sticky="w")
        self.entry_bitrate = ctk.CTkEntry(self.bitrate_frame, textvariable=self.bitrate_var, width=100)
        self.entry_bitrate.grid(row=0, column=1, sticky="w", padx=10, pady=10)
        self.entry_bitrate.bind("<KeyRelease>", self.check_bitrate_warning)
        
        self.lbl_bitrate_warning = ctk.CTkLabel(self.bitrate_frame, text="", text_color="orange")
        self.lbl_bitrate_warning.grid(row=0, column=2, padx=10)
        
        # Hardware Decode
        self.hw_decode_var = ctk.BooleanVar(value=True)
        hw_check = ctk.CTkCheckBox(frame, text="Hardware Decode (NVIDIA)", variable=self.hw_decode_var)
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
        
        # Start Button
        self.btn_start_transcode = ctk.CTkButton(frame, text="Start Transcoding", fg_color="green", height=40, command=self.start_transcoding)
        self.btn_start_transcode.grid(row=10, column=0, columnspan=2, sticky="ew", pady=40)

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
        
        lbl = ctk.CTkLabel(frame, text="Video Splitter", font=ctk.CTkFont(size=18, weight="bold"))
        lbl.grid(row=0, column=0, sticky="w", pady=(0, 10))
        
        # Preview Area - 缩小高度以腾出空间
        self.preview_label = ctk.CTkLabel(frame, text="No Video Loaded", width=640, height=280, fg_color="black")
        self.preview_label.grid(row=1, column=0, pady=10, sticky="ew")
        
        # Controls
        ctrl_frame = ctk.CTkFrame(frame, fg_color="transparent")
        ctrl_frame.grid(row=2, column=0, pady=5)
        
        self.btn_play = ctk.CTkButton(ctrl_frame, text="▶ Play", width=80, command=self.toggle_play)
        self.btn_play.grid(row=0, column=0, padx=5)
        
        ctk.CTkButton(ctrl_frame, text="Reset Splits", width=80, fg_color="red", command=self.reset_splits).grid(row=0, column=1, padx=5)
        
        # Timeline Canvas
        self.timeline_canvas = ctk.CTkCanvas(frame, height=40, bg="#333333", highlightthickness=0)
        self.timeline_canvas.grid(row=3, column=0, sticky="ew", padx=20, pady=10)
        self.timeline_canvas.bind("<Button-1>", self.on_timeline_click)
        
        # Instructions
        self.lbl_split_instr = ctk.CTkLabel(frame, text="Click timeline to set Part 1 Start")
        self.lbl_split_instr.grid(row=4, column=0, pady=5)
        
        # Start Button - 固定在底部，不会被日志框遮挡
        self.btn_split = ctk.CTkButton(frame, text="🚀 Start Splitting", fg_color="green", height=45, 
                                       font=ctk.CTkFont(size=15, weight="bold"), command=self.start_splitting)
        self.btn_split.grid(row=5, column=0, sticky="ew", padx=20, pady=15)

    def create_audio_frame(self):
        frame = ctk.CTkFrame(self.content_container, fg_color="transparent")
        self.frames["audio"] = frame
        frame.grid_columnconfigure(0, weight=1)
        
        lbl = ctk.CTkLabel(frame, text="Audio Tools", font=ctk.CTkFont(size=18, weight="bold"))
        lbl.grid(row=0, column=0, sticky="w", pady=(0, 20))
        
        # Extract Audio
        ctk.CTkLabel(frame, text="Extract Audio", font=ctk.CTkFont(size=14, weight="bold")).grid(row=1, column=0, sticky="w", pady=(10, 5))
        self.audio_format_var = ctk.StringVar(value="mp3")
        ctk.CTkOptionMenu(frame, variable=self.audio_format_var, values=["mp3", "aac", "wav", "flac"]).grid(row=2, column=0, sticky="w", padx=10)
        ctk.CTkButton(frame, text="Extract", command=self.start_extract_audio).grid(row=2, column=1, sticky="w", padx=10)
        
        # Merge Audio
        ctk.CTkLabel(frame, text="Merge Audio (Replace)", font=ctk.CTkFont(size=14, weight="bold")).grid(row=4, column=0, sticky="w", pady=(20, 5))
        self.merge_audio_path = None
        self.btn_select_audio = ctk.CTkButton(frame, text="Select Audio File", command=self.select_audio_file)
        self.btn_select_audio.grid(row=5, column=0, sticky="w", padx=10)
        self.lbl_audio_file = ctk.CTkLabel(frame, text="No audio selected")
        self.lbl_audio_file.grid(row=5, column=1, sticky="w", padx=10)
        
        ctk.CTkButton(frame, text="Merge & Replace", fg_color="green", command=self.start_merge_audio).grid(row=6, column=0, columnspan=2, sticky="ew", pady=20)

    def create_subtitle_frame(self):
        frame = ctk.CTkFrame(self.content_container, fg_color="transparent")
        self.frames["subtitle"] = frame
        frame.grid_columnconfigure(0, weight=1)
        
        lbl = ctk.CTkLabel(frame, text="AI Subtitle Generation", font=ctk.CTkFont(size=18, weight="bold"))
        lbl.grid(row=0, column=0, sticky="w", pady=(0, 20))
        
        # Provider
        self.provider_var = ctk.StringVar(value="groq")
        ctk.CTkLabel(frame, text="Provider:").grid(row=1, column=0, sticky="w")
        provider_menu = ctk.CTkOptionMenu(frame, variable=self.provider_var, values=["openai", "groq", "aliyun"])
        provider_menu.grid(row=1, column=1, sticky="w", padx=10, pady=10)
        
        # API Key
        ctk.CTkLabel(frame, text="API Key:").grid(row=2, column=0, sticky="w")
        self.api_key_entry = ctk.CTkEntry(frame, width=300, placeholder_text="sk-...", show="*")
        self.api_key_entry.grid(row=2, column=1, sticky="w", padx=10, pady=10)
        
        # Generate Button
        btn_gen = ctk.CTkButton(frame, text="Generate Subtitles", height=40, command=self.start_subtitle_gen)
        btn_gen.grid(row=3, column=0, columnspan=2, sticky="ew", pady=20)
        
        # Preview Area
        self.sub_preview = ctk.CTkTextbox(frame, height=200)
        self.sub_preview.grid(row=4, column=0, columnspan=2, sticky="nsew", pady=10)
        
        # Action Buttons
        btn_frame = ctk.CTkFrame(frame, fg_color="transparent")
        btn_frame.grid(row=5, column=0, columnspan=2, sticky="ew", pady=10)
        btn_frame.grid_columnconfigure(0, weight=1)
        btn_frame.grid_columnconfigure(1, weight=1)
        
        btn_save = ctk.CTkButton(btn_frame, text="💾 Save .srt", command=self.save_subtitle_file)
        btn_save.grid(row=0, column=0, padx=5, sticky="ew")
        
        btn_burn = ctk.CTkButton(btn_frame, text="🔥 Burn to Video", fg_color="#D32F2F", command=self.burn_subtitles)
        btn_burn.grid(row=0, column=1, padx=5, sticky="ew")

    # --- Actions ---
    
    def select_audio_file(self):
        path = filedialog.askopenfilename(filetypes=[("Audio", "*.mp3 *.wav *.aac *.m4a *.flac")])
        if path:
            self.merge_audio_path = path
            self.lbl_audio_file.configure(text=os.path.basename(path))

    def save_subtitle_file(self):
        content = self.sub_preview.get("0.0", "end")
        if len(content) < 10: return
        
        save_path = filedialog.asksaveasfilename(defaultextension=".srt", filetypes=[("Subtitle", "*.srt")])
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
        self.after(0, lambda: CTkMessagebox(title="Task Complete", message=msg, icon="check"))

    def start_extract_audio(self):
        if not self.current_file_path: return
        fmt = self.audio_format_var.get()
        self.log(f"🎵 Extracting audio ({fmt})...")
        threading.Thread(target=self._run_extract, args=(fmt,), daemon=True).start()

    def _run_extract(self, fmt):
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        start_time = datetime.datetime.now()
        basename = os.path.basename(self.current_file_path)
        name = os.path.splitext(basename)[0]
        output_filename = f"{name}.{fmt}"
        
        async def run():
            async for update in self.transcoder.extract_audio(self.current_file_path, self.output_dir, fmt):
                if update['type'] == 'log': self.after(0, self.log, update['data'])
        loop.run_until_complete(run())
        loop.close()
        
        end_time = datetime.datetime.now()
        duration_str = str(end_time - start_time).split('.')[0]
        
        msg = f"✅ Audio Extraction Complete!\n\n📁 Saved to:\n{self.output_dir}\n\n📄 File created:\n  • {output_filename}\n\n⏱️ Time elapsed: {duration_str}"
        self.after(0, lambda: CTkMessagebox(title="Task Complete", message=msg, icon="check"))

    def start_merge_audio(self):
        if not self.current_file_path or not self.merge_audio_path: return
        self.log(f"🎵 Merging audio...")
        threading.Thread(target=self._run_merge, daemon=True).start()

    def _run_merge(self):
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        start_time = datetime.datetime.now()
        output_filename = "merged_" + os.path.basename(self.current_file_path)
        
        async def run():
            async for update in self.transcoder.merge_audio(self.current_file_path, self.merge_audio_path, self.output_dir):
                if update['type'] == 'log': self.after(0, self.log, update['data'])
        loop.run_until_complete(run())
        loop.close()
        
        end_time = datetime.datetime.now()
        duration_str = str(end_time - start_time).split('.')[0]
        
        msg = f"✅ Audio Merge Complete!\n\n📁 Saved to:\n{self.output_dir}\n\n📄 File created:\n  • {output_filename}\n\n⏱️ Time elapsed: {duration_str}"
        self.after(0, lambda: CTkMessagebox(title="Task Complete", message=msg, icon="check"))

    def start_transcoding(self):
        if not self.current_file_path:
            self.log("❌ Please select a file first!")
            return
            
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
            
            self.after(0, lambda: self.btn_start_transcode.configure(state="disabled", text="Transcoding..."))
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
            
            self.after(0, lambda: self.btn_start_transcode.configure(state="normal", text="Start Transcoding"))
        
        loop.run_until_complete(run())
        loop.close()
        
        end_time = datetime.datetime.now()
        duration = end_time - start_time
        duration_str = str(duration).split('.')[0]
        
        # Show completion popup
        msg = f"✅ Transcoding Complete!\n\n📁 Saved to:\n{self.output_dir}\n\n📄 File created:\n  • {output_filename}\n\n⏱️ Time elapsed: {duration_str}"
        self.after(0, lambda: CTkMessagebox(title="Task Complete", message=msg, icon="check"))

    def start_subtitle_gen(self):
        if not self.current_file_path:
            self.log("❌ Please select a file first!")
            return
        
        api_key = self.api_key_entry.get()
        if not api_key:
            self.log("❌ Please enter API Key!")
            return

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

        loop.run_until_complete(run())
        loop.close()
        
        if subtitle_generated:
            end_time = datetime.datetime.now()
            duration_str = str(end_time - start_time).split('.')[0]
            
            msg = f"✅ Subtitle Generation Complete!\n\n🎬 Video: {os.path.basename(self.current_file_path)}\n\n⏱️ Time elapsed: {duration_str}\n\n📝 You can now save or burn the subtitles."
            self.after(0, lambda: CTkMessagebox(title="Task Complete", message=msg, icon="check"))

    def burn_subtitles(self):
        content = self.sub_preview.get("0.0", "end")
        if len(content) < 10:
            self.log("❌ No subtitle content to burn!")
            return
            
        self.log("🔥 Burning subtitles to video...")
        
        # Save temp subtitle file
        temp_srt = self.current_file_path + ".temp.srt"
        with open(temp_srt, "w", encoding="utf-8") as f:
            f.write(content)
            
        threading.Thread(target=self._run_burn, args=(temp_srt,), daemon=True).start()

    def _run_burn(self, subtitle_path):
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        start_time = datetime.datetime.now()
        output_filename = "subbed_" + os.path.basename(self.current_file_path)
        
        async def run():
            # Use default settings for burning or get from transcode tab?
            # For now, let's use safe defaults: H.264 NVENC, Quality 23
            output_path = os.path.join(self.output_dir, output_filename)
            
            async for update in self.transcoder.start_transcode(
                self.current_file_path,
                output_path,
                codec="h264_nvenc",
                quality=23,
                burn_subtitle=True,
                subtitle_path=subtitle_path
            ):
                if update['type'] == 'log':
                    self.after(0, self.log, update['data'])
                elif update['type'] == 'complete':
                    self.after(0, self.log, f"✅ {update['data']}")
                    # Clean up temp file
                    if os.path.exists(subtitle_path):
                        os.remove(subtitle_path)
        
        loop.run_until_complete(run())
        loop.close()
        
        end_time = datetime.datetime.now()
        duration_str = str(end_time - start_time).split('.')[0]
        
        msg = f"✅ Subtitle Burn Complete!\n\n📁 Saved to:\n{self.output_dir}\n\n📄 File created:\n  • {output_filename}\n\n⏱️ Time elapsed: {duration_str}"
        self.after(0, lambda: CTkMessagebox(title="Task Complete", message=msg, icon="check"))

    def create_gif_frame(self):
        frame = ctk.CTkFrame(self.content_container, fg_color="transparent")
        self.frames["gif"] = frame
        frame.grid_columnconfigure(0, weight=1)
        
        lbl = ctk.CTkLabel(frame, text="🖼️ GIF Maker", font=ctk.CTkFont(size=18, weight="bold"))
        lbl.grid(row=0, column=0, sticky="w", pady=(0, 20))
        
        # Settings
        settings_frame = ctk.CTkFrame(frame, fg_color="transparent")
        settings_frame.grid(row=1, column=0, sticky="ew", pady=10)
        
        ctk.CTkLabel(settings_frame, text="FPS:", font=ctk.CTkFont(size=12)).grid(row=0, column=0, sticky="w", padx=10)
        self.gif_fps_var = ctk.StringVar(value="15")
        ctk.CTkEntry(settings_frame, textvariable=self.gif_fps_var, width=100).grid(row=0, column=1, sticky="w", padx=10)
        
        ctk.CTkLabel(settings_frame, text="Width (px):", font=ctk.CTkFont(size=12)).grid(row=0, column=2, sticky="w", padx=10)
        self.gif_width_var = ctk.StringVar(value="480")
        ctk.CTkEntry(settings_frame, textvariable=self.gif_width_var, width=100).grid(row=0, column=3, sticky="w", padx=10)
        
        # Convert Button
        ctk.CTkButton(frame, text="🚀 Convert to GIF", height=40, fg_color="purple", 
                     font=ctk.CTkFont(size=14, weight="bold"), 
                     command=self.start_gif_conversion).grid(row=2, column=0, sticky="ew", pady=30)

    def create_merge_frame(self):
        frame = ctk.CTkFrame(self.content_container, fg_color="transparent")
        self.frames["merge"] = frame
        frame.grid_columnconfigure(0, weight=1)
        frame.grid_rowconfigure(1, weight=1)
        
        lbl = ctk.CTkLabel(frame, text="🔗 Video Merger", font=ctk.CTkFont(size=18, weight="bold"))
        lbl.grid(row=0, column=0, sticky="w", pady=(0, 20))
        
        # Video list display
        list_frame = ctk.CTkFrame(frame)
        list_frame.grid(row=1, column=0, sticky="nsew", pady=10)
        list_frame.grid_columnconfigure(0, weight=1)
        list_frame.grid_rowconfigure(0, weight=1)
        
        self.merge_listbox = ctk.CTkTextbox(list_frame, height=300, font=ctk.CTkFont(family="Consolas", size=11))
        self.merge_listbox.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        self.merge_listbox.insert("0.0", "No videos added\n")
        self.merge_listbox.configure(state="disabled")
        
        # Control buttons
        btn_frame = ctk.CTkFrame(frame, fg_color="transparent")
        btn_frame.grid(row=2, column=0, sticky="ew", pady=10)
        
        ctk.CTkButton(btn_frame, text="➕ Add Videos", command=self.add_videos_to_merge).grid(row=0, column=0, padx=5, sticky="ew")
        ctk.CTkButton(btn_frame, text="🗑️ Clear List", fg_color="red", command=self.clear_merge_list).grid(row=0, column=1, padx=5, sticky="ew")
        ctk.CTkButton(btn_frame, text="Remove Last", command=self.remove_last_video).grid(row=0, column=2, padx=5, sticky="ew")
        
        # Start merge button
        ctk.CTkButton(frame, text="🔗 Start Merging", height=45, fg_color="green", 
                     font=ctk.CTkFont(size=15, weight="bold"), 
                     command=self.start_video_merge).grid(row=3, column=0, sticky="ew", pady=20)

    # === GIF Conversion Methods ===
    
    def start_gif_conversion(self):
        if not self.current_file_path:
            CTkMessagebox(title="Error", message="Please select a video file first!", icon="cancel")
            return
        
        try:
            fps = int(self.gif_fps_var.get())
            width = int(self.gif_width_var.get())
        except ValueError:
            CTkMessagebox(title="Error", message="FPS and Width must be integers!", icon="cancel")
            return
        
        self.log(f"🖼️ Starting GIF conversion (FPS={fps}, Width={width})...")
        threading.Thread(target=self._run_gif_conversion, args=(fps, width), daemon=True).start()
    
    def _run_gif_conversion(self, fps, width):
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            start_time = datetime.datetime.now()
            
            async def run():
                async for update in self.transcoder.convert_to_gif(self.current_file_path, self.output_dir, fps=fps, width=width):
                    if update['type'] == 'log':
                        self.after(0, self.log, update['data'])
            
            loop.run_until_complete(run())
            loop.close()
            
            duration = str(datetime.datetime.now() - start_time).split('.')[0]
            msg = f"✅ GIF Conversion Complete!\n\n📁 {self.output_dir}\n⏱️ {duration}"
            self.after(0, lambda: CTkMessagebox(title="Success", message=msg, icon="check"))
        except Exception as e:
            self.after(0, lambda: CTkMessagebox(title="Error", message=f"GIF conversion failed:\n{str(e)}", icon="cancel"))
    
    # === Video Merge Methods ===
    
    def add_videos_to_merge(self):
        file_paths = filedialog.askopenfilenames(
            title="Select Videos to Merge",
            filetypes=[("Video files", "*.mp4 *.mkv *.avi *.mov *.flv *.wmv"), ("All files", "*.*")]
        )
        if file_paths:
            for path in file_paths:
                self.merge_video_list.append(path)
            self.update_merge_listbox()
            self.log(f"Added {len(file_paths)} video(s) to merge list")
    
    def clear_merge_list(self):
        self.merge_video_list = []
        self.update_merge_listbox()
        self.log("Merge list cleared")
    
    def remove_last_video(self):
        if self.merge_video_list:
            removed = self.merge_video_list.pop()
            self.update_merge_listbox()
            self.log(f"Removed: {os.path.basename(removed)}")
        else:
            CTkMessagebox(title="Info", message="List is empty", icon="info")
    
    def update_merge_listbox(self):
        self.merge_listbox.configure(state="normal")
        self.merge_listbox.delete("0.0", "end")
        if not self.merge_video_list:
            self.merge_listbox.insert("0.0", "No videos added\n")
        else:
            for i, path in enumerate(self.merge_video_list, 1):
                self.merge_listbox.insert("end", f"{i}. {os.path.basename(path)}\n")
                self.merge_listbox.insert("end", f"   {path}\n\n")
        self.merge_listbox.configure(state="disabled")
    
    def start_video_merge(self):
        if len(self.merge_video_list) < 2:
            CTkMessagebox(title="Error", message="Please add at least 2 videos to merge!", icon="cancel")
            return
        
        self.log(f"🔗 Starting merge of {len(self.merge_video_list)} videos...")
        threading.Thread(target=self._run_video_merge, daemon=True).start()
    
    def _run_video_merge(self):
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            start_time = datetime.datetime.now()
            
            async def run():
                async for update in self.transcoder.merge_videos(self.merge_video_list, self.output_dir):
                    if update['type'] == 'log':
                        self.after(0, self.log, update['data'])
            
            loop.run_until_complete(run())
            loop.close()
            
            duration = str(datetime.datetime.now() - start_time).split('.')[0]
            msg = f"✅ Video Merge Complete!\n\n📁 {self.output_dir}\n⏱️ {duration}"
            self.after(0, lambda: CTkMessagebox(title="Success", message=msg, icon="check"))
        except Exception as e:
            self.after(0, lambda: CTkMessagebox(title="Error", message=f"Video merge failed:\n{str(e)}", icon="cancel"))

if __name__ == "__main__":
    app = App()
    app.mainloop()
