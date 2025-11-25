"""
操作面板模块
"""
import customtkinter as ctk
from PIL import Image
import os


class OperationPanel(ctk.CTkFrame):
    """操作面板类"""
    
    def __init__(self, parent, main_window):
        super().__init__(parent, width=280, fg_color="#F1F5F9", corner_radius=0, border_width=0)
        self.main_window = main_window
        self.pack_propagate(False) # 固定宽度
        
        # 分类数据 - 统一使用柔和的蓝灰色配色
        self.categories = {
            "🎥 视频处理": {
                "expanded": True,
                "color": "#5B9BD5",
                "light_color": "#E8F1F8",
                "operations": [
                    ("单视频转码", "单视频转码"),
                    ("批量转码", "批量转码"),
                    ("视频分割", "视频分割"),
                    ("视频合并", "视频合并"),
                    ("视频裁剪", "视频裁剪"),
                    ("视频旋转", "视频旋转"),
                    ("指定大小压缩", "指定大小压缩"),
                    ("添加水印", "添加水印"),
                ]
            },
            "⚡ 视频下载": {
                "expanded": False,
                "color": "#5B9BD5",
                "light_color": "#E8F1F8",
                "operations": [
                    ("视频下载", "视频下载"),
                ]
            },
            "🎧 音频处理": {
                "expanded": False,
                "color": "#5B9BD5",
                "light_color": "#E8F1F8",
                "operations": [
                    ("音频提取", "音频提取"),
                    ("音频合并", "音频合并"),
                    ("音频标准化", "音频标准化"),
                    ("音频转换", "音频转换"),
                    ("音频剪辑", "音频剪辑"),
                ]
            },
            "🖼️ 图片工具": {
                "expanded": False,
                "color": "#5B9BD5",
                "light_color": "#E8F1F8",
                "operations": [
                    ("视频转GIF", "视频转GIF"),
                    ("视频截图", "视频截图"),
                    ("图片序列转视频", "图片序列转视频"),
                ]
            },
            "✒️ 字幕工具": {
                "expanded": False,
                "color": "#5B9BD5",
                "light_color": "#E8F1F8",
                "operations": [
                    ("AI字幕生成", "AI字幕生成"),
                    ("字幕烧录", "字幕烧录"),
                    ("字幕提取", "字幕提取"),
                ]
            }
        }
        
        self.operation_buttons = {}
        self.category_widgets = {} # 存储分类的控件引用
        self.icons = {}
        self.load_icons()
        
        self.create_widgets()
    
    def load_icons(self):
        """加载图标"""
        icon_dir = os.path.join(os.getcwd(), "assets", "icons")
        if not os.path.exists(icon_dir):
            return
            
        # 映射关系
        self.icon_map = {
            # 分类 (去掉Emoji后的名字)
            "视频处理": "camera.png",
            "视频下载": "video_download.png",
            "音频处理": "audio_wave.png",
            "图片工具": "image_to_video.png",
            "字幕工具": "subtitle_cc.png",
            
            # 功能
            "单视频转码": "video_single_trans.png",
            "批量转码": "chip.png", # 改为芯片图标
            "视频分割": "video_split.png",
            "视频合并": "video_merge.png",
            "视频裁剪": "video_crop.png",
            "视频旋转": "video_rotate.png",
            "指定大小压缩": "settings.png", # 改为设置图标
            "添加水印": "add_watermark.png",
            "视频下载": "ai_subtitle.png", 
            "音频提取": "audio_wave.png",
            "音频合并": "audio_extract_arrow.png",
            "音频标准化": "audio_normalize.png",
            "音频转换": "audio_extract_note.png",
            "音频剪辑": "audio_clip.png",
            "视频转GIF": "video_to_gif.png",
            "视频截图": "video_snapshot.png",
            "图片序列转视频": "image_to_video.png",
            "AI字幕生成": "ai_subtitle.png",
            "字幕烧录": "subtitle_burn.png",
            "字幕提取": "subtitle_cc.png"
        }
        
        for name, filename in self.icon_map.items():
            try:
                path = os.path.join(icon_dir, filename)
                if os.path.exists(path):
                    img = Image.open(path)
                    # 加大图标尺寸到 40x40
                    self.icons[name] = ctk.CTkImage(light_image=img, dark_image=img, size=(40, 40))
            except Exception as e:
                print(f"Error loading icon {filename}: {e}")

    def create_widgets(self):
        """创建控件"""
        # 顶部标题
        title_frame = ctk.CTkFrame(self, fg_color="transparent", height=50)
        title_frame.pack(fill="x", padx=10, pady=10)
        
        title = ctk.CTkLabel(
            title_frame,
            text="功能菜单",
            font=ctk.CTkFont(family="Microsoft YaHei UI", size=18, weight="bold"),
            text_color="#333333"
        )
        title.pack(side="left")
        
        # 主滚动区域 (存放所有分类)
        self.scroll_frame = ctk.CTkScrollableFrame(
            self, 
            fg_color="transparent",
            scrollbar_button_color="#E0E0E0",
            scrollbar_button_hover_color="#D0D0D0",
            width=260
        )
        self.scroll_frame._scrollbar.configure(width=6)
        self.scroll_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        # 创建分类
        for category_name, category_data in self.categories.items():
            self.create_category(self.scroll_frame, category_name, category_data)
            
    def create_category(self, parent, category_name, category_data):
        """创建单个分类"""
        clean_name = category_name.split(' ')[1] if ' ' in category_name else category_name
        category_color = category_data["color"]
        light_bg = category_data["light_color"]
        
        # 分类容器
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(fill="x", pady=2)
        
        # 分类标题按钮
        icon = self.icons.get(clean_name)
        # 标题按钮图标稍微小一点，保持协调
        title_icon = ctk.CTkImage(light_image=icon._light_image, dark_image=icon._dark_image, size=(32, 32)) if icon else None

        category_btn = ctk.CTkButton(
            frame,
            text=f" {clean_name}",
            image=title_icon,
            compound="left",
            width=250,
            height=50,
            font=ctk.CTkFont(family="Microsoft YaHei UI", size=16, weight="bold"),
            fg_color="#FFFFFF",
            hover_color="#F8F9FA",
            text_color="#333333",
            anchor="w",
            corner_radius=8,
            border_width=0,
            command=lambda c=category_name: self.toggle_category(c)
        )
        category_btn.pack(fill="x")
        
        # 内容区域 (网格布局)
        # 使用深一点的背景色突出内容区，或者透明
        ops_frame = ctk.CTkFrame(frame, fg_color="transparent") 
        
        # 存储引用
        self.category_widgets[category_name] = {
            "frame": frame,
            "btn": category_btn,
            "ops_frame": ops_frame,
            "expanded": category_data["expanded"]
        }
        
        # 添加操作按钮 (网格布局)
        # 一行 2 个
        columns = 2
        for i, (op_name, op_text) in enumerate(category_data["operations"]):
            row = i // columns
            col = i % columns
            
            op_icon = self.icons.get(op_name)
            if op_name == "视频下载" and "视频下载_op" in self.icon_map:
                 op_icon = self.icons.get("视频下载_op")
            
            # 功能按钮样式：大图标，上图下文
            btn = ctk.CTkButton(
                ops_frame,
                text=op_text,
                image=op_icon,
                compound="top", # 图标在上
                width=115,      # 宽度适应两列
                height=100,     # 高度足够放图标和文字
                font=ctk.CTkFont(family="Microsoft YaHei UI", size=13),
                fg_color="#FFFFFF",
                text_color="#555555",
                hover_color=light_bg,
                corner_radius=12,
                border_width=0, # 去掉边框
                command=lambda op=op_name: self.select_operation(op)
            )
            btn.grid(row=row, column=col, padx=5, pady=5, sticky="ew")
            self.operation_buttons[op_name] = btn
            
        # 配置列权重，使其均匀分布
        ops_frame.grid_columnconfigure(0, weight=1)
        ops_frame.grid_columnconfigure(1, weight=1)

        # 初始显示状态
        if category_data["expanded"]:
            ops_frame.pack(fill="x", pady=5)
            category_btn.configure(fg_color=light_bg, text_color=category_color) # 激活状态高亮标题
        else:
            ops_frame.pack_forget()
            
    def toggle_category(self, target_category):
        """切换分类 (手风琴效果：只展开一个)"""
        
        # 遍历所有分类
        for name, widgets in self.category_widgets.items():
            ops_frame = widgets["ops_frame"]
            btn = widgets["btn"]
            cat_data = self.categories[name]
            
            if name == target_category:
                # 如果是目标分类
                if not widgets["expanded"]:
                    # 展开
                    ops_frame.pack(fill="x", pady=5)
                    widgets["expanded"] = True
                    # 高亮标题
                    btn.configure(fg_color=cat_data["light_color"], text_color=cat_data["color"])
                else:
                    # 如果已经展开，保持展开（独占模式通常不折叠）
                    pass 
            else:
                # 其他分类：强制折叠
                if widgets["expanded"]:
                    ops_frame.pack_forget()
                    widgets["expanded"] = False
                    # 恢复标题样式
                    btn.configure(fg_color="#FFFFFF", text_color="#333333")

    def select_operation(self, operation):
        """选择操作"""
        # 查找操作所属的分类颜色
        active_color = "#0066CC"
        
        for cat_data in self.categories.values():
            for op_text, op_name in cat_data['operations']:
                if op_name == operation:
                    active_color = cat_data.get("color", "#0066CC")
                    break
        
        # 更新按钮样式
        for op_name, btn in self.operation_buttons.items():
            if op_name == operation:
                # 选中状态：深色背景，白字
                btn.configure(fg_color=active_color, text_color="#FFFFFF")
            else:
                # 未选中状态：白色背景，灰字
                btn.configure(fg_color="#FFFFFF", text_color="#555555")
        
        # 通知主窗口
        self.main_window.select_operation(operation)
        
        # 触发添加任务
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

            elif operation == "图片序列转视频":
                from features.image.img2video import ImgToVideoFeature
                feature = ImgToVideoFeature(self.main_window)
                feature.show_config_dialog()
            elif operation == "指定大小压缩":
                from features.video.compress import TargetSizeCompressFeature
                feature = TargetSizeCompressFeature(self.main_window)
                feature.show_config_dialog()
            elif operation == "视频下载":
                from features.download.video_download import VideoDownloadFeature
                feature = VideoDownloadFeature(self.main_window)
                feature.show_config_dialog()
            # --- 字幕功能 ---
            elif operation == "AI字幕生成":
                from features.subtitle.generate import SubtitleGenerateFeature
                feature = SubtitleGenerateFeature(self.main_window)
                feature.show_config_dialog()
            elif operation == "字幕烧录":
                from features.subtitle.embed import SubtitleEmbedFeature
                feature = SubtitleEmbedFeature(self.main_window)
                feature.show_config_dialog()
            elif operation == "字幕提取":
                from features.subtitle.extract import SubtitleExtractFeature
                feature = SubtitleExtractFeature(self.main_window)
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
                message=f"功能 '{operation}' 模块未实现\n\n错误信息: {str(e)}",
                icon="warning"
            )
        except Exception as e:
            from CTkMessagebox import CTkMessagebox
            CTkMessagebox(
                master=self.main_window,
                title="错误",
                message=f"功能 '{operation}' 加载失败\n\n错误: {str(e)}",
                icon="cancel"
            )
            
    def set_enabled(self, enabled):
        """设置是否启用"""
        state = "normal" if enabled else "disabled"
        
        # 禁用/启用分类按钮
        for widgets in self.category_widgets.values():
            widgets['btn'].configure(state=state)
            
        # 禁用/启用操作按钮
        for btn in self.operation_buttons.values():
            btn.configure(state=state)
