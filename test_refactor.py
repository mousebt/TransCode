"""
重构模块自动化测试脚本
用于验证所有新模块是否能正常加载和初始化
"""
import sys
import os
import unittest
from unittest.mock import MagicMock
import customtkinter as ctk

# 添加项目根目录到路径
sys.path.append(os.getcwd())

class TestRefactor(unittest.TestCase):
    
    @classmethod
    def setUpClass(cls):
        print("正在初始化测试环境...")
        # 创建一个隐藏的根窗口用于测试UI组件
        cls.root = ctk.CTk()
        cls.root.withdraw()
        
        # 模拟主应用对象
        cls.mock_app = MagicMock()
        cls.mock_app.preset_manager = MagicMock()
        cls.mock_app.winfo_x.return_value = 0
        cls.mock_app.winfo_y.return_value = 0
        cls.mock_app.winfo_width.return_value = 800
        cls.mock_app.winfo_height.return_value = 600

    @classmethod
    def tearDownClass(cls):
        cls.root.destroy()

    def test_01_import_ui_modules(self):
        """测试导入UI模块"""
        print("测试: 导入UI模块...")
        try:
            from ui.main_window import MainWindow
            from ui.toolbar import Toolbar
            from ui.operation_panel import OperationPanel
            from ui.task_panel import TaskPanel
            from ui.components.task_item import TaskItem
            print("  ✅ UI模块导入成功")
        except ImportError as e:
            self.fail(f"UI模块导入失败: {e}")

    def test_02_import_feature_modules(self):
        """测试导入功能模块"""
        print("测试: 导入功能模块...")
        try:
            from features.video.transcode import TranscodeFeature
            from features.video.split import SplitFeature
            from features.video.merge import MergeFeature
            from features.video.crop import CropFeature
            from features.video.rotate import RotateFeature
            from features.video.watermark import WatermarkFeature
            print("  ✅ 功能模块导入成功")
        except ImportError as e:
            self.fail(f"功能模块导入失败: {e}")

    def test_03_init_feature_classes(self):
        """测试初始化功能类"""
        print("测试: 初始化功能类...")
        try:
            from features.video.transcode import TranscodeFeature
            from features.video.split import SplitFeature
            
            # 尝试实例化
            TranscodeFeature(self.mock_app)
            SplitFeature(self.mock_app)
            print("  ✅ 功能类初始化成功")
        except Exception as e:
            self.fail(f"功能类初始化失败: {e}")

    def test_04_utils_logger(self):
        """测试日志工具"""
        print("测试: 日志工具...")
        try:
            from utils.logger import Logger
            logger = Logger("test_log.txt", console=False)
            logger.info("Test message")
            self.assertTrue(os.path.exists("test_log.txt"))
            # 清理
            logger.clear()
            os.remove("test_log.txt")
            print("  ✅ 日志工具测试成功")
        except Exception as e:
            self.fail(f"日志工具测试失败: {e}")

if __name__ == '__main__':
    unittest.main(verbosity=2)
