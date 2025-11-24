import asyncio
import os
import sys
import shutil

# 添加项目根目录到 path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.transcoder import Transcoder

async def test_image_features():
    transcoder = Transcoder()
    input_video = "test_video.mp4"
    output_dir = "test_images_out"
    
    if os.path.exists(output_dir):
        shutil.rmtree(output_dir)
    os.makedirs(output_dir)
    
    if not os.path.exists(input_video):
        print("Error: test_video.mp4 not found")
        return

    print("--- Testing Video Snapshot ---")
    async for update in transcoder.video_snapshot(input_video, os.path.join(output_dir, "snapshot.jpg"), 2.5):
        print(update)
        
    print("\n--- Testing Batch Snapshot ---")
    async for update in transcoder.batch_snapshot(input_video, output_dir, "count", 5):
        print(update)
        
    print("\n--- Testing Images to Video ---")
    # 使用刚才生成的批量截图作为输入
    async for update in transcoder.images_to_video(output_dir, "test_img2video.mp4", fps=1):
        print(update)

if __name__ == "__main__":
    asyncio.run(test_image_features())
