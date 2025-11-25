import os
from PIL import Image

def split_icons():
    # 图片路径
    img_path = r'e:/pythonProjects/TranscoderByNvda/assets/allicons.png'
    output_dir = r'e:/pythonProjects/TranscoderByNvda/assets/icons'
    
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    try:
        img = Image.open(img_path)
        print(f"Image loaded: {img.format}, {img.size}, {img.mode}")
        
        # 转换为RGBA
        img = img.convert("RGBA")
        
        width, height = img.size
        rows = 5
        cols = 5
        
        cell_width = width // cols
        cell_height = height // rows
        
        # 图标名称映射 (英文名)
        # Row 1
        # Play(Start/Single), Pause(Batch), Stop(Split), Gear(Settings/Merge), Trash(Clear)
        # Row 2
        # Film(Watermark), Arrows(Extract), DashedBox(Crop), FilmStrip(Merge), LoopArrows(Download/Rotate)
        # Row 3
        # A+Drops, Wave(Audio), Bars(Normalize), Arrows(Clip), Cloud(Subtitle/Download)
        # Row 4
        # GIF, FilmStrip(Snapshot), Note+Scissors, Arrows(Burn), Film+A
        # Row 5
        # Images(Seq), Camera, Chip(Compress), CC, ChatA
        
        icon_names = [
            # Row 1
            "start", "pause", "stop", "settings", "clear",
            # Row 2
            "add_watermark", "audio_extract_arrow", "video_crop", "video_merge", "video_download",
            # Row 3
            "audio_extract_text", "audio_wave", "audio_normalize", "audio_clip", "ai_subtitle",
            # Row 4
            "video_to_gif", "video_snapshot", "audio_extract_note", "subtitle_burn", "font_adjust",
            # Row 5
            "image_to_video", "camera", "chip", "subtitle_cc", "subtitle_chat"
        ]
        
        count = 0
        for r in range(rows):
            for c in range(cols):
                if count >= len(icon_names):
                    break
                    
                left = c * cell_width
                top = r * cell_height
                right = left + cell_width
                bottom = top + cell_height
                
                # 切割
                cell = img.crop((left, top, right, bottom))
                
                # 简单去背 (去除白色背景)
                # 假设背景是纯白或接近纯白
                datas = cell.getdata()
                new_data = []
                for item in datas:
                    # 阈值设高一点，比如 240
                    if item[0] > 240 and item[1] > 240 and item[2] > 240:
                        new_data.append((255, 255, 255, 0)) # 透明
                    else:
                        new_data.append(item)
                cell.putdata(new_data)
                
                # 裁剪掉四周的透明区域 (可选，为了图标更大)
                # bbox = cell.getbbox()
                # if bbox:
                #     cell = cell.crop(bbox)
                
                # 保存
                name = icon_names[count]
                save_path = os.path.join(output_dir, f"{name}.png")
                cell.save(save_path)
                print(f"Saved: {save_path}")
                
                count += 1
                
        print(f"Successfully split {count} icons to {output_dir}")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    split_icons()
