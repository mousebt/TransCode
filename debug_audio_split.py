import asyncio
import os
import sys
from core.transcoder import Transcoder

# 设置测试文件路径
TEST_FILE = "E:/Downloads/一口气唱完『九九八十一』，再听已是曲中人！.mp3"  # 请替换为存在的音频文件
OUTPUT_FILE = "E:/OUTPUT/debug_split_output.mp3"

async def test_split():
    print(f"Testing split on {TEST_FILE}")
    
    if not os.path.exists(TEST_FILE):
        print(f"Error: Test file not found: {TEST_FILE}")
        return

    transcoder = Transcoder()
    
    # 模拟 segments 数据
    segments = [
        {'start': 10, 'end': 20},
        {'start': 30, 'end': 40}
    ]
    
    print(f"Split segments: {segments}")
    
    try:
        # 调用 split_media_segments
        generator = transcoder.split_media_segments(TEST_FILE, OUTPUT_FILE, segments)
        
        async for update in generator:
            print(f"Update: {update}")
            if update['type'] == 'error':
                print(f"ERROR: {update['data']}")
            elif update['type'] == 'complete':
                print("SUCCESS: Split completed")
                
    except Exception as e:
        print(f"EXCEPTION: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    # 确保输出目录存在
    os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)
    
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
        
    asyncio.run(test_split())
