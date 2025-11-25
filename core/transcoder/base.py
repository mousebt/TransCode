import asyncio
import os
import re
import json
import subprocess

class BaseTranscoder:
    """基础转码器类，提供 FFmpeg 执行和进度解析功能"""
    
    def __init__(self):
        self.process = None
        
    async def _run_ffmpeg_with_progress(self, cmd, duration):
        """Run FFmpeg command and yield progress updates."""
        try:
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            self.process = process
            
            # FFmpeg writes progress to stderr
            while True:
                try:
                    # Use readuntil to handle progress lines that might end with \r instead of \n
                    # FFmpeg uses \r to update the same line for progress
                    line = await process.stderr.readuntil(b'\r')
                except asyncio.IncompleteReadError as e:
                    line = e.partial
                    if not line:
                        break
                except Exception:
                    line = await process.stderr.readline()
                    if not line:
                        break
                if not line:
                    break
                    
                line_str = line.decode('utf-8', errors='ignore').strip()
                if not line_str:
                    continue
                    
                # Log raw output for debugging
                print(f"[DEBUG] {line_str}")
                
                # Parse progress
                # Frame=  200 fps= 50 q=28.0 size=    1024kB time=00:00:10.50 bitrate= 800.0kbits/s speed=2.5x
                if "time=" in line_str:
                    try:
                        time_match = re.search(r"time=(\d{2}):(\d{2}):(\d{2})\.(\d{2})", line_str)
                        if time_match:
                            h, m, s, ms = map(int, time_match.groups())
                            current_seconds = h * 3600 + m * 60 + s + ms / 100
                            
                            if duration > 0:
                                percent = min(100, (current_seconds / duration) * 100)
                                
                                # Extract speed
                                speed = "N/A"
                                speed_match = re.search(r"speed=\s*([\d\.]+)x", line_str)
                                if speed_match:
                                    speed = f"{speed_match.group(1)}x"
                                    
                                yield {
                                    "type": "progress",
                                    "data": {
                                        "percent": percent,
                                        "speed": speed,
                                        "time": f"{h:02d}:{m:02d}:{s:02d}",
                                        "log": line_str
                                    }
                                }
                    except Exception as e:
                        # print(f"[DEBUG] Error parsing progress: {e}")
                        pass
                
                # Also yield log for critical info or errors
                if "Error" in line_str or "Warning" in line_str:
                     yield {"type": "log", "data": line_str}

            await process.wait()
            
            if process.returncode != 0:
                yield {"type": "error", "data": f"FFmpeg exited with code {process.returncode}"}
            else:
                yield {"type": "complete", "data": "Task completed successfully"}
                
        except Exception as e:
            yield {"type": "error", "data": str(e)}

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
            
            if process.returncode == 0:
                return float(stdout.decode().strip())
            return 0
        except:
            return 0

    async def get_video_info(self, input_path):
        """Get video information using ffprobe."""
        cmd = [
            'ffprobe',
            '-v', 'quiet',
            '-print_format', 'json',
            '-show_format',
            '-show_streams',
            input_path
        ]
        
        try:
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            stdout, stderr = await process.communicate()
            
            if process.returncode == 0:
                data = json.loads(stdout.decode())
                
                # Parse and simplify
                info = {}
                if 'streams' in data:
                    for stream in data['streams']:
                        if stream.get('codec_type') == 'video':
                            info['width'] = stream.get('width')
                            info['height'] = stream.get('height')
                            info['codec'] = stream.get('codec_name')
                            info['duration'] = float(stream.get('duration', 0))
                            if 'bit_rate' in stream:
                                info['bitrate_kbps'] = int(stream['bit_rate']) / 1000
                            break
                            
                if 'format' in data:
                    if 'duration' not in info or info['duration'] == 0:
                        info['duration'] = float(data['format'].get('duration', 0))
                    if 'bitrate_kbps' not in info and 'bit_rate' in data['format']:
                        info['bitrate_kbps'] = int(data['format']['bit_rate']) / 1000
                        
                # Keep original data just in case
                info['format'] = data.get('format', {})
                info['streams'] = data.get('streams', [])
                
                return info
            return None
        except:
            return None

    def stop(self):
        """Stop the current process."""
        if self.process:
            try:
                self.process.terminate()
            except:
                pass
