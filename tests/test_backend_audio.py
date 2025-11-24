import asyncio
import os
import sys

# 添加项目根目录到 path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.transcoder import Transcoder

async def test_audio_features():
    transcoder = Transcoder()
    input_video = "test_video.mp4"
    
    if not os.path.exists(input_video):
        print("Error: test_video.mp4 not found")
        return

    print("--- Testing Extract Audio ---")
    async for update in transcoder.extract_audio(input_video, "test_video.mp3", "mp3"):
        print(update)
    
    # 生成一个带音频的测试视频
    print("\n--- Generating video with audio for merge test ---")
    cmd = "ffmpeg -y -f lavfi -i testsrc=duration=3:size=640x480:rate=30 -f lavfi -i sine=frequency=1000:duration=3 -c:v h264_nvenc -c:a aac test_video_with_audio.mp4"
    os.system(cmd)
    
    print("\n--- Testing Merge Audio ---")
    # 提取的音频文件应该是 test_video.mp3
    async for update in transcoder.merge_audio("test_video.mp4", "test_video.mp3", "test_merged.mp4"):
        print(update)
    
    print("\n--- Testing Normalize Audio ---")
    async for update in transcoder.normalize_audio("test_video_with_audio.mp4", "test_normalized.mp4"):
        print(update)
    
    print("\n--- Testing Audio Split (using split_video_custom) ---")
    # 先创建输出目录
    if not os.path.exists("test_audio_split"):
        os.makedirs("test_audio_split")
    
    segments = [
        {"start": 0, "end": 1.5},
        {"start": 1.5, "end": 3}
    ]
    async for update in transcoder.split_video_custom("test_video_with_audio.mp4", "test_audio_split", segments):
        print(update)

if __name__ == "__main__":
    asyncio.run(test_audio_features())
