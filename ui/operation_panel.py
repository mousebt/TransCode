"""
左侧操作面板模块
"""
import customtkinter as ctk


class OperationPanel(ctk.CTkFrame):
    """操作面板类"""
    
    def __init__(self, parent, main_window):
        super().__init__(parent, width=280, fg_color="#2b2b2b")
        self.main_window = main_window
        self.grid_propagate(False)
        
        # 分类数据
        self.categories = {
            "🎬 视频": {
                "expanded": True,
                "operations": [
                    ("单视频转码", "单视频转码"),
                    ("批量转码", "批量转码"),
                    ("视频分割", "视频分割"),
                    ("视频合并", "视频合并"),
                    ("视频裁剪", "视频裁剪"),
                    ("视频旋转", "视频旋转"),
                    ("添加水印", "添加水印"),
                ]
            },
            "🎵 音频": {
                "expanded": False,
                "operations": [
                    ("音频提取", "音频提取"),
                    ("音频合并", "音频合并"),
                    ("音频标准化", "音频标准化"),
                    ("音频转换", "音频转换"),
                    ("音频剪辑", "音频剪辑"),
                ]
            },
            "🖼️ 图片": {
                "expanded": False,
                "operations": [
                    ("视频转GIF", "视频转GIF"),
                    ("视频截图", "视频截图"),
                    ("批量截图", "批量截图"),
                    ("图片序列转视频", "图片序列转视频"),
                ]
            },
            "📝 字幕": {
                "expanded": False,
                "operations": [
                    ("AI字幕生成", "AI字幕生成"),
                    ("字幕烧录", "字幕烧录"),
                    ("字幕提取", "字幕提取"),
                    ("字幕翻译", "字幕翻译"),
                ]
            }
        }
        
        self.operation_buttons = {}
        self.category_frames = {}
        
        self.create_widgets()
    
    def create_widgets(self):
        """创建控件"""
        # 标题
        title = ctk.CTkLabel(
            self,
            text="📋 功能分类",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        title.pack(pady=20)
        
        # 创建可滚动框架
        scroll_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        scroll_frame.pack(fill="both", expand=True, padx=10)
        
        # 创建分类和子功能
        for category_name, category_data in self.categories.items():
            self.create_category(scroll_frame, category_name, category_data)
    
    def create_category(self, parent, category_name, category_data):
        """创建一个分类及其子功能"""
        # 分类容器
        category_container = ctk.CTkFrame(parent, fg_color="transparent")
        category_container.pack(fill="x", pady=5)
        
        # 分类标题按钮
        category_btn = ctk.CTkButton(
            category_container,
            text=f"{'▼' if category_data['expanded'] else '▶'} {category_name}",
            width=250,
            height=40,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#3a3a3a",
            hover_color="#4a4a4a",
            anchor="w",
            command=lambda: self.toggle_category(category_name)
        )
        category_btn.pack(fill="x")
        
        # 子功能容器
        operations_frame = ctk.CTkFrame(category_container, fg_color="transparent")
        if category_data['expanded']:
            operations_frame.pack(fill="x", pady=(5, 0))
        
        # 保存引用
        self.category_frames[category_name] = {
            'button': category_btn,
            'frame': operations_frame,
            'expanded': category_data['expanded']
        }
        
        # 创建子功能按钮
        for op_text, op_name in category_data['operations']:
            op_btn = ctk.CTkButton(
                operations_frame,
                text=f"  • {op_text}",
                width=240,
                height=35,
                font=ctk.CTkFont(size=13),
                fg_color="#2b2b2b" if op_name != "单视频转码" else "#0066CC",
                hover_color="#3a3a3a",
                anchor="w",
                command=lambda op=op_name: self.select_operation(op)
            )
            op_btn.pack(fill="x", pady=2, padx=(10, 0))
            self.operation_buttons[op_name] = op_btn
    
    def toggle_category(self, category_name):
        """展开/折叠分类"""
        category = self.category_frames[category_name]
        
        if category['expanded']:
            # 折叠
            category['frame'].pack_forget()
            category['button'].configure(text=f"▶ {category_name}")
            category['expanded'] = False
        else:
            # 展开
            category['frame'].pack(fill="x", pady=(5, 0))
            category['button'].configure(text=f"▼ {category_name}")
            category['expanded'] = True
    
    def select_operation(self, operation):
        """选择操作"""
        # 更新按钮颜色
        for op_name, btn in self.operation_buttons.items():
            if op_name == operation:
                btn.configure(fg_color="#0066CC")
            else:
                btn.configure(fg_color="#2b2b2b")
        
        # 通知主窗口
        self.main_window.select_operation(operation)
        
        # 触发添加任务（打开配置窗口）
        self.trigger_add_task(operation)
    
    def trigger_add_task(self, operation):
        """触发添加任务"""
        # 导入功能模块并调用
        try:
            if operation in ["单视频转码", "批量转码"]:
                from features.video.transcode import TranscodeFeature
                feature = TranscodeFeature(self.main_window)
                feature.show_config_dialog()
            elif operation == "视频分割":
                from features.video.split import SplitFeature
                feature = SplitFeature(self.main_window)
                feature.show_config_dialog()
            elif operation == "视频合并":
                from features.video.merge import MergeFeature
                feature = MergeFeature(self.main_window)
                feature.show_config_dialog()
            elif operation == "视频裁剪":
                from features.video.crop import CropFeature
                feature = CropFeature(self.main_window)
                feature.show_config_dialog()
            elif operation == "视频旋转":
                from features.video.rotate import RotateFeature
                feature = RotateFeature(self.main_window)
                feature.show_config_dialog()
            elif operation == "添加水印":
                from features.video.watermark import WatermarkFeature
                feature = WatermarkFeature(self.main_window)
                feature.show_config_dialog()
            # --- 音频功能 ---
            elif operation == "音频提取":
                from features.audio.extract import AudioExtractFeature
                feature = AudioExtractFeature(self.main_window)
                feature.show_config_dialog()
            elif operation == "音频合并":
                from features.audio.merge import AudioMergeFeature
                feature = AudioMergeFeature(self.main_window)
                feature.show_config_dialog()
            elif operation == "音频标准化":
                from features.audio.normalize import AudioNormalizeFeature
                feature = AudioNormalizeFeature(self.main_window)
                feature.show_config_dialog()
            elif operation == "音频转换":
                from features.audio.convert import AudioConvertFeature
                feature = AudioConvertFeature(self.main_window)
                feature.show_config_dialog()
            elif operation == "音频剪辑":
                from features.audio.cut import AudioCutFeature
                feature = AudioCutFeature(self.main_window)
                feature.show_config_dialog()
            # --- 图片功能 ---
            elif operation == "视频转GIF":
                from features.image.gif import VideoToGifFeature
                feature = VideoToGifFeature(self.main_window)
                feature.show_config_dialog()
            elif operation == "视频截图":
                from features.image.snapshot import VideoSnapshotFeature
                feature = VideoSnapshotFeature(self.main_window)
                feature.show_config_dialog()
            elif operation == "批量截图":
                from features.image.batch_snapshot import BatchSnapshotFeature
                feature = BatchSnapshotFeature(self.main_window)
                feature.show_config_dialog()
            elif operation == "图片序列转视频":
                from features.image.img2video import ImgToVideoFeature
                feature = ImgToVideoFeature(self.main_window)
                feature.show_config_dialog()
            else:
                from CTkMessagebox import CTkMessagebox
                CTkMessagebox(
                    master=self.main_window,
                    title="提示",
                    message=f"功能 '{operation}' 开发中...",
                    icon="info"
                )
        except ImportError as e:
            from CTkMessagebox import CTkMessagebox
            CTkMessagebox(
                master=self.main_window,
                title="提示",
                message=f"功能 '{operation}' 模块未实现",
                icon="warning"
            )
            
    def set_enabled(self, enabled):
        """设置是否启用"""
        state = "normal" if enabled else "disabled"
        
        # 禁用/启用分类按钮
        for category in self.category_frames.values():
            category['button'].configure(state=state)
            
        # 禁用/启用操作按钮
        for btn in self.operation_buttons.values():
            btn.configure(state=state)
