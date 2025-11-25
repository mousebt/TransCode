from .video import VideoTranscoder
from .audio import AudioTranscoder
from .subtitle import SubtitleTranscoder
from .downloader import VideoDownloader

class Transcoder(VideoTranscoder, AudioTranscoder, SubtitleTranscoder, VideoDownloader):
    """
    统一转码器类
    继承所有子模块的功能，保持对外接口一致
    """
    def __init__(self):
        super().__init__()
