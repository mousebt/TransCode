"""
顶部工具栏模块
"""
import customtkinter as ctk
from PIL import Image
import os


class Toolbar(ctk.CTkFrame):
    """工具栏类"""
    
    def __init__(self, parent):
        super().__init__(parent, height=60, fg_color="#2C3E50", corner_radius=15, border_width=0) # 去掉边框，使用深色背景
        self.parent = parent
        self.pack_propagate(False)
        
        self.icons = {}
        self.load_icons()
        
        self.create_widgets()
        
    def load_icons(self):
        """加载图标"""
        icon_dir = os.path.join(os.getcwd(), "assets", "icons")
        if not os.path.exists(icon_dir):
            return
            
        icon_map = {
            "start": "start.png",
            "pause": "pause.png",
            "stop": "stop.png",
            "clear": "clear.png",
            "settings": "settings.png"
        }
        
        for name, filename in icon_map.items():
            try:
                path = os.path.join(icon_dir, filename)
                if os.path.exists(path):
                    img = Image.open(path)
                    self.icons[name] = ctk.CTkImage(light_image=img, dark_image=img, size=(32, 32))
            except Exception as e:
                print(f"Error loading icon {filename}: {e}")
    
    def create_widgets(self):
        """创建控件"""
        # 左侧：标题
        title_label = ctk.CTkLabel(
            self,
            text="🎬 NVENC Transcoder Pro",
            font=ctk.CTkFont(family="Microsoft YaHei UI", size=20, weight="bold"),
            text_color="#FFFFFF" # 白色文字
        )
        title_label.pack(side="left", padx=20)
        
        # 右侧：控制按钮
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(side="right", padx=20)
        
        self.btn_start = ctk.CTkButton(
            btn_frame,
            text="",
            image=self.icons.get("start"),
            width=50,
            height=50,
            fg_color="transparent",  # 透明
            hover_color="#2ECC71",   # 悬停变绿
            command=self.parent.start_processing
        )
        self.btn_start.pack(side="left", padx=5)
        
        self.btn_pause = ctk.CTkButton(
            btn_frame,
            text="",
            image=self.icons.get("pause"),
            width=50,
            height=50,
            fg_color="transparent",  # 透明
            border_width=0,          # 去掉边框
            hover_color="#F1C40F",   # 悬停变黄
            command=self.parent.pause_processing,
            state="disabled"
        )
        self.btn_pause.pack(side="left", padx=5)
        
        self.btn_stop = ctk.CTkButton(
            btn_frame,
            text="",
            image=self.icons.get("stop"),
            width=50,
            height=50,
            fg_color="transparent",  # 透明
            border_width=0,          # 去掉边框
            hover_color="#E74C3C",   # 悬停变红
            command=self.parent.stop_processing,
            state="disabled"
        )
        self.btn_stop.pack(side="left", padx=5)
        
        self.btn_clear = ctk.CTkButton(
            btn_frame,
            text="",
            image=self.icons.get("clear"),
            width=50,
            height=50,
            fg_color="transparent",  # 透明
            border_width=0,          # 去掉边框
            hover_color="#95A5A6",   # 悬停变灰
            command=self.parent.clear_completed
        )
        self.btn_clear.pack(side="left", padx=5)

        # 设置按钮
        self.btn_settings = ctk.CTkButton(
            btn_frame,
            text="",
            image=self.icons.get("settings"),
            width=50,
            height=50,
            fg_color="transparent",  # 透明
            border_width=0,          # 去掉边框
            hover_color="#3498DB",   # 悬停变蓝
            command=self.parent.open_settings
        )
        self.btn_settings.pack(side="left", padx=5)
    
    def set_processing_state(self, is_processing):
        """设置处理状态"""
        if is_processing:
            self.btn_start.configure(state="disabled")
            self.btn_pause.configure(state="normal")
            self.btn_stop.configure(state="normal")
            self.btn_clear.configure(state="disabled")  # 处理时禁用清空
            self.btn_settings.configure(state="disabled")  # 处理时禁用设置
        else:
            self.btn_start.configure(state="normal")
            self.btn_pause.configure(state="disabled")
            self.btn_stop.configure(state="disabled")
            self.btn_clear.configure(state="normal")  # 完成后启用清空
            self.btn_settings.configure(state="normal")  # 完成后启用设置
