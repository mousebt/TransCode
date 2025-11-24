import asyncio
import os
import sys
from core.transcoder import Transcoder

# 设置测试文件路径
TEST_FILE = "E:/Downloads/美猴亡.mp4"  # 请替换为存在的视频文件
OUTPUT_FILE = "E:/OUTPUT/debug_crop_output.mp4"

async def test_crop():
    print(f"Testing crop on {TEST_FILE}")
    
    if not os.path.exists(TEST_FILE):
        print(f"Error: Test file not found: {TEST_FILE}")
        return

    transcoder = Transcoder()
    
    # 测试参数：裁剪为 640x480，居中 (x=None, y=None)
    width = 640
    height = 480
    x = None
    y = None
    
    print(f"Crop parameters: width={width}, height={height}, x={x}, y={y}")
    
    try:
        # 调用 crop_video
        # 注意：crop_video 是一个异步生成器
        generator = transcoder.crop_video(TEST_FILE, OUTPUT_FILE, x, y, width, height)
        
        async for update in generator:
            print(f"Update: {update}")
            if update['type'] == 'error':
                print(f"ERROR: {update['data']}")
            elif update['type'] == 'complete':
                print("SUCCESS: Crop completed")
                
    except Exception as e:
        print(f"EXCEPTION: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    # 确保输出目录存在
    os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)
    
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
        
    asyncio.run(test_crop())
