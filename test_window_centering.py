"""
测试程序窗口居中功能
运行此脚本验证主窗口和弹出窗口是否正确居中
"""
import customtkinter as ctk
from tkinter import filedialog
from CTkMessagebox import CTkMessagebox

class TestApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("窗口居中测试")
        self.geometry("800x600")
        
        # 创建按钮测试各种弹出窗口
        btn_frame = ctk.CTkFrame(self)
        btn_frame.pack(pady=50, padx=50, fill="both", expand=True)
        
        ctk.CTkLabel(btn_frame, text="测试窗口居中功能", font=("Arial", 24, "bold")).pack(pady=20)
        
        ctk.CTkButton(
            btn_frame, 
            text="测试文件选择对话框", 
            command=self.test_file_dialog,
            height=40
        ).pack(pady=10, padx=20, fill="x")
        
        ctk.CTkButton(
            btn_frame, 
            text="测试文件夹选择对话框", 
            command=self.test_folder_dialog,
            height=40
        ).pack(pady=10, padx=20, fill="x")
        
        ctk.CTkButton(
            btn_frame, 
            text="测试消息框", 
            command=self.test_messagebox,
            height=40
        ).pack(pady=10, padx=20, fill="x")
        
        # 窗口完全创建后居中
        self.update_idletasks()
        self.center_window(800, 600)
        
    def center_window(self, width, height):
        """将窗口居中显示"""
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        self.geometry(f"{width}x{height}+{x}+{y}")
        print(f"✅ 主窗口已居中: {width}x{height} at ({x}, {y})")
    
    def test_file_dialog(self):
        """测试文件选择对话框（应该相对于主窗口居中）"""
        file_path = filedialog.askopenfilename(
            parent=self,
            title="选择文件（应该在主窗口中间）",
            filetypes=[("所有文件", "*.*")]
        )
        if file_path:
            print(f"✅ 选择了文件: {file_path}")
        else:
            print("❌ 未选择文件")
    
    def test_folder_dialog(self):
        """测试文件夹选择对话框（应该相对于主窗口居中）"""
        folder_path = filedialog.askdirectory(
            parent=self,
            title="选择文件夹（应该在主窗口中间）"
        )
        if folder_path:
            print(f"✅ 选择了文件夹: {folder_path}")
        else:
            print("❌ 未选择文件夹")
    
    def test_messagebox(self):
        """测试消息框（应该相对于主窗口居中）"""
        CTkMessagebox(
            master=self,
            title="测试消息框",
            message="这个消息框应该显示在主窗口的正中间！\n\n如果它在屏幕中央而不是主窗口中央，说明有问题。",
            icon="info"
        )
        print("✅ 显示了消息框")

if __name__ == "__main__":
    print("=" * 60)
    print("窗口居中功能测试")
    print("=" * 60)
    print("\n测试项目：")
    print("1. 主窗口启动时是否在屏幕中央")
    print("2. 文件选择对话框是否在主窗口中央")
    print("3. 文件夹选择对话框是否在主窗口中央")
    print("4. 消息框是否在主窗口中央")
    print("\n" + "=" * 60 + "\n")
    
    app = TestApp()
    app.mainloop()
