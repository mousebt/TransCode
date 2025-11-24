import asyncio
import os
import sys

# 添加项目根目录到 path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.transcoder import Transcoder

async def test_subtitle_features():
    transcoder = Transcoder()
    input_video = "test_video.mp4"
    subtitle_file = "test_subtitle.srt"
    
    if not os.path.exists(input_video):
        print("Error: test_video.mp4 not found")
        return
    
    if not os.path.exists(subtitle_file):
        print("Error: test_subtitle.srt not found")
        return

    print("--- Testing Embed Subtitle (Burn) ---")
    async for update in transcoder.embed_subtitle(input_video, "test_subtitle_burn.mp4", subtitle_file, mode="burn"):
        print(update)
        
    print("\n--- Testing Embed Subtitle (Soft) ---")
    async for update in transcoder.embed_subtitle(input_video, "test_subtitle_soft.mp4", subtitle_file, mode="soft"):
        print(update)
    
    # 注意：extract_subtitle 需要一个包含字幕流的视频
    # 我们可以用刚才生成的 soft 字幕视频来测试
    print("\n--- Testing Extract Subtitle ---")
    async for update in transcoder.extract_subtitle("test_subtitle_soft.mp4", "test_extracted.srt"):
        print(update)

if __name__ == "__main__":
    asyncio.run(test_subtitle_features())
