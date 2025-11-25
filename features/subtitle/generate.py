"""
AI字幕生成功能模块
"""
import customtkinter as ctk
from tkinter import filedialog
from CTkMessagebox import CTkMessagebox
import os

class SubtitleGenerateFeature:
    """AI字幕生成功能类"""
    
    def __init__(self, app):
        self.app = app
    
    def show_config_dialog(self):
        """显示配置对话框"""
        self.window = ctk.CTkToplevel(self.app)
        self.window.title("配置AI字幕生成")
        self.window.geometry("600x500")
        
        # 居中显示
        self.window.update_idletasks()
        x = self.app.winfo_x() + (self.app.winfo_width() - 600) // 2
        y = self.app.winfo_y() + (self.app.winfo_height() - 500) // 2
        self.window.geometry(f"600x500+{x}+{y}")
        self.window.transient(self.app)
        self.window.grab_set()
        
        # 1. 视频文件
        ctk.CTkLabel(self.window, text="1. 选择视频文件", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=20, pady=(20, 5))
        
        file_frame = ctk.CTkFrame(self.window, fg_color="transparent")
        file_frame.pack(fill="x", padx=20)
        
        self.file_label = ctk.CTkLabel(file_frame, text="未选择文件", text_color="gray", anchor="w")
        self.file_label.pack(side="left", fill="x", expand=True)
        
        ctk.CTkButton(file_frame, text="浏览...", width=80, command=self.select_file).pack(side="right")
        
        # 2. API 设置
        ctk.CTkLabel(self.window, text="2. API 设置", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=20, pady=(20, 5))
        
        api_frame = ctk.CTkFrame(self.window, fg_color="transparent")
        api_frame.pack(fill="x", padx=20)
        
        # Provider
        ctk.CTkLabel(api_frame, text="服务提供商:").grid(row=0, column=0, sticky="w", pady=5)
        self.provider_var = ctk.StringVar(value=self.app.config.get("subtitle_provider", "openai"))
        self.provider_combo = ctk.CTkComboBox(
            api_frame, 
            values=["openai", "groq"],
            variable=self.provider_var,
            command=self.on_provider_change
        )
        self.provider_combo.grid(row=0, column=1, sticky="ew", padx=10, pady=5)
        
        # API Key
        ctk.CTkLabel(api_frame, text="API Key:").grid(row=1, column=0, sticky="w", pady=5)
        self.api_key_var = ctk.StringVar(value=self.app.config.get(f"api_key_{self.provider_var.get()}", ""))
        self.api_key_entry = ctk.CTkEntry(api_frame, textvariable=self.api_key_var, width=300, show="*")
        self.api_key_entry.grid(row=1, column=1, sticky="ew", padx=10, pady=5)
        
        # Base URL
        ctk.CTkLabel(api_frame, text="Base URL:").grid(row=2, column=0, sticky="w", pady=5)
        self.base_url_var = ctk.StringVar(value=self.app.config.get(f"base_url_{self.provider_var.get()}", ""))
        self.base_url_entry = ctk.CTkEntry(api_frame, textvariable=self.base_url_var, width=300, placeholder_text="可选，默认使用官方地址")
        self.base_url_entry.grid(row=2, column=1, sticky="ew", padx=10, pady=5)
        
        api_frame.grid_columnconfigure(1, weight=1)
        
        # 触发一次默认值设置
        if not self.base_url_var.get():
            self.update_default_base_url(self.provider_var.get())
        
        # 3. 选项
        ctk.CTkLabel(self.window, text="3. 选项", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=20, pady=(20, 5))
        
        opt_frame = ctk.CTkFrame(self.window, fg_color="transparent")
        opt_frame.pack(fill="x", padx=20)
        
        # 输出格式
        ctk.CTkLabel(opt_frame, text="输出格式:").grid(row=0, column=0, sticky="w", pady=5)
        self.format_var = ctk.StringVar(value="srt")
        self.format_combo = ctk.CTkComboBox(opt_frame, values=["srt", "vtt", "txt"], variable=self.format_var)
        self.format_combo.grid(row=0, column=1, sticky="ew", padx=10, pady=5)

        # 提示词 (Optional)
        ctk.CTkLabel(opt_frame, text="提示词 (可选):").grid(row=1, column=0, sticky="w", pady=5)
        self.prompt_entry = ctk.CTkEntry(opt_frame, placeholder_text="用于指导模型识别特定词汇")
        self.prompt_entry.grid(row=1, column=1, sticky="ew", padx=10, pady=5)
        
        opt_frame.grid_columnconfigure(1, weight=1)
        
        # 底部按钮
        btn_frame = ctk.CTkFrame(self.window, fg_color="transparent")
        btn_frame.pack(side="bottom", fill="x", pady=20, padx=20)
        
        ctk.CTkButton(btn_frame, text="确定生成", width=120, fg_color="#28a745", hover_color="#218838", command=self.confirm).pack(side="right", padx=10)
        ctk.CTkButton(btn_frame, text="取消", width=100, fg_color="#6c757d", hover_color="#5a6268", command=self.window.destroy).pack(side="right", padx=10)

    def select_file(self):
        initial_dir = self.app.config.get("default_input_dir", "")
        file = filedialog.askopenfilename(
            parent=self.window,
            initialdir=initial_dir,
            title="选择视频文件",
            filetypes=[("Video files", "*.mp4 *.mkv *.avi *.mov *.flv *.wmv"), ("All files", "*.*")]
        )
        if file:
            self.selected_file = file
            self.file_label.configure(text=os.path.basename(file), text_color="white")

    def on_provider_change(self, choice):
        # Load key and base_url for new provider
        key = self.app.config.get(f"api_key_{choice}", "")
        self.api_key_var.set(key)
        
        base_url = self.app.config.get(f"base_url_{choice}", "")
        if not base_url:
            self.update_default_base_url(choice)
        else:
            self.base_url_var.set(base_url)

    def update_default_base_url(self, provider):
        defaults = {
            "openai": "https://api.openai.com/v1",
            "groq": "https://api.groq.com/openai/v1"
        }
        self.base_url_var.set(defaults.get(provider, ""))

    def confirm(self):
        if not hasattr(self, 'selected_file'):
            CTkMessagebox(master=self.window, title="提示", message="请先选择文件！", icon="warning")
            return
            
        api_key = self.api_key_var.get().strip()
        if not api_key:
            CTkMessagebox(master=self.window, title="提示", message="请输入 API Key！", icon="warning")
            return
            
        provider = self.provider_var.get()
        base_url = self.base_url_var.get().strip()
        prompt = self.prompt_entry.get().strip()
        fmt = self.format_var.get()
        
        # Save config
        self.app.config["subtitle_provider"] = provider
        self.app.config[f"api_key_{provider}"] = api_key
        self.app.config[f"base_url_{provider}"] = base_url
        self.app.save_config()
        
        self.app.create_task_item(
            file_path=self.selected_file,
            operation="AI字幕生成",
            config={
                "api_key": api_key,
                "provider": provider,
                "base_url": base_url,
                "prompt": prompt,
                "format": fmt
            },
            description=f"AI生成字幕 ({provider}, {fmt})"
        )
        
        self.app.log(f"✅ 已添加AI字幕生成任务")
        self.window.destroy()
