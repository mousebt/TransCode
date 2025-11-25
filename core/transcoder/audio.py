import os
import asyncio
from .base import BaseTranscoder

class AudioTranscoder(BaseTranscoder):
    """音频相关功能"""

    async def extract_audio(self, input_path, output_path, format="mp3"):
        """Extract audio from video."""
        # First check if the input file has an audio stream
        info = await self.get_video_info(input_path)
        if not info:
            yield {"type": "error", "data": "无法获取文件信息"}
            return
            
        # Check for audio stream
        has_audio = False
        if 'streams' in info:
            for stream in info['streams']:
                if stream.get('codec_type') == 'audio':
                    has_audio = True
                    break
        
        if not has_audio:
            yield {"type": "error", "data": "该文件不包含音频流,无法提取音频"}
            return
        
        cmd = [
            'ffmpeg', '-y',
            '-i', input_path,
            '-vn',
            '-acodec', 'libmp3lame' if format == 'mp3' else 'copy',
            output_path
        ]
        
        duration = await self.get_video_duration(input_path)
        async for update in self._run_ffmpeg_with_progress(cmd, duration):
            yield update
            
        yield {"type": "complete", "data": f"音频已提取到 {os.path.basename(output_path)}"}

    async def merge_audio(self, video_path, audio_path, output_path):
        """Merge video and audio."""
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
        
        duration = await self.get_video_duration(video_path)
        async for update in self._run_ffmpeg_with_progress(cmd, duration):
            yield update

    async def normalize_audio(self, input_path, output_path):
        """Normalize audio loudness."""
        # loudnorm filter
        cmd = [
            'ffmpeg', '-y',
            '-i', input_path,
            '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11',
            '-c:v', 'copy',
            output_path
        ]
        
        duration = await self.get_video_duration(input_path)
        async for update in self._run_ffmpeg_with_progress(cmd, duration):
            yield update
