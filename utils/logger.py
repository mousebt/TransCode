"""
日志工具模块
"""
import datetime
import os


class Logger:
    """日志类"""
    
    def __init__(self, log_file="app.log", console=True):
        self.log_file = log_file
        self.console = console
        self.ensure_log_file()
    
    def ensure_log_file(self):
        """确保日志文件存在"""
        if not os.path.exists(self.log_file):
            with open(self.log_file, 'w', encoding='utf-8') as f:
                f.write(f"=== NVENC Transcoder Pro Log ===\n")
                f.write(f"Started at: {datetime.datetime.now()}\n")
                f.write("=" * 50 + "\n\n")
    
    def log(self, message, level="INFO"):
        """记录日志"""
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] [{level}] {message}"
        
        # 写入文件
        try:
            with open(self.log_file, 'a', encoding='utf-8') as f:
                f.write(log_entry + "\n")
        except Exception as e:
            print(f"Failed to write log: {e}")
        
        # 控制台输出
        if self.console:
            print(log_entry)
    
    def info(self, message):
        """信息日志"""
        self.log(message, "INFO")
    
    def warning(self, message):
        """警告日志"""
        self.log(message, "WARNING")
    
    def error(self, message):
        """错误日志"""
        self.log(message, "ERROR")
    
    def debug(self, message):
        """调试日志"""
        self.log(message, "DEBUG")
    
    def clear(self):
        """清空日志文件"""
        with open(self.log_file, 'w', encoding='utf-8') as f:
            f.write(f"=== NVENC Transcoder Pro Log ===\n")
            f.write(f"Cleared at: {datetime.datetime.now()}\n")
            f.write("=" * 50 + "\n\n")
