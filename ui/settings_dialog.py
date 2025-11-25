"""
全局设置对话框模块
"""
import customtkinter as ctk
from tkinter import filedialog
from CTkMessagebox import CTkMessagebox
import json
import os

class SettingsDialog(ctk.CTkToplevel):
    """全局设置对话框"""
    
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.title("全局设置")
        self.geometry("700x600")
        
        # 居中
        self.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() - 700) // 2
        y = parent.winfo_y() + (parent.winfo_height() - 600) // 2
        self.geometry(f"700x600+{x}+{y}")
        self.transient(parent)
        self.grab_set()
        
        self.create_widgets()
        self.load_current_settings()
        
    def create_widgets(self):
        """创建控件"""
        # 选项卡视图
        self.tab_view = ctk.CTkTabview(self)
        self.tab_view.pack(fill="both", expand=True, padx=10, pady=10)
        
        self.tab_general = self.tab_view.add("常规设置")
        self.tab_transcode = self.tab_view.add("转码设置")
        self.tab_download = self.tab_view.add("下载设置")
        self.tab_paths = self.tab_view.add("路径设置")
        self.tab_api = self.tab_view.add("API设置")
        
        # --- 常规设置 ---
        self.create_general_tab()
        
        # --- 转码设置 ---
        self.create_transcode_tab()
        
        # --- 下载设置 ---
        self.create_download_tab()
        
        # --- 路径设置 ---
        self.create_paths_tab()
        
        # --- API设置 ---
        self.create_api_tab()
        
        # 底部按钮
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(fill="x", pady=10, padx=20)
        
        ctk.CTkButton(btn_frame, text="保存", fg_color="green", command=self.save_settings).pack(side="right", padx=10)
        ctk.CTkButton(btn_frame, text="取消", fg_color="gray", command=self.destroy).pack(side="right", padx=10)

    def create_general_tab(self):
        """常规设置页"""
        frame = self.tab_general
        
        # 语言
        ctk.CTkLabel(frame, text="界面语言:").grid(row=0, column=0, padx=10, pady=10, sticky="w")
        self.lang_var = ctk.StringVar(value="zh")
        ctk.CTkOptionMenu(frame, variable=self.lang_var, values=["zh", "en"]).grid(row=0, column=1, padx=10, pady=10, sticky="w")
        
        # 主题风格
        ctk.CTkLabel(frame, text="界面风格:").grid(row=1, column=0, padx=10, pady=10, sticky="w")
        self.theme_var = ctk.StringVar(value="Dark")
        ctk.CTkOptionMenu(frame, variable=self.theme_var, values=["Dark", "Light", "System"]).grid(row=1, column=1, padx=10, pady=10, sticky="w")
        
        # 视频分割最大数量
        ctk.CTkLabel(frame, text="视频分割最大数量:").grid(row=2, column=0, padx=10, pady=10, sticky="w")
        self.max_split_var = ctk.StringVar(value="10")
        ctk.CTkEntry(frame, textvariable=self.max_split_var, width=100).grid(row=2, column=1, padx=10, pady=10, sticky="w")

    def create_transcode_tab(self):
        """转码设置页"""
        frame = self.tab_transcode
        frame.grid_columnconfigure(0, weight=1)
        frame.grid_columnconfigure(1, weight=1)
        
        # 分辨率列表
        ctk.CTkLabel(frame, text="分辨率列表 (每行一个):").grid(row=0, column=0, padx=10, pady=5, sticky="w")
        self.resolutions_text = ctk.CTkTextbox(frame, height=200)
        self.resolutions_text.grid(row=1, column=0, padx=10, pady=5, sticky="nsew")
        
        # 编码器列表
        ctk.CTkLabel(frame, text="编码器列表 (每行一个):").grid(row=0, column=1, padx=10, pady=5, sticky="w")
        self.codecs_text = ctk.CTkTextbox(frame, height=200)
        self.codecs_text.grid(row=1, column=1, padx=10, pady=5, sticky="nsew")
        
        ctk.CTkLabel(frame, text="提示: 格式为 '值 (显示名称)' 或仅 '值'", text_color="gray", font=ctk.CTkFont(size=11)).grid(row=2, column=0, columnspan=2, pady=10)

    def create_download_tab(self):
        """下载设置页"""
        frame = self.tab_download
        frame.grid_columnconfigure(1, weight=1)
        
        # 代理设置
        ctk.CTkLabel(frame, text="默认代理设置", font=ctk.CTkFont(size=14, weight="bold")).grid(row=0, column=0, columnspan=3, padx=10, pady=(20, 10), sticky="w")
        
        ctk.CTkLabel(frame, text="代理地址:").grid(row=1, column=0, padx=10, pady=10, sticky="w")
        self.proxy_entry = ctk.CTkEntry(frame, placeholder_text="例如: socks5://127.0.0.1:1080")
        self.proxy_entry.grid(row=1, column=1, padx=10, pady=10, sticky="ew")
        
        ctk.CTkLabel(frame, text="支持 HTTP/HTTPS/SOCKS5", text_color="gray", font=ctk.CTkFont(size=11)).grid(row=2, column=1, padx=10, sticky="w")
        
        # 常用代理预设
        ctk.CTkLabel(frame, text="常用代理预设:", font=ctk.CTkFont(size=12, weight="bold")).grid(row=3, column=0, padx=10, pady=(20, 5), sticky="w")
        
        presets_frame = ctk.CTkFrame(frame, fg_color="transparent")
        presets_frame.grid(row=4, column=0, columnspan=3, padx=10, pady=5, sticky="ew")
        
        def set_proxy(proxy_url):
            self.proxy_entry.delete(0, "end")
            self.proxy_entry.insert(0, proxy_url)
        
        ctk.CTkButton(presets_frame, text="Clash HTTP (7890)", width=150, 
                     command=lambda: set_proxy("http://127.0.0.1:7890")).pack(side="left", padx=5, pady=5)
        ctk.CTkButton(presets_frame, text="Clash SOCKS5 (7891)", width=150,
                     command=lambda: set_proxy("socks5://127.0.0.1:7891")).pack(side="left", padx=5, pady=5)
        ctk.CTkButton(presets_frame, text="V2Ray HTTP (10809)", width=150,
                     command=lambda: set_proxy("http://127.0.0.1:10809")).pack(side="left", padx=5, pady=5)
        
        # 下载选项
        ctk.CTkLabel(frame, text="默认下载选项", font=ctk.CTkFont(size=14, weight="bold")).grid(row=5, column=0, columnspan=3, padx=10, pady=(20, 10), sticky="w")
        
        self.default_subtitle_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(frame, text="默认下载字幕", variable=self.default_subtitle_var).grid(row=6, column=0, columnspan=2, padx=10, pady=5, sticky="w")
        
        self.default_playlist_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(frame, text="默认下载播放列表", variable=self.default_playlist_var).grid(row=7, column=0, columnspan=2, padx=10, pady=5, sticky="w")

    def create_paths_tab(self):
        """路径设置页"""
        frame = self.tab_paths
        frame.grid_columnconfigure(1, weight=1)
        
        # 默认输入目录
        ctk.CTkLabel(frame, text="默认输入目录:").grid(row=0, column=0, padx=10, pady=10, sticky="w")
        self.input_dir_entry = ctk.CTkEntry(frame)
        self.input_dir_entry.grid(row=0, column=1, padx=10, pady=10, sticky="ew")
        ctk.CTkButton(frame, text="浏览", width=60, command=lambda: self.browse_dir(self.input_dir_entry)).grid(row=0, column=2, padx=10, pady=10)
        
        # 默认输出目录
        ctk.CTkLabel(frame, text="默认输出目录:").grid(row=1, column=0, padx=10, pady=10, sticky="w")
        self.output_dir_entry = ctk.CTkEntry(frame)
        self.output_dir_entry.grid(row=1, column=1, padx=10, pady=10, sticky="ew")
        ctk.CTkButton(frame, text="浏览", width=60, command=lambda: self.browse_dir(self.output_dir_entry)).grid(row=1, column=2, padx=10, pady=10)

    def create_api_tab(self):
        """API设置页"""
        frame = self.tab_api
        frame.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(frame, text="OpenAI / Groq API Key:").grid(row=0, column=0, padx=10, pady=10, sticky="w")
        self.api_key_entry = ctk.CTkEntry(frame, show="*")
        self.api_key_entry.grid(row=0, column=1, padx=10, pady=10, sticky="ew")
        
        ctk.CTkLabel(frame, text="用于 AI 字幕生成功能", text_color="gray", font=ctk.CTkFont(size=11)).grid(row=1, column=1, padx=10, sticky="w")

    def browse_dir(self, entry_widget):
        """浏览文件夹"""
        path = filedialog.askdirectory(parent=self)
        if path:
            entry_widget.delete(0, "end")
            entry_widget.insert(0, path)

    def load_current_settings(self):
        """加载当前设置"""
        config = self.parent.config
        
        self.lang_var.set(config.get("language", "zh"))
        self.theme_var.set(config.get("theme", "Dark"))
        self.max_split_var.set(str(config.get("max_split_segments", 10)))
        
        self.input_dir_entry.insert(0, config.get("default_input_dir", ""))
        self.output_dir_entry.insert(0, config.get("output_dir", "E:\\OUTPUT"))
        self.api_key_entry.insert(0, config.get("api_key", ""))
        
        # 加载列表
        resolutions = config.get("default_resolutions", [])
        self.resolutions_text.insert("0.0", "\n".join(resolutions))
        
        codecs = config.get("default_codecs", [])
        self.codecs_text.insert("0.0", "\n".join(codecs))
        
        # 加载下载设置
        self.proxy_entry.insert(0, config.get("default_proxy", ""))
        self.default_subtitle_var.set(config.get("default_download_subtitle", False))
        self.default_playlist_var.set(config.get("default_download_playlist", False))

    def save_settings(self):
        """保存设置"""
        try:
            # 解析列表
            resolutions = [line.strip() for line in self.resolutions_text.get("0.0", "end").split("\n") if line.strip()]
            codecs = [line.strip() for line in self.codecs_text.get("0.0", "end").split("\n") if line.strip()]
            
            new_config = {
                "language": self.lang_var.get(),
                "theme": self.theme_var.get(),
                "max_split_segments": int(self.max_split_var.get()),
                "default_input_dir": self.input_dir_entry.get(),
                "output_dir": self.output_dir_entry.get(),
                "api_key": self.api_key_entry.get(),
                "default_resolutions": resolutions,
                "default_codecs": codecs,
                "default_proxy": self.proxy_entry.get(),
                "default_download_subtitle": self.default_subtitle_var.get(),
                "default_download_playlist": self.default_playlist_var.get()
            }
            
            # 更新主程序配置
            self.parent.update_config(new_config)
            
            CTkMessagebox(master=self, title="成功", message="设置已保存！部分设置可能需要重启生效。", icon="check")
            self.destroy()
            
        except ValueError:
            CTkMessagebox(master=self, title="错误", message="输入格式不正确", icon="cancel")
