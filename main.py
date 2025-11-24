"""
NVENC Transcoder Pro - 主入口
模块化架构 v4.0
"""
import sys
import customtkinter as ctk
from ui.main_window import MainWindow

# 设置主题
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

def main():
    """主函数"""
    app = MainWindow()
    app.mainloop()

if __name__ == "__main__":
    main()
