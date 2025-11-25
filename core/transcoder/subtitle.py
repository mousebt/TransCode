import os
import asyncio
from openai import OpenAI
from .base import BaseTranscoder

class SubtitleTranscoder(BaseTranscoder):
    """字幕相关功能"""

    async def extract_subtitle(self, input_path, output_path):
        """Extract subtitle from video."""
        # Extract the first subtitle stream to SRT
        basename = os.path.basename(input_path)
        name, _ = os.path.splitext(basename)
        final_output = os.path.join(os.path.dirname(output_path), f"{name}.srt")
        
        cmd = [
            'ffmpeg', '-y',
            '-i', input_path,
            '-map', '0:s:0',
            final_output
        ]
        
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

    async def embed_subtitle(self, input_path, output_path, subtitle_path, mode="burn", **kwargs):
        """Embed subtitle (burn or soft)."""
        # Remove -hwaccel cuda because AV1 hardware decoding might not be supported or stable
        cmd = ['ffmpeg', '-y', '-i', input_path]
        
        if mode == "burn":
            # Hardcode (burn)
            sub_path_escaped = subtitle_path.replace('\\', '/').replace(':', '\\:')
            
            style_opts = []
            position = kwargs.get('position', 'bottom')
            margin_v = kwargs.get('margin_v', 20)
            
            if position == 'top':
                style_opts.append("Alignment=6")
            elif position == 'center':
                style_opts.append("Alignment=10")
            else: # bottom
                style_opts.append("Alignment=2")
                
            style_opts.append(f"MarginV={margin_v}")
            
            force_style = ""
            if style_opts:
                force_style = ":force_style='" + ",".join(style_opts) + "'"
            
            cmd.extend(['-vf', f"subtitles='{sub_path_escaped}'{force_style}"])
            
            # Smart encode settings: try to match source codec and quality
            info = await self.get_video_info(input_path)
            codec_name = info.get('codec_name', 'h264')
            pix_fmt = info.get('pix_fmt', 'yuv420p')
            
            encoder = 'h264_nvenc'
            encoder_opts = ['-preset', 'p4', '-cq', '19'] # High quality (lower is better)
            
            if codec_name == 'hevc':
                encoder = 'hevc_nvenc'
                # If source is 10-bit (e.g. yuv420p10le), try to keep it for HDR
                if '10' in pix_fmt:
                    encoder_opts.extend(['-pix_fmt', 'p010le'])
            else:
                # Force 8-bit for H.264 to avoid compatibility issues
                encoder_opts.extend(['-pix_fmt', 'yuv420p'])
            
            cmd.extend(['-c:v', encoder])
            cmd.extend(encoder_opts)
            cmd.extend(['-c:a', 'copy'])
        else:
            # Softcode (mux)
            cmd.extend(['-i', subtitle_path])
            cmd.extend(['-c', 'copy', '-c:s', 'mov_text'])
            cmd.extend(['-map', '0', '-map', '1'])
            
        cmd.append(output_path)
        
        duration = await self.get_video_duration(input_path)
        async for update in self._run_ffmpeg_with_progress(cmd, duration):
            yield update

    async def generate_subtitles(self, video_path, api_key, provider="openai", base_url=None, output_format="srt"):
        """Generate subtitles using AI."""
        
        # 1. Extract audio
        audio_file = video_path + ".temp.mp3"
        yield {"type": "log", "data": "Extracting audio for transcription..."}
        
        cmd = [
            'ffmpeg', '-y',
            '-i', video_path,
            '-vn',
            '-acodec', 'libmp3lame',
            '-q:a', '4',
            audio_file
        ]
        
        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        await process.wait()
        
        if not os.path.exists(audio_file):
            yield {"type": "error", "data": "Failed to extract audio"}
            return

        size = os.path.getsize(audio_file)
        yield {"type": "log", "data": f"Audio extracted, size: {size} bytes"}
        yield {"type": "log", "data": f"Sending audio to {provider} for transcription..."}
        
        try:
            transcript_content = ""
            
            if provider == "openai":
                client = OpenAI(api_key=api_key, base_url=base_url)
                with open(audio_file, "rb") as f:
                    transcript = client.audio.transcriptions.create(
                        model="whisper-1", 
                        file=f,
                        response_format=output_format
                    )
                transcript_content = transcript
                
            elif provider == "groq":
                client = OpenAI(api_key=api_key, base_url=base_url if base_url else "https://api.groq.com/openai/v1")
                with open(audio_file, "rb") as f:
                    transcript = client.audio.transcriptions.create(
                        model="whisper-large-v3",
                        file=f,
                        response_format="verbose_json"
                    )
                
                yield {"type": "log", "data": f"Groq response received. Text len: {len(transcript.text) if hasattr(transcript, 'text') else 'N/A'}"}
                
                if output_format == "srt":
                    transcript_content = self._json_to_srt(transcript)
                elif output_format == "vtt":
                    transcript_content = self._json_to_vtt(transcript)
                else:
                    transcript_content = transcript.text
            
            if transcript_content is None:
                transcript_content = ""
                
            yield {"type": "log", "data": f"Generated content length: {len(transcript_content)}"}
            
            # Yield the content to be saved by batch_processor
            yield {"type": "subtitle_generated", "content": transcript_content}
            yield {"type": "complete", "data": "Subtitle generated successfully"}
            
        except Exception as e:
            yield {"type": "error", "data": f"API Error: {str(e)}"}
        finally:
            if os.path.exists(audio_file):
                os.remove(audio_file)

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

    def _json_to_vtt(self, transcript_json):
        """Convert Whisper verbose_json output to VTT format."""
        segments = transcript_json.segments
        vtt_content = "WEBVTT\n\n"
        
        def format_time(seconds):
            hours = int(seconds // 3600)
            minutes = int((seconds % 3600) // 60)
            secs = int(seconds % 60)
            millis = int((seconds - int(seconds)) * 1000)
            return f"{hours:02d}:{minutes:02d}:{secs:02d}.{millis:03d}"
    
        for segment in segments:
            start_time = format_time(segment.start)
            end_time = format_time(segment.end)
            text = segment.text.strip()
            
            vtt_content += f"{start_time} --> {end_time}\n{text}\n\n"
            
        return vtt_content
