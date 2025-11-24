import asyncio
import subprocess
import re
import json
import os
import sys
from openai import OpenAI

class Transcoder:
    def __init__(self):
        self.process = None

    async def check_gpu(self):
        """Check if NVENC is available."""
        try:
            # Run ffmpeg to check for h264_nvenc encoder
            cmd = ['ffmpeg', '-h', 'encoder=h264_nvenc']
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            stdout, stderr = await process.communicate()
            return process.returncode == 0
        except FileNotFoundError:
            return False

    async def get_video_duration(self, input_path):
        """Get video duration in seconds using ffprobe."""
        cmd = [
            'ffprobe', 
            '-v', 'error', 
            '-show_entries', 'format=duration', 
            '-of', 'default=noprint_wrappers=1:nokey=1', 
            input_path
        ]
        try:
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            stdout, stderr = await process.communicate()
            return float(stdout.decode().strip())
        except:
            return 0

    async def get_video_info(self, input_path):
        """Get detailed video information using ffprobe."""
        cmd = [
            'ffprobe',
            '-v', 'error',
            '-select_streams', 'v:0',
            '-show_entries', 'stream=codec_name,bit_rate,width,height,r_frame_rate',
            '-show_entries', 'format=size,duration,bit_rate',
            '-of', 'json',
            input_path
        ]
        try:
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            stdout, stderr = await process.communicate()
            data = json.loads(stdout.decode())
            
            # Extract video stream info
            video_stream = data.get('streams', [{}])[0]
            format_info = data.get('format', {})
            
            # Calculate file size in MB
            file_size_bytes = int(format_info.get('size', 0))
            file_size_mb = file_size_bytes / (1024 * 1024)
            
            # Get bitrate (prefer stream bitrate, fallback to format bitrate)
            bitrate = video_stream.get('bit_rate') or format_info.get('bit_rate', '0')
            bitrate_kbps = int(bitrate) / 1000 if bitrate else 0
            
            # Parse frame rate
            fps_str = video_stream.get('r_frame_rate', '0/1')
            try:
                num, den = map(int, fps_str.split('/'))
                fps = num / den if den != 0 else 0
            except:
                fps = 0
            
            return {
                'codec': video_stream.get('codec_name', 'unknown'),
                'width': video_stream.get('width', 0),
                'height': video_stream.get('height', 0),
                'fps': round(fps, 2),
                'bitrate_kbps': round(bitrate_kbps, 2),
                'duration': float(format_info.get('duration', 0)),
                'file_size_mb': round(file_size_mb, 2)
            }
        except Exception as e:
            print(f"Error getting video info: {e}")
            return None

    def _time_str_to_seconds(self, time_str):
        """Convert time string HH:MM:SS.MS to seconds."""
        try:
            h, m, s = time_str.split(':')
            return int(h) * 3600 + int(m) * 60 + float(s)
        except:
            return 0

    async def _run_ffmpeg_with_progress(self, cmd, duration):
        """Helper to run ffmpeg command and yield progress."""
        self.process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )

        # Regex to parse ffmpeg progress output
        pattern = re.compile(r'frame=\s*(\d+).*fps=\s*(\d+\.?\d*).*time=(\d{2}:\d{2}:\d{2}\.\d{2}).*speed=\s*(\d+\.?\d*)x')

        buffer = ""
        while True:
            # Read one byte at a time to catch \r immediately
            chunk = await self.process.stderr.read(1)
            if not chunk:
                break
            
            char = chunk.decode('utf-8', errors='ignore')
            
            # Process line on \r or \n
            if char in ['\r', '\n']:
                if buffer.strip():
                    line_str = buffer.strip()
                    
                    # Parse progress
                    match = pattern.search(line_str)
                    if match:
                        frame, fps, time_str, speed = match.groups()
                        
                        # Calculate percentage
                        current_seconds = self._time_str_to_seconds(time_str)
                        percent = (current_seconds / duration * 100) if duration > 0 else 0
                        
                        yield {
                            "type": "progress",
                            "data": {
                                "percent": min(percent, 100),
                                "fps": fps,
                                "time": time_str,
                                "speed": speed,
                                "log": line_str
                            }
                        }
                    elif 'frame=' not in line_str:  # Only log non-progress lines
                        yield {
                            "type": "log",
                            "data": line_str
                        }
                
                buffer = ""
            else:
                buffer += char
        
        # Wait for process to finish
        if self.process.returncode is None:
            await self.process.wait()
        
        if self.process.returncode != 0:
            # Check if it was terminated by stop()
            if self.process.returncode == 1 or self.process.returncode == -15: # Terminated
                 yield {"type": "error", "data": "Process terminated by user"}
            else:
                 stderr_output = await self.process.stderr.read()
                 yield {"type": "error", "data": f"Process failed with code {self.process.returncode}"}

    def stop(self):
        """Stop the current transcoding process."""
        if self.process and self.process.returncode is None:
            try:
                self.process.terminate()
            except Exception as e:
                print(f"Error stopping process: {e}")

    async def start_transcode(self, input_path, output_path, codec="h264_nvenc", preset="p4", quality=23, bitrate=None, hw_decode=True, resolution="original", burn_subtitle=False, subtitle_path=None, subtitle_style=None):
        """
        Start transcoding using FFmpeg and NVENC.
        Yields progress updates.
        """
        duration = await self.get_video_duration(input_path)
        
        # Construct FFmpeg command
        cmd = ['ffmpeg', '-y']
        
        # Hardware decoding
        if hw_decode:
            cmd.extend(['-hwaccel', 'cuda'])
        
        cmd.extend(['-i', input_path])
        
        # Build video filter chain
        vf_filters = []
        
        # Add subtitle filter if needed
        if burn_subtitle and subtitle_path:
            # Escape Windows path for FFmpeg
            # FFmpeg filter escaping is tricky. 
            # 1. Backslashes in path need to be escaped or replaced with forward slashes.
            # 2. Colons (like in C:) need to be escaped.
            subtitle_path_escaped = subtitle_path.replace('\\', '/').replace(':', '\\:')
            
            sub_filter = f"subtitles='{subtitle_path_escaped}'"
            if subtitle_style:
                sub_filter += f":force_style='{subtitle_style}'"
            
            vf_filters.append(sub_filter)
        
        # Add resolution scaling if not original
        if resolution != 'original':
            width, height = resolution.split('x')
            vf_filters.append(f'scale={width}:{height}')
        
        # Apply video filters if any
        if vf_filters:
            cmd.extend(['-vf', ','.join(vf_filters)])
        
        cmd.extend([
            '-c:v', codec,
            '-preset', preset
        ])

        if bitrate:
             cmd.extend(['-b:v', f'{bitrate}k'])
        else:
             cmd.extend(['-cq', str(quality)])

        cmd.extend([
            '-c:a', 'copy',
            output_path
        ])

        print(f"Executing: {' '.join(cmd)}")

        async for update in self._run_ffmpeg_with_progress(cmd, duration):
            yield update
        
        if self.process.returncode == 0:
            yield {"type": "complete", "data": "Transcoding finished successfully."}

    async def split_video(self, input_path, output_directory, split_duration=600):
        """
        Split video into segments without re-encoding.
        Yields progress updates.
        """
        duration = await self.get_video_duration(input_path)
        
        # Get base filename
        basename = os.path.basename(input_path)
        name, ext = os.path.splitext(basename)
        
        # Calculate number of segments
        num_segments = int(duration / split_duration) + (1 if duration % split_duration > 0 else 0)
        
        yield {"type": "log", "data": f"Total duration: {duration:.2f}s, will create {num_segments} segments"}
        
        for i in range(num_segments):
            start_time = i * split_duration
            output_path = os.path.join(output_directory, f"{name}_part{i+1:03d}{ext}")
            
            # Construct FFmpeg command for splitting (no re-encode)
            cmd = [
                'ffmpeg', '-y',
                '-ss', str(start_time),
                '-i', input_path,
                '-t', str(split_duration),
                '-c', 'copy',  # Copy streams without re-encoding
                output_path
            ]
            
            yield {"type": "log", "data": f"Creating segment {i+1}/{num_segments}: {os.path.basename(output_path)}"}
            print(f"Executing: {' '.join(cmd)}")
            
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            await process.wait()
            
            if process.returncode == 0:
                percent = ((i + 1) / num_segments) * 100
                yield {
                    "type": "progress",
                    "data": {
                        "percent": percent,
                        "fps": "N/A",
                        "time": f"{i+1}/{num_segments}",
                        "speed": "N/A",
                        "log": f"Segment {i+1} complete"
                    }
                }
            else:
                yield {"type": "error", "data": f"Failed to create segment {i+1}"}
                return
        
        yield {"type": "complete", "data": f"Successfully split video into {num_segments} segments."}

    async def split_video_custom(self, input_path, output_directory, segments):
        """
        Split video into custom segments without re-encoding.
        segments: list of dicts with 'start' and 'end' keys (in seconds)
        Yields progress updates.
        """
        import hashlib
        # Get base filename
        basename = os.path.basename(input_path)
        name, ext = os.path.splitext(basename)
        
        # Handle long filenames (Windows path limit is 260 chars)
        if len(name) > 50:
            name_hash = hashlib.md5(name.encode('utf-8')).hexdigest()[:8]
            original_name = name
            name = f"{name[:50]}_{name_hash}"
            yield {"type": "log", "data": f"⚠️ Filename too long, shortened from '{original_name}' to '{name}'"}
        
        num_segments = len(segments)
        
        # Ensure output directory exists
        os.makedirs(output_directory, exist_ok=True)
        yield {"type": "log", "data": f"Output directory: {output_directory}"}
        
        for i, segment in enumerate(segments):
            start_time = segment['start']
            end_time = segment['end']
            duration = end_time - start_time
            
            output_path = os.path.join(output_directory, f"{name}_part{i+1:03d}{ext}")
            
            cmd = [
                'ffmpeg', '-y',
                '-ss', str(start_time),
                '-i', input_path,
                '-t', str(duration),
                '-c', 'copy',
                output_path
            ]
            
            
            yield {"type": "log", "data": f"Creating Part {i+1}: {start_time:.2f}s to {end_time:.2f}s"}
            
            cmd_str = ' '.join(cmd)
            yield {"type": "log", "data": f"Executing: {cmd_str}"}
            print(f"Executing: {cmd_str}")
            
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            await process.wait()
            
            if process.returncode == 0:
                percent = ((i + 1) / num_segments) * 100
                yield {
                    "type": "progress",
                    "data": {
                        "percent": percent,
                        "fps": "N/A",
                        "time": f"{i+1}/{num_segments}",
                        "speed": "N/A",
                        "log": f"Part {i+1} complete"
                    }
                }
            else:
                stderr = await process.stderr.read()
                error_msg = stderr.decode('utf-8', errors='ignore')
                # Show the LAST 500 characters which usually contain the actual error
                yield {"type": "log", "data": f"FFmpeg error (last 500 chars): ...{error_msg[-500:]}"}
                yield {"type": "error", "data": f"Failed to create Part {i+1}: {error_msg[:200]}"}
                return
        
        yield {"type": "complete", "data": f"Successfully created {num_segments} custom segments."}

    async def extract_audio(self, input_path, output_path, audio_format):
        """Extract audio from video."""
        cmd = [
            'ffmpeg', '-y',
            '-i', input_path,
            '-vn',  # No video
            '-acodec', 'libmp3lame' if audio_format == 'mp3' else 'copy' if audio_format == 'aac' else 'pcm_s16le' if audio_format == 'wav' else 'flac',
            output_path
        ]
        
        if audio_format == 'aac':
             cmd[6] = 'aac' 
        
        print(f"Executing: {' '.join(cmd)}")
        
        async for update in self._run_ffmpeg_with_progress(cmd, await self.get_video_duration(input_path)):
            yield update
            
        yield {"type": "complete", "data": f"Audio extracted to {os.path.basename(output_path)}"}

    async def merge_audio(self, video_path, audio_path, output_path):
        """Merge video with new audio (replace original audio)."""
        cmd = [
            'ffmpeg', '-y',
            '-i', video_path,
            '-i', audio_path,
            '-c:v', 'copy',
            '-c:a', 'aac',
            '-map', '0:v:0',
            '-map', '1:a:0',
            output_path
        ]
        
        print(f"Executing: {' '.join(cmd)}")
        
        async for update in self._run_ffmpeg_with_progress(cmd, await self.get_video_duration(video_path)):
            yield update
            
        yield {"type": "complete", "data": f"Audio merged to {os.path.basename(output_path)}"}

    async def normalize_audio(self, input_path, output_path):
        """Normalize audio loudness using EBU R128 standard."""
        # Check if input is video or audio
        # If video, we copy video stream and filter audio
        # If audio, we just filter audio
        
        # Simple heuristic: assume video if not common audio ext
        _, ext = os.path.splitext(input_path)
        is_audio = ext.lower() in ['.mp3', '.wav', '.aac', '.flac', '.m4a']
        
        cmd = ['ffmpeg', '-y', '-i', input_path]
        
        if not is_audio:
            cmd.extend(['-c:v', 'copy']) # Copy video stream
        
        cmd.extend(['-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', output_path])
        
        print(f"Executing: {' '.join(cmd)}")
        
        async for update in self._run_ffmpeg_with_progress(cmd, await self.get_video_duration(input_path)):
            yield update
            
        yield {"type": "complete", "data": f"Audio normalized to {os.path.basename(output_path)}"}

    async def convert_to_gif(self, input_path, output_directory, fps=15, width=480):
        """Convert video to optimized GIF."""
        basename = os.path.basename(input_path)
        name, _ = os.path.splitext(basename)
        output_path = os.path.join(output_directory, f"{name}.gif")
        
        # Complex filter for high quality GIF
        # [0:v] fps=15,scale=480:-1:flags=lanczos,split [a][b];[a] palettegen [p];[b][p] paletteuse
        filter_complex = f"fps={fps},scale={width}:-1:flags=lanczos,format=rgb24,split[s0][s1];[s0]palettegen[p];[s1][p]paletteuse"
        
        cmd = [
            'ffmpeg', '-y',
            '-i', input_path,
            '-vf', filter_complex,
            '-loop', '0',
            output_path
        ]
        
        print(f"Executing: {' '.join(cmd)}")
        
        async for update in self._run_ffmpeg_with_progress(cmd, await self.get_video_duration(input_path)):
            yield update
            
        yield {"type": "complete", "data": f"GIF created at {os.path.basename(output_path)}"}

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
        
        print(f"Executing: {' '.join(cmd)}")
        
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

    async def crop_video(self, input_path, output_path, x, y, width, height):
        """Crop video."""
        # 获取视频信息
        info = await self.get_video_info(input_path)
        video_width = info.get('width', 0)
        video_height = info.get('height', 0)
        
        if video_width == 0 or video_height == 0:
             yield {"type": "error", "data": "Failed to get video information"}
             return

        # 验证裁剪尺寸
        if width > video_width or height > video_height:
             yield {"type": "error", "data": f"Crop size ({width}x{height}) cannot be larger than video size ({video_width}x{video_height})"}
             return

        # 如果x或y为None，计算居中坐标
        if x is None:
            x = (video_width - width) // 2
        if y is None:
            y = (video_height - height) // 2
            
        # 验证坐标
        if x < 0 or y < 0 or (x + width) > video_width or (y + height) > video_height:
             yield {"type": "error", "data": f"Invalid crop parameters: x={x}, y={y}, w={width}, h={height} (Video: {video_width}x{video_height})"}
             return
        
        cmd = [
            'ffmpeg', '-y',
            '-hwaccel', 'cuda',
            '-i', input_path,
            '-vf', f'crop={width}:{height}:{x}:{y}',
            '-c:v', 'h264_nvenc',
            '-preset', 'p4',
            '-c:a', 'copy',
            output_path
        ]
        
        print(f"Executing: {' '.join(cmd)}")
        async for update in self._run_ffmpeg_with_progress(cmd, await self.get_video_duration(input_path)):
            yield update
            
        # 只有在没有错误的情况下才发送完成消息
        # _run_ffmpeg_with_progress 会在出错时 yield error
        if self.process and self.process.returncode == 0:
            yield {"type": "complete", "data": f"Video cropped to {os.path.basename(output_path)}"}

    async def rotate_video(self, input_path, output_path, mode):
        """Rotate video."""
        # mode: "90_cw", "90_ccw", "180", "hflip", "vflip"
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
            raise ValueError(f"Unknown rotation mode: {mode}")
        
        cmd = [
            'ffmpeg', '-y',
            '-hwaccel', 'cuda',
            '-i', input_path,
            '-vf', vf_filter,
            '-c:v', 'h264_nvenc',
            '-preset', 'p4',
            '-c:a', 'copy',
            output_path
        ]
        
        print(f"Executing: {' '.join(cmd)}")
        async for update in self._run_ffmpeg_with_progress(cmd, await self.get_video_duration(input_path)):
            yield update
        yield {"type": "complete", "data": f"Video rotated to {os.path.basename(output_path)}"}

    async def add_watermark(self, input_path, output_path, watermark_path=None, position="br", opacity=0.5, scale=1.0, text=None, font="Microsoft YaHei", font_size=36, font_color="white"):
        """Add watermark (image or text) to video."""
        
        filter_complex = ""
        
        if watermark_path:
            # Image Watermark
            # Position mapping for overlay
            overlay_coords = "10:10" # default tl
            if position == "tr": overlay_coords = "W-w-10:10"
            elif position == "bl": overlay_coords = "10:H-h-10"
            elif position == "br": overlay_coords = "W-w-10:H-h-10"
            elif position == "center": overlay_coords = "(W-w)/2:(H-h)/2"
            
            # [1:v]scale=iw*scale:-1,format=rgba,colorchannelmixer=aa=opacity[wm];[0:v][wm]overlay=coords
            filter_complex = f"[1:v]scale=iw*{scale}:-1,format=rgba,colorchannelmixer=aa={opacity}[wm];[0:v][wm]overlay={overlay_coords}"
            
            cmd = [
                'ffmpeg', '-y',
                '-hwaccel', 'cuda',
                '-i', input_path,
                '-i', watermark_path,
                '-filter_complex', filter_complex,
                '-c:v', 'h264_nvenc',
                '-preset', 'p4',
                '-c:a', 'copy',
                output_path
            ]
            
        elif text:
            # Text Watermark
            # Font mapping (Windows)
            font_map = {
                "Microsoft YaHei": "msyh.ttc",
                "SimHei": "simhei.ttf",
                "Arial": "arial.ttf",
                "Times New Roman": "times.ttf"
            }
            font_file = os.path.join("C:\\Windows\\Fonts", font_map.get(font, "msyh.ttc"))
            
            # Check if font exists, fallback to arial if not
            if not os.path.exists(font_file):
                font_file = os.path.join("C:\\Windows\\Fonts", "arial.ttf")
                if not os.path.exists(font_file):
                     # Last resort: try generic sans-serif (ffmpeg might find it) or just warn
                     yield {"type": "log", "data": f"⚠️ Font file not found: {font_file}. Using default."}
                     # Let ffmpeg try to find it via fontconfig if configured, or fail gracefully
            
            # Fix path for FFmpeg: replace backslashes with forward slashes
            # Fix path for FFmpeg: replace backslashes with forward slashes
            font_file = font_file.replace("\\", "/")
            # Escape colon in drive letter (e.g. C:/ -> C\:/) just in case, though quotes usually handle it
            font_file = font_file.replace(":", "\\:")
            
            # Position mapping for drawtext
            # x, y expressions
            x_expr = "10"
            y_expr = "10"
            
            if position == "tl":
                x_expr = "10"
                y_expr = "10"
            elif position == "tr":
                x_expr = "w-tw-10"
                y_expr = "10"
            elif position == "bl":
                x_expr = "10"
                y_expr = "h-th-10"
            elif position == "br":
                x_expr = "w-tw-10"
                y_expr = "h-th-10"
            elif position == "center":
                x_expr = "(w-tw)/2"
                y_expr = "(h-th)/2"
            
            # Escape text for drawtext
            # : and \ need escaping
            safe_text = text.replace(":", "\\:").replace("'", "'")
            
            # drawtext filter
            # alpha for opacity
            drawtext = f"drawtext=fontfile='{font_file}':text='{safe_text}':fontsize={font_size}:fontcolor={font_color}@{opacity}:x={x_expr}:y={y_expr}"
            
            cmd = [
                'ffmpeg', '-y',
                '-hwaccel', 'cuda',
                '-i', input_path,
                '-vf', drawtext,
                '-c:v', 'h264_nvenc',
                '-preset', 'p4',
                '-c:a', 'copy',
                output_path
            ]
        else:
            yield {"type": "error", "data": "No watermark image or text provided"}
            return
        
        print(f"Executing: {' '.join(cmd)}")
        async for update in self._run_ffmpeg_with_progress(cmd, await self.get_video_duration(input_path)):
            yield update
        yield {"type": "complete", "data": f"Watermark added to {os.path.basename(output_path)}"}

    def _json_to_srt(self, transcript_json):
        """Convert Whisper verbose_json output to SRT format."""
        segments = transcript_json.segments
        srt_content = ""
        
        def format_time(seconds):
            hours = int(seconds // 3600)
            minutes = int((seconds % 3600) // 60)
            secs = int(seconds % 60)
            millis = int((seconds - int(seconds)) * 1000)
            return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"

        for i, segment in enumerate(segments, start=1):
            start_time = format_time(segment.start)
            end_time = format_time(segment.end)
            text = segment.text.strip()
            
            srt_content += f"{i}\n{start_time} --> {end_time}\n{text}\n\n"
            
        return srt_content

    async def generate_subtitles(self, video_path, api_key, provider="openai"):
        """Generate subtitles using AI (OpenAI Whisper or Groq)."""
        yield {"type": "log", "data": "Extracting audio for transcription..."}
        
        # Extract audio to temp file
        temp_audio = video_path + ".temp.mp3"
        extract_cmd = [
            'ffmpeg', '-y',
            '-i', video_path,
            '-vn',
            '-acodec', 'libmp3lame',
            '-ar', '16000',  # 16kHz for Whisper
            '-ac', '1',  # Mono
            temp_audio
        ]
        
        process = await asyncio.create_subprocess_exec(
            *extract_cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        await process.wait()
        
        if process.returncode != 0:
            yield {"type": "error", "data": "Failed to extract audio"}
            return
        
        yield {"type": "log", "data": f"Sending audio to {provider} for transcription..."}
        
        try:
            if provider == "openai":
                client = OpenAI(api_key=api_key)
                with open(temp_audio, 'rb') as audio_file:
                    transcript = client.audio.transcriptions.create(
                        model="whisper-1",
                        file=audio_file,
                        response_format="srt"
                    )
            elif provider == "groq":
                client = OpenAI(
                    api_key=api_key,
                    base_url="https://api.groq.com/openai/v1"
                )
                with open(temp_audio, 'rb') as audio_file:
                    transcript = client.audio.transcriptions.create(
                        model="whisper-large-v3",
                        file=audio_file,
                        response_format="verbose_json"
                    )
                    transcript = self._json_to_srt(transcript)
            
            # Clean up temp file
            if os.path.exists(temp_audio):
                os.remove(temp_audio)
            
            yield {"type": "subtitle_generated", "content": transcript}
            
        except Exception as e:
            yield {"type": "error", "data": str(e)}
            if os.path.exists(temp_audio):
                os.remove(temp_audio)

    async def video_snapshot(self, input_path, output_path, time_pos):
        """Take a snapshot at specific time."""
        cmd = [
            'ffmpeg', '-y',
            '-ss', str(time_pos),
            '-i', input_path,
            '-frames:v', '1',
            '-q:v', '2',
            output_path
        ]
        
        print(f"Executing: {' '.join(cmd)}")
        
        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        await process.wait()
        
        if process.returncode == 0:
            yield {"type": "complete", "data": f"Snapshot saved to {os.path.basename(output_path)}"}
        else:
            yield {"type": "error", "data": "Snapshot failed"}

    async def batch_snapshot(self, input_path, output_dir, mode, value):
        """Batch take snapshots."""
        duration = await self.get_video_duration(input_path)
        basename = os.path.basename(input_path)
        name, _ = os.path.splitext(basename)
        
        # Calculate timestamps
        timestamps = []
        if mode == "interval":
            interval = float(value)
            t = 0
            while t < duration:
                timestamps.append(t)
                t += interval
        elif mode == "count":
            count = int(value)
            if count > 0:
                interval = duration / count
                for i in range(count):
                    timestamps.append(i * interval)
        
        total = len(timestamps)
        for i, t in enumerate(timestamps):
            output_path = os.path.join(output_dir, f"{name}_{i+1:03d}.jpg")
            
            cmd = [
                'ffmpeg', '-y',
                '-ss', str(t),
                '-i', input_path,
                '-frames:v', '1',
                '-q:v', '2',
                output_path
            ]
            
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            await process.wait()
            
            percent = ((i + 1) / total) * 100
            yield {
                "type": "progress",
                "data": {
                    "percent": percent,
                    "fps": "N/A",
                    "time": f"{i+1}/{total}",
                    "speed": "N/A",
                    "log": f"Snapshot {i+1} taken"
                }
            }
            
        yield {"type": "complete", "data": f"Taken {total} snapshots"}

    async def images_to_video(self, input_dir, output_path, fps=30, ext="jpg"):
        """Convert image sequence to video."""
        # Assume images are named sequentially or use glob
        # ffmpeg -framerate 30 -pattern_type glob -i '*.jpg' ...
        # Windows doesn't support glob pattern type well in ffmpeg builds usually.
        # Better to rename images or use %03d if they are already numbered.
        # For simplicity, we'll try to use sequence pattern if possible, or just all files.
        
        # Let's assume the user has a folder of images. We need to rename them to a sequence for ffmpeg
        # or use a file list. File list is safer.
        
        files = sorted([f for f in os.listdir(input_dir) if f.lower().endswith(f".{ext}")])
        if not files:
            yield {"type": "error", "data": "No images found"}
            return
            
        list_file = os.path.join(input_dir, "images_list.txt")
        with open(list_file, "w", encoding="utf-8") as f:
            for file in files:
                f.write(f"file '{file}'\n")
                f.write(f"duration {1/fps}\n")
        
        # Duplicate last image to hold the last frame
        with open(list_file, "a", encoding="utf-8") as f:
             f.write(f"file '{files[-1]}'\n")
        
        cmd = [
            'ffmpeg', '-y',
            '-f', 'concat',
            '-safe', '0',
            '-i', list_file,
            '-c:v', 'h264_nvenc',
            '-preset', 'p4',
            '-pix_fmt', 'yuv420p',
            output_path
        ]
        
        print(f"Executing: {' '.join(cmd)}")
        
        # Duration is roughly number of images / fps
        duration = len(files) / fps
        
        async for update in self._run_ffmpeg_with_progress(cmd, duration):
            yield update
            
        if os.path.exists(list_file):
            os.remove(list_file)
            
        yield {"type": "complete", "data": f"Video created at {os.path.basename(output_path)}"}

    async def extract_subtitle(self, input_path, output_path):
        """Extract subtitles from video."""
        # Check for subtitle streams
        cmd_probe = [
            'ffprobe', '-v', 'error', 
            '-select_streams', 's', 
            '-show_entries', 'stream=index:stream_tags=language', 
            '-of', 'csv=p=0', 
            input_path
        ]
        
        process = await asyncio.create_subprocess_exec(
            *cmd_probe,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        stdout, _ = await process.communicate()
        
        if not stdout:
            yield {"type": "error", "data": "No subtitle streams found"}
            return
            
        # Extract the first subtitle stream to SRT
        # output_path should end with .srt
        basename = os.path.basename(input_path)
        name, _ = os.path.splitext(basename)
        final_output = os.path.join(os.path.dirname(output_path), f"{name}.srt")
        
        cmd = [
            'ffmpeg', '-y',
            '-i', input_path,
            '-map', '0:s:0',
            final_output
        ]
        
        print(f"Executing: {' '.join(cmd)}")
        
        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        await process.wait()
        
        if process.returncode == 0:
            yield {"type": "complete", "data": f"Subtitle extracted to {os.path.basename(final_output)}"}
        else:
            yield {"type": "error", "data": "Subtitle extraction failed"}

    async def embed_subtitle(self, input_path, output_path, subtitle_path, mode="burn"):
        """Embed subtitle (burn or soft)."""
        cmd = ['ffmpeg', '-y', '-hwaccel', 'cuda', '-i', input_path]
        
        if mode == "burn":
            # Hardcode (burn)
            # Escape path
            sub_path_escaped = subtitle_path.replace('\\', '/').replace(':', '\\:')
            cmd.extend(['-vf', f"subtitles='{sub_path_escaped}'"])
            cmd.extend(['-c:v', 'h264_nvenc', '-preset', 'p4', '-c:a', 'copy'])
        else:
            # Softcode (mux)
            cmd.extend(['-i', subtitle_path])
            cmd.extend(['-c', 'copy', '-c:s', 'mov_text'])
            cmd.extend(['-map', '0', '-map', '1'])
            
        cmd.append(output_path)
        
        print(f"Executing: {' '.join(cmd)}")
        
        async for update in self._run_ffmpeg_with_progress(cmd, await self.get_video_duration(input_path)):
            yield update
            
        yield {"type": "complete", "data": f"Subtitle embedded to {os.path.basename(output_path)}"}

    async def split_media_segments_v2(self, input_path, output_path, segments):
        """Split media into segments."""
        import hashlib
        
        yield {"type": "log", "data": f"DEBUG: split_media_segments_v2 called with {len(segments)} segments"}
        split_dir = os.path.dirname(output_path)
        base_name = os.path.splitext(os.path.basename(input_path))[0]
        ext = os.path.splitext(input_path)[1]
        
        # Handle long filenames (Windows path limit is 260 chars)
        if len(base_name) > 50:
            name_hash = hashlib.md5(base_name.encode('utf-8')).hexdigest()[:8]
            original_name = base_name
            base_name = f"{base_name[:50]}_{name_hash}"
            yield {"type": "log", "data": f"⚠️ Filename too long, shortened from '{original_name}' to '{base_name}'"}
        
        os.makedirs(split_dir, exist_ok=True)
        yield {"type": "log", "data": f"Output directory: {split_dir}"}
        
        total_segments = len(segments)
        
        for i, seg in enumerate(segments):
            start = seg['start']
            end = seg['end']
            seg_duration = end - start
            
            output_file = os.path.join(split_dir, f"{base_name}_part{i+1:03d}{ext}")
            
            # Try stream copy first (fastest, lossless)
            cmd = [
                'ffmpeg', '-y',
                '-ss', str(start),
                '-i', input_path,
                '-t', str(seg_duration),
                '-c', 'copy',
                '-vn', # Ignore video
                output_file
            ]
            
            cmd_str = ' '.join(cmd)
            yield {"type": "log", "data": f"Executing (copy): {cmd_str}"}
            
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            self.process = process
            await process.wait()
            
            if process.returncode != 0:
                # Fallback: Re-encode
                stderr = await process.stderr.read()
                error_msg = stderr.decode('utf-8', errors='ignore')
                yield {"type": "log", "data": f"Stream copy failed (code {process.returncode}), trying re-encode..."}
                yield {"type": "log", "data": f"Error: {error_msg[:200]}"}
                
                cmd = [
                    'ffmpeg', '-y',
                    '-ss', str(start),
                    '-i', input_path,
                    '-t', str(seg_duration),
                    '-vn', # Ignore video
                    output_file
                ]
                
                cmd_str = ' '.join(cmd)
                yield {"type": "log", "data": f"Executing (re-encode): {cmd_str}"}
                
                process = await asyncio.create_subprocess_exec(
                    *cmd,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE
                )
                
                self.process = process
                await process.wait()
            
            if process.returncode != 0:
                stderr = await process.stderr.read()
                error_msg = stderr.decode('utf-8', errors='ignore')
                yield {"type": "error", "data": f"Failed to split segment {i+1}: {error_msg}"}
            else:
                yield {"type": "log", "data": f"✅ Segment {i+1} created: {os.path.basename(output_file)}"}
                
            percent = ((i + 1) / total_segments) * 100
            yield {"type": "progress", "data": {"percent": percent}}
            
        yield {"type": "complete", "data": f"Split into {total_segments} segments"}

    async def video_to_gif(self, input_path, output_path, fps=15, width=480):
        """Convert video to GIF with high quality palette."""
        
        # [0:v] fps=15,scale=480:-1:flags=lanczos,split [a][b];[a] palettegen [p];[b][p] paletteuse
        filter_complex = f"[0:v] fps={fps},scale={width}:-1:flags=lanczos,split [a][b];[a] palettegen [p];[b][p] paletteuse"
        
        cmd = [
            'ffmpeg', '-y',
            '-i', input_path,
            '-filter_complex', filter_complex,
            output_path
        ]
        
        print(f"Executing: {' '.join(cmd)}")
        
        # GIF generation can be slow, so we use get_video_duration for progress
        duration = await self.get_video_duration(input_path)
        
        async for update in self._run_ffmpeg_with_progress(cmd, duration):
            yield update
            
        yield {"type": "complete", "data": f"GIF created: {os.path.basename(output_path)}"}

    async def video_snapshot(self, input_path, output_path, start_time=0, end_time=None, interval=1, unit="秒"):
        """Take snapshots from video at intervals (seconds or frames)."""
        
        # Create output directory based on output_path (which might be a file path)
        # If output_path ends with extension, strip it and use as folder name
        output_dir = os.path.splitext(output_path)[0] + "_snapshots"
        os.makedirs(output_dir, exist_ok=True)
        
        yield {"type": "log", "data": f"Output directory: {output_dir}"}
        
        # Output filename pattern
        output_pattern = os.path.join(output_dir, "img_%03d.jpg")
        
        cmd = [
            'ffmpeg', '-y',
            '-ss', str(start_time)
        ]
        
        if end_time and end_time > start_time:
            cmd.extend(['-to', str(end_time)])
            
        cmd.extend(['-i', input_path])
        
        if unit == "帧":
            # Select every Nth frame: select=not(mod(n\,N))
            # Escape comma for filter: mod(n,N) -> mod(n\,N)
            # Note: n starts from 0 (first frame)
            select_filter = f"select=not(mod(n\,{int(interval)}))"
            cmd.extend([
                '-vf', select_filter,
                '-vsync', 'vfr'
            ])
        else:
            # Default: seconds
            if interval <= 0: interval = 1
            fps = 1.0 / interval
            cmd.extend(['-vf', f'fps={fps}'])
            
        cmd.extend([
            '-q:v', '2',  # High quality jpg
            output_pattern
        ])
        
        print(f"Executing: {' '.join(cmd)}")
        
        # Calculate duration for progress
        total_duration = (end_time if end_time else await self.get_video_duration(input_path)) - start_time
        if total_duration <= 0: total_duration = 1
        
        async for update in self._run_ffmpeg_with_progress(cmd, total_duration):
            yield update
            
        yield {"type": "complete", "data": f"Snapshots saved to {output_dir}"}
