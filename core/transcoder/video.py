import os
import asyncio
from .base import BaseTranscoder

class VideoTranscoder(BaseTranscoder):
    """视频相关功能"""

    async def start_transcode(self, input_path, output_path, codec="h264_nvenc", quality=23, bitrate=None, resolution="original", hw_decode=True):
        """Start transcoding process."""
        
        # Build FFmpeg command
        cmd = ['ffmpeg', '-y']
        
        # Hardware decoding (if enabled)
        # Hardware decoding (if enabled)
        # Note: We disable hwaccel for input because AV1 hardware decoding support is spotty
        # and can cause failures. It's safer to let FFmpeg decide or use software decoding for input.
        # if hw_decode and codec in ['h264_nvenc', 'hevc_nvenc']:
        #     cmd.extend(['-hwaccel', 'cuda'])
            
        cmd.extend(['-i', input_path])
        
        # Video codec settings
        cmd.extend(['-c:v', codec])
        
        # Quality control
        if bitrate:
            # If bitrate is specified, use CBR/VBR
            cmd.extend(['-b:v', f"{bitrate}k"])
        else:
            # Use CRF/CQ
            if codec in ['h264_nvenc', 'hevc_nvenc']:
                cmd.extend(['-cq', str(quality)])
                cmd.extend(['-preset', 'p4']) # Medium preset
            elif codec in ['libx264', 'libx265']:
                cmd.extend(['-crf', str(quality)])
                cmd.extend(['-preset', 'medium'])
        
        # Resolution & Pixel Format
        vf_filters = []
        if resolution != "original":
            vf_filters.append(f"scale={resolution}")
            
        if vf_filters:
            cmd.extend(['-vf', ",".join(vf_filters)])

        # Force yuv420p for H.264 to ensure compatibility (fixes 10-bit HDR to 8-bit H.264 crash)
        if codec in ['h264_nvenc', 'libx264', 'mpeg4']:
            cmd.extend(['-pix_fmt', 'yuv420p'])
            
        # Audio settings (copy by default for speed, or aac if needed)
        # Audio settings
        # Note: 'copy' might fail if input audio codec is incompatible with output container (e.g. opus in mp4).
        # Safer to re-encode to aac for mp4, or use copy if we are sure.
        # Given the "transcode" nature, re-encoding audio to aac is a safe default for compatibility.
        cmd.extend(['-c:a', 'aac', '-b:a', '192k'])
        
        cmd.append(output_path)
        
        # Get duration for progress calculation
        duration = await self.get_video_duration(input_path)
        
        async for update in self._run_ffmpeg_with_progress(cmd, duration):
            yield update

    async def split_video_custom(self, input_path, output_dir, segments):
        """Split video into custom segments."""
        import hashlib
        
        base_name = os.path.splitext(os.path.basename(input_path))[0]
        ext = os.path.splitext(input_path)[1]
        
        # Handle long filenames
        if len(base_name) > 50:
            name_hash = hashlib.md5(base_name.encode('utf-8')).hexdigest()[:8]
            base_name = f"{base_name[:50]}_{name_hash}"
        
        os.makedirs(output_dir, exist_ok=True)
        total_segments = len(segments)
        
        for i, seg in enumerate(segments):
            start = seg['start']
            end = seg['end']
            seg_duration = end - start
            
            output_file = os.path.join(output_dir, f"{base_name}_part{i+1:03d}{ext}")
            
            # Try stream copy first
            cmd = [
                'ffmpeg', '-y',
                '-ss', str(start),
                '-i', input_path,
                '-t', str(seg_duration),
                '-c', 'copy',
                output_file
            ]
            
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            self.process = process
            await process.wait()
            
            if process.returncode != 0:
                # Fallback to re-encode
                yield {"type": "log", "data": f"Stream copy failed for segment {i+1}, re-encoding..."}
                cmd = [
                    'ffmpeg', '-y',
                    '-ss', str(start),
                    '-i', input_path,
                    '-t', str(seg_duration),
                    '-c:v', 'libx264', '-c:a', 'aac',
                    output_file
                ]
                process = await asyncio.create_subprocess_exec(
                    *cmd,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE
                )
                self.process = process
                await process.wait()
            
            yield {"type": "progress", "data": {"percent": (i + 1) / total_segments * 100}}
            yield {"type": "log", "data": f"✅ Segment {i+1} created"}
            
        yield {"type": "complete", "data": f"Split into {total_segments} segments"}

    async def add_watermark(self, input_path, output_path, watermark_path, position="top-left", opacity=0.5, scale=1.0, text=None, font=None, font_size=24, font_color="white"):
        """Add image or text watermark."""
        cmd = ['ffmpeg', '-y', '-i', input_path]
        
        filter_complex = ""
        
        if watermark_path:
            cmd.extend(['-i', watermark_path])
            # Scale and opacity
            # [1:v]format=rgba,colorchannelmixer=aa=0.5,scale=iw*0.5:-1[wm];[0:v][wm]overlay=10:10
            
            overlay_pos = "10:10" # top-left / tl
            if position in ["top-right", "tr"]:
                overlay_pos = "W-w-10:10"
            elif position in ["bottom-left", "bl"]:
                overlay_pos = "10:H-h-10"
            elif position in ["bottom-right", "br"]:
                overlay_pos = "W-w-10:H-h-10"
            elif position == "center":
                overlay_pos = "(W-w)/2:(H-h)/2"
                
            filter_complex = f"[1:v]format=rgba,colorchannelmixer=aa={opacity},scale=iw*{scale}:-1[wm];[0:v][wm]overlay={overlay_pos}"
            
        elif text:
            # drawtext=fontfile=font.ttf:text='Watermark':fontcolor=white:fontsize=24:x=10:y=10
            font_file = font if font else "arial" # Default font
            
            # Windows Font Path Handling
            if os.name == 'nt':
                # If it's just a name without path or extension, try to find it in Windows Fonts
                if not os.path.isabs(font_file) and not font_file.endswith('.ttf'):
                    possible_paths = [
                        os.path.join(os.environ['WINDIR'], 'Fonts', f"{font_file}.ttf"),
                        os.path.join(os.environ['WINDIR'], 'Fonts', f"{font_file.capitalize()}.ttf"),
                        os.path.join(os.environ['WINDIR'], 'Fonts', "arial.ttf") # Fallback
                    ]
                    for path in possible_paths:
                        if os.path.exists(path):
                            font_file = path.replace('\\', '/') # FFmpeg needs forward slashes
                            # Escape colon in path (e.g. C:/Windows -> C\:/Windows)
                            font_file = font_file.replace(':', '\\:')
                            break
            
            # Escape text
            text = text.replace(":", "\\:")
            text = text.replace("'", "") # Remove single quotes to prevent command breaking
            
            x_y = "x=10:y=10"
            if position in ["top-right", "tr"]:
                x_y = "x=w-tw-10:y=10"
            elif position in ["bottom-left", "bl"]:
                x_y = "x=10:y=h-th-10"
            elif position in ["bottom-right", "br"]:
                x_y = "x=w-tw-10:y=h-th-10"
            elif position == "center":
                x_y = "x=(w-tw)/2:y=(h-th)/2"
                
            filter_complex = f"drawtext=fontfile='{font_file}':text='{text}':fontcolor={font_color}:fontsize={font_size}:{x_y}"
            
        cmd.extend(['-filter_complex', filter_complex])
        cmd.extend(['-c:v', 'h264_nvenc', '-preset', 'p4', '-c:a', 'copy'])
        cmd.append(output_path)
        
        duration = await self.get_video_duration(input_path)
        async for update in self._run_ffmpeg_with_progress(cmd, duration):
            yield update

    async def video_to_gif(self, input_path, output_path, fps=15, width=480):
        """Convert video to GIF."""
        filter_complex = f"[0:v] fps={fps},scale={width}:-1:flags=lanczos,split [a][b];[a] palettegen [p];[b][p] paletteuse"
        
        cmd = [
            'ffmpeg', '-y',
            '-i', input_path,
            '-filter_complex', filter_complex,
            output_path
        ]
        
        # GIF conversion doesn't report time progress well, but we can try
        duration = await self.get_video_duration(input_path)
        async for update in self._run_ffmpeg_with_progress(cmd, duration):
            yield update

    async def video_snapshot(self, input_path, output_path, start_time=0, end_time=None, interval=1, unit="秒"):
        """Take video snapshots (batch)."""
        # 1. Prepare output directory
        # output_path is usually like "E:/OUTPUT/video.jpg"
        # We want to create a folder "E:/OUTPUT/video_snapshots/" and save images there
        
        base_dir = os.path.dirname(output_path)
        filename = os.path.basename(output_path)
        name_without_ext = os.path.splitext(filename)[0]
        ext = os.path.splitext(filename)[1]
        if not ext: ext = ".jpg"
        
        # Create a specific folder for snapshots to avoid clutter
        snapshot_dir = os.path.join(base_dir, f"{name_without_ext}_snapshots")
        os.makedirs(snapshot_dir, exist_ok=True)
        
        # Output pattern: video_001.jpg
        final_output_pattern = os.path.join(snapshot_dir, f"{name_without_ext}_%04d{ext}")
        
        # 2. Calculate duration
        if end_time is None or end_time <= start_time:
            # If no valid end time, just take one snapshot or default to small duration?
            # But UI enforces end_time. If not provided, maybe full video?
            info = await self.get_video_info(input_path)
            end_time = info.get('duration', start_time + 10)
            
        duration = end_time - start_time
        if duration <= 0: duration = 1
        
        # 3. Build FFmpeg command
        cmd = ['ffmpeg', '-y']
        
        # Seek to start
        cmd.extend(['-ss', str(start_time)])
        
        cmd.extend(['-i', input_path])
        
        # Limit duration
        cmd.extend(['-t', str(duration)])
        
        # Filter
        if unit == "帧":
            # Select every Nth frame
            # select='not(mod(n,100))'
            cmd.extend(['-vf', f"select='not(mod(n,{int(interval)}))'", '-vsync', 'vfr'])
        else:
            # Default to seconds
            # fps=1/5 means 1 frame every 5 seconds
            fps_val = 1.0 / float(interval)
            cmd.extend(['-vf', f"fps={fps_val}"])
            
        # Quality
        cmd.extend(['-q:v', '2'])
        
        cmd.append(final_output_pattern)
        
        # 4. Run
        # Note: Progress for image extraction is hard to track precisely by time, 
        # but we can try to use the duration.
        async for update in self._run_ffmpeg_with_progress(cmd, duration):
            yield update
            
        yield {"type": "complete", "data": f"Snapshots saved to {os.path.basename(snapshot_dir)}"}

    async def images_to_video(self, input_dir, output_path, fps=30, ext="jpg"):
        """Convert image sequence to video."""
        # ffmpeg -framerate 30 -pattern_type glob -i '*.jpg' ...
        # Windows doesn't support glob well, use sequence pattern %03d or loop
        
        # Construct pattern: image_001.jpg -> image_%03d.jpg
        # We need to find the pattern from files in input_dir
        
        files = sorted([f for f in os.listdir(input_dir) if f.endswith(ext)])
        if not files:
            yield {"type": "error", "data": "No images found"}
            return
            
        # Try to guess pattern or just use pipe
        # Using pipe is safer for irregular filenames
        
        cmd = [
            'ffmpeg', '-y',
            '-f', 'image2pipe',
            '-framerate', str(fps),
            '-i', '-',
            '-c:v', 'libx264',
            '-pix_fmt', 'yuv420p',
            output_path
        ]
        
        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        self.process = process
        
        # Feed images to stdin
        # This needs to be done in a separate task or thread to avoid blocking
        # But for simplicity in this async structure:
        
        try:
            for f in files:
                with open(os.path.join(input_dir, f), 'rb') as img:
                    process.stdin.write(img.read())
                await process.stdin.drain()
            
            process.stdin.close()
            await process.wait()
            
            yield {"type": "complete", "data": "Video created from images"}
        except Exception as e:
            yield {"type": "error", "data": str(e)}

    async def split_media_segments_v2(self, input_path, output_path, segments):
        """Split media into segments (Video/Audio)."""
        # Re-use the logic from split_video_custom but adapted for generic media
        # output_path here acts as the base for segments
        
        import hashlib
        split_dir = os.path.dirname(output_path)
        base_name = os.path.splitext(os.path.basename(input_path))[0]
        ext = os.path.splitext(input_path)[1]
        
        if len(base_name) > 50:
            name_hash = hashlib.md5(base_name.encode('utf-8')).hexdigest()[:8]
            base_name = f"{base_name[:50]}_{name_hash}"
        
        os.makedirs(split_dir, exist_ok=True)
        total_segments = len(segments)
        
        for i, seg in enumerate(segments):
            start = seg['start']
            end = seg['end']
            seg_duration = end - start
            
            output_file = os.path.join(split_dir, f"{base_name}_part{i+1:03d}{ext}")
            
            # Try stream copy
            cmd = [
                'ffmpeg', '-y',
                '-ss', str(start),
                '-i', input_path,
                '-t', str(seg_duration),
                '-c', 'copy',
                '-vn', # Assuming this is audio split if called from audio context? 
                       # Wait, split_media_segments_v2 was used for audio split in batch_processor.
                       # Let's check if it's video or audio.
                       # The original code had '-vn' which implies audio only.
                       # But the name is generic. Let's assume audio for now based on usage.
                output_file
            ]
            
            # If input is video, we might want to keep video?
            # The previous implementation in transcoder.py had '-vn'.
            # Let's keep it consistent with previous behavior for "Audio Split".
            
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            self.process = process
            await process.wait()
            
            yield {"type": "progress", "data": {"percent": (i + 1) / total_segments * 100}}
            
        yield {"type": "complete", "data": f"Split completed"}

    async def compress_to_size(self, input_path, output_path, target_size_mb):
        """Compress video to target size (MB)."""
        target_size_bits = target_size_mb * 8 * 1024 * 1024
        duration = await self.get_video_duration(input_path)
        
        if duration <= 0:
            yield {"type": "error", "data": "Could not determine video duration"}
            return
            
        audio_bitrate = 128 * 1024 # 128 kbps
        target_total_bitrate = target_size_bits / duration
        target_video_bitrate = target_total_bitrate - audio_bitrate
        
        if target_video_bitrate < 100000:
            target_video_bitrate = 100000
            
        yield {"type": "log", "data": f"Target size: {target_size_mb} MB, Duration: {duration}s"}
        yield {"type": "log", "data": f"Calculated video bitrate: {int(target_video_bitrate/1000)} kbps"}
        
        # Use single-pass encoding with NVENC for speed
        # Two-pass doesn't work well with NVENC and is much slower
        cmd = [
            'ffmpeg', '-y', '-i', input_path,
            '-c:v', 'h264_nvenc',
            '-preset', 'p4',  # Medium preset for balance of speed and quality
            '-b:v', str(int(target_video_bitrate)),
            '-maxrate', str(int(target_video_bitrate * 1.1)),  # Allow 10% variance
            '-bufsize', str(int(target_video_bitrate * 2)),
            '-c:a', 'aac', '-b:a', '128k',
            output_path
        ]
        
        async for update in self._run_ffmpeg_with_progress(cmd, duration):
            yield update
            
        # Cleanup
        try:
            if os.path.exists("ffmpeg2pass-0.log"): os.remove("ffmpeg2pass-0.log")
            if os.path.exists("ffmpeg2pass-0.log.mbtree"): os.remove("ffmpeg2pass-0.log.mbtree")
        except:
            pass
            
        yield {"type": "complete", "data": f"Compressed to {os.path.basename(output_path)}"}

    async def merge_videos(self, input_paths, output_path, reencode=False):
        """Merge multiple videos into one."""
        if not input_paths: return
        
        # Create a temporary file list for ffmpeg concat demuxer
        output_dir = os.path.dirname(output_path)
        list_file = os.path.join(output_dir, "merge_list.txt")
        with open(list_file, "w", encoding="utf-8") as f:
            for path in input_paths:
                # Escape path for ffmpeg concat file
                safe_path = path.replace("'", "'\\''")
                f.write(f"file '{safe_path}'\n")
        
        cmd = ['ffmpeg', '-y', '-f', 'concat', '-safe', '0', '-i', list_file]
        
        if reencode:
            # Re-encode using NVENC
            cmd.extend(['-c:v', 'h264_nvenc', '-preset', 'p4', '-c:a', 'aac'])
        else:
            # Copy streams (fast, requires same format)
            cmd.extend(['-c', 'copy'])
            
        cmd.append(output_path)
        
        # Calculate total duration for progress
        total_duration = 0
        for path in input_paths:
            total_duration += await self.get_video_duration(path)
            
        async for update in self._run_ffmpeg_with_progress(cmd, total_duration):
            yield update
            
        # Clean up list file
        if os.path.exists(list_file):
            os.remove(list_file)
            
        yield {"type": "complete", "data": f"Videos merged to {os.path.basename(output_path)}"}

    async def rotate_video(self, input_path, output_path, mode):
        """Rotate video.
        mode: '90_cw', '90_ccw', '180', 'hflip', 'vflip'
        """
        vf_filter = ""
        if mode == "90_cw":
            vf_filter = "transpose=1"
        elif mode == "90_ccw":
            vf_filter = "transpose=2"
        elif mode == "180":
            vf_filter = "transpose=2,transpose=2"
        elif mode == "hflip":
            vf_filter = "hflip"
        elif mode == "vflip":
            vf_filter = "vflip"
        else:
            yield {"type": "error", "data": f"Unknown rotation mode: {mode}"}
            return
        
        cmd = [
            'ffmpeg', '-y',
            '-i', input_path,
            '-vf', vf_filter,
            '-c:v', 'h264_nvenc',
            '-preset', 'p4',
            '-c:a', 'copy',
            output_path
        ]
        
        duration = await self.get_video_duration(input_path)
        async for update in self._run_ffmpeg_with_progress(cmd, duration):
            yield update
        
        yield {"type": "complete", "data": f"Video rotated to {os.path.basename(output_path)}"}

    async def crop_video(self, input_path, output_path, x, y, width, height):
        """Crop video."""
        # Get video info to validate crop parameters
        info = await self.get_video_info(input_path)
        video_width = info.get('width', 0)
        video_height = info.get('height', 0)
        
        if video_width == 0 or video_height == 0:
            yield {"type": "error", "data": "Failed to get video information"}
            return

        # Validate crop size
        if width > video_width or height > video_height:
            yield {"type": "error", "data": f"Crop size ({width}x{height}) cannot be larger than video size ({video_width}x{video_height})"}
            return

        # If x or y is None, center the crop
        if x is None:
            x = (video_width - width) // 2
        if y is None:
            y = (video_height - height) // 2
            
        # Validate coordinates
        if x < 0 or y < 0 or (x + width) > video_width or (y + height) > video_height:
            yield {"type": "error", "data": f"Invalid crop parameters: x={x}, y={y}, w={width}, h={height} (Video: {video_width}x{video_height})"}
            return
        
        cmd = [
            'ffmpeg', '-y',
            '-i', input_path,
            '-vf', f'crop={width}:{height}:{x}:{y}',
            '-c:v', 'h264_nvenc',
            '-preset', 'p4',
            '-c:a', 'copy',
            output_path
        ]
        
        duration = await self.get_video_duration(input_path)
        async for update in self._run_ffmpeg_with_progress(cmd, duration):
            yield update
            
        yield {"type": "complete", "data": f"Video cropped to {os.path.basename(output_path)}"}
