import os
import asyncio
import time
from .base import BaseTranscoder

class VideoDownloader(BaseTranscoder):
    """视频下载相关功能"""

    async def download_video(self, url, output_path, config):
        """Download video using yt-dlp."""
        import yt_dlp
        
        yield {"type": "log", "data": f"开始下载: {url}"}
        
        # 用于在线程间传递进度信息
        progress_data = {
            'percent': 0,
            'speed': '-',
            'eta': '-',
            'downloaded': '0 MB',
            'total': '0 MB'
        }
        
        # 进度回调函数
        def progress_hook(d):
            if d['status'] == 'downloading':
                # 计算百分比
                if 'total_bytes' in d:
                    total = d['total_bytes']
                    downloaded = d.get('downloaded_bytes', 0)
                    percent = (downloaded / total * 100) if total > 0 else 0
                elif 'total_bytes_estimate' in d:
                    total = d['total_bytes_estimate']
                    downloaded = d.get('downloaded_bytes', 0)
                    percent = (downloaded / total * 100) if total > 0 else 0
                else:
                    percent = 0
                
                # 格式化速度
                speed = d.get('speed', 0)
                if speed:
                    if speed > 1024 * 1024:
                        speed_str = f"{speed / (1024 * 1024):.2f} MB/s"
                    elif speed > 1024:
                        speed_str = f"{speed / 1024:.2f} KB/s"
                    else:
                        speed_str = f"{speed:.0f} B/s"
                else:
                    speed_str = '-'
                
                # 格式化 ETA
                eta = d.get('eta', 0)
                if eta:
                    eta_str = f"{eta}s"
                else:
                    eta_str = '-'
                
                # 格式化下载量
                downloaded_bytes = d.get('downloaded_bytes', 0)
                total_bytes = d.get('total_bytes') or d.get('total_bytes_estimate', 0)
                
                downloaded_str = f"{downloaded_bytes / (1024 * 1024):.1f} MB"
                total_str = f"{total_bytes / (1024 * 1024):.1f} MB" if total_bytes else '? MB'
                
                # 更新进度数据
                progress_data['percent'] = percent
                progress_data['speed'] = speed_str
                progress_data['eta'] = eta_str
                progress_data['downloaded'] = downloaded_str
                progress_data['total'] = total_str
                
            elif d['status'] == 'finished':
                progress_data['percent'] = 100
                progress_data['speed'] = '-'
                progress_data['eta'] = '0s'
        
        # Configure yt-dlp options
        ydl_opts = {
            # Use directory and template to handle various extensions
            'outtmpl': os.path.join(os.path.dirname(output_path), '%(title)s.%(ext)s'),
            'progress_hooks': [progress_hook],
            'quiet': True,
            'no_warnings': True,
            'continuedl': True,       # 显式开启断点续传
            'retries': 10,            # 网络错误重试次数
            'fragment_retries': 10,   # 分片下载重试次数
        }
        
        if config.get('proxy'):
            ydl_opts['proxy'] = config['proxy']
            
        if config.get('playlist'):
            ydl_opts['noplaylist'] = False
        else:
            ydl_opts['noplaylist'] = True
        
        # 字幕下载
        if config.get('subtitle'):
            ydl_opts['writesubtitles'] = True
            ydl_opts['writeautomaticsub'] = True
            ydl_opts['subtitleslangs'] = ['zh-CN', 'zh-Hans', 'zh', 'en']
            
        if config.get('audio_only'):
            ydl_opts['format'] = 'bestaudio/best'
            ydl_opts['postprocessors'] = [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }]
        else:
            # 使用自定义格式或默认最佳质量
            ydl_opts['format'] = config.get('format', 'bestvideo+bestaudio/best')
        
        # 设置输出容器格式
        container = config.get('container')
        if container:
            ydl_opts['merge_output_format'] = container
            # 如果需要重新封装，添加 postprocessor
            if not config.get('audio_only'):
                ydl_opts['postprocessors'] = ydl_opts.get('postprocessors', []) + [{
                    'key': 'FFmpegVideoRemuxer',
                    'preferedformat': container,
                }]
        
        loop = asyncio.get_event_loop()
        download_complete = False
        download_error = None
        
        def run_download():
            nonlocal download_complete, download_error
            try:
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    ydl.download([url])
                download_complete = True
            except Exception as e:
                download_error = str(e)
                download_complete = True
        
        # 在后台线程启动下载
        download_task = loop.run_in_executor(None, run_download)
        
        # 定期检查进度并 yield
        last_percent = -1
        while not download_complete:
            await asyncio.sleep(0.5)  # 每 0.5 秒更新一次
            
            current_percent = progress_data['percent']
            
            # 只在进度变化时更新
            if abs(current_percent - last_percent) > 0.1 or current_percent == 100:
                yield {
                    "type": "progress",
                    "data": {
                        "percent": current_percent,
                        "speed": progress_data['speed'],
                        "fps": '-',  # 下载没有 fps
                        "time": f"{progress_data['downloaded']} / {progress_data['total']}",
                        "log": f"下载中: {current_percent:.1f}% | 速度: {progress_data['speed']} | ETA: {progress_data['eta']}"
                    }
                }
                last_percent = current_percent
        
        # 等待下载任务完成
        await download_task
        
        if download_error:
            yield {"type": "error", "data": f"下载失败: {download_error}"}
        else:
            yield {"type": "complete", "data": "下载完成"}
