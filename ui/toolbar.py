"""
顶部工具栏模块
"""
import customtkinter as ctk


class Toolbar(ctk.CTkFrame):
    """工具栏类"""
    
    def __init__(self, parent):
        super().__init__(parent, height=60, fg_color="#2b2b2b")
        self.parent = parent
        self.pack_propagate(False)
        
        self.create_widgets()
    
    def create_widgets(self):
        """创建控件"""
        # 左侧：标题
        title_label = ctk.CTkLabel(
            self,
            text="🎬 NVENC Transcoder Pro",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        title_label.pack(side="left", padx=20)
        
        # 右侧：控制按钮
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(side="right", padx=20)
        
        self.btn_start = ctk.CTkButton(
            btn_frame,
            text="▶️ 开始",
            width=100,
            height=35,
            fg_color="#28a745",
            hover_color="#218838",
            command=self.parent.start_processing
        )
        self.btn_start.pack(side="left", padx=5)
        
        self.btn_pause = ctk.CTkButton(
            btn_frame,
            text="⏸ 暂停",
            width=100,
            height=35,
            fg_color="#ffc107",
            hover_color="#e0a800",
            command=self.parent.pause_processing,
            state="disabled"
        )
        self.btn_pause.pack(side="left", padx=5)
        
        self.btn_stop = ctk.CTkButton(
            btn_frame,
            text="⏹ 停止",
            width=100,
            height=35,
            fg_color="#dc3545",
            hover_color="#c82333",
            command=self.parent.stop_processing,
            state="disabled"
        )
        self.btn_stop.pack(side="left", padx=5)
        
        self.btn_clear = ctk.CTkButton(
            btn_frame,
            text="🗑️ 清空",
            width=100,
            height=35,
            fg_color="#6c757d",
            hover_color="#5a6268",
            command=self.parent.clear_completed
        )
        self.btn_clear.pack(side="left", padx=5)

        # 设置按钮
        self.btn_settings = ctk.CTkButton(
            btn_frame,
            text="⚙️ 设置",
            width=100,
            height=35,
            fg_color="#17a2b8",
            hover_color="#138496",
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
