"""
预设方案管理器
管理转码预设配置的保存、加载和应用
"""
import json
import os
from typing import Dict, List, Optional

class PresetManager:
    def __init__(self, presets_file="presets.json"):
        self.presets_file = presets_file
        self.presets = self.load_presets()
        
        # 如果没有预设，创建默认预设
        if not self.presets:
            self.create_default_presets()
    
    def create_default_presets(self):
        """创建默认预设"""
        self.presets = {
            "高质量 1080p (H.265)": {
                "codec": "H.265 (NVIDIA NVENC) - High Efficiency",
                "resolution": "1920x1080",
                "control_mode": "quality",
                "quality": 20,
                "bitrate": 5000,
                "hw_decode": True,
                "description": "高质量1080p输出，使用H.265编码，文件较小"
            },
            "快速转码 (H.264)": {
                "codec": "H.264 (NVIDIA NVENC) - Fast & Compatible",
                "resolution": "original",
                "control_mode": "quality",
                "quality": 23,
                "bitrate": 5000,
                "hw_decode": True,
                "description": "快速转码，保持原始分辨率，兼容性好"
            },
            "高压缩 720p": {
                "codec": "H.265 (NVIDIA NVENC) - High Efficiency",
                "resolution": "1280x720",
                "control_mode": "quality",
                "quality": 28,
                "bitrate": 2000,
                "hw_decode": True,
                "description": "高压缩比，适合网络分享，文件小"
            },
            "最佳质量 (无损)": {
                "codec": "H.264 (NVIDIA NVENC) - Fast & Compatible",
                "resolution": "original",
                "control_mode": "quality",
                "quality": 18,
                "bitrate": 10000,
                "hw_decode": True,
                "description": "接近无损质量，文件较大"
            },
            "4K 高质量": {
                "codec": "H.265 (NVIDIA NVENC) - High Efficiency",
                "resolution": "3840x2160",
                "control_mode": "quality",
                "quality": 22,
                "bitrate": 15000,
                "hw_decode": True,
                "description": "4K超高清输出"
            },
            "移动设备优化": {
                "codec": "H.264 (NVIDIA NVENC) - Fast & Compatible",
                "resolution": "1280x720",
                "control_mode": "bitrate",
                "quality": 23,
                "bitrate": 2500,
                "hw_decode": True,
                "description": "适合手机平板观看，兼容性好"
            }
        }
        self.save_presets()
    
    def load_presets(self) -> Dict:
        """加载预设配置"""
        if not os.path.exists(self.presets_file):
            return {}
        
        try:
            with open(self.presets_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading presets: {e}")
            return {}
    
    def save_presets(self):
        """保存预设配置"""
        try:
            with open(self.presets_file, 'w', encoding='utf-8') as f:
                json.dump(self.presets, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving presets: {e}")
    
    def get_preset(self, name: str) -> Optional[Dict]:
        """获取指定预设"""
        return self.presets.get(name)
    
    def get_preset_names(self) -> List[str]:
        """获取所有预设名称"""
        return list(self.presets.keys())
    
    def add_preset(self, name: str, config: Dict):
        """添加新预设"""
        self.presets[name] = config
        self.save_presets()
    
    def delete_preset(self, name: str):
        """删除预设"""
        if name in self.presets:
            del self.presets[name]
            self.save_presets()
    
    def update_preset(self, name: str, config: Dict):
        """更新预设"""
        if name in self.presets:
            self.presets[name] = config
            self.save_presets()
    
    def export_presets(self, file_path: str):
        """导出预设到文件"""
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(self.presets, f, indent=4, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Error exporting presets: {e}")
            return False
    
    def import_presets(self, file_path: str, merge: bool = True):
        """从文件导入预设"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                imported = json.load(f)
            
            if merge:
                # 合并导入
                self.presets.update(imported)
            else:
                # 替换所有预设
                self.presets = imported
            
            self.save_presets()
            return True
        except Exception as e:
            print(f"Error importing presets: {e}")
            return False
