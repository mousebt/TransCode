import asyncio
import os
import sys

# 添加项目根目录到 path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.transcoder import Transcoder

async def test_video_features():
    transcoder = Transcoder()
    input_video = "test_video.mp4"
    watermark_img = "test_watermark.png"
    
    if not os.path.exists(input_video):
        print("Error: test_video.mp4 not found")
        return

    print("--- Testing Crop ---")
    async for update in transcoder.crop_video(input_video, "test_crop.mp4", 100, 100, 640, 360):
        print(update)
        
    print("\n--- Testing Rotate ---")
    async for update in transcoder.rotate_video(input_video, "test_rotate.mp4", "90_cw"):
        print(update)
        
    print("\n--- Testing Watermark ---")
    async for update in transcoder.add_watermark(input_video, "test_watermark_out.mp4", watermark_img, "tr", opacity=0.8, scale=0.5):
        print(update)

if __name__ == "__main__":
    asyncio.run(test_video_features())
