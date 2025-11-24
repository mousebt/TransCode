"""
批处理任务管理器
管理批量转码任务的队列和执行
"""
import asyncio
from typing import List, Dict, Callable, Optional
from dataclasses import dataclass
from enum import Enum
import os

class TaskStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

@dataclass
class BatchTask:
    """批处理任务"""
    id: int
    input_path: str
    output_path: str
    operation: str  # 新增操作类型字段
    config: Dict
    status: TaskStatus = TaskStatus.PENDING
    progress: float = 0.0
    error_message: str = ""
    
    def get_filename(self) -> str:
        """获取文件名"""
        return os.path.basename(self.input_path)

class BatchProcessor:
    def __init__(self, transcoder):
        self.transcoder = transcoder
        self.tasks: List[BatchTask] = []
        self.current_task: Optional[BatchTask] = None
        self.is_running = False
        self.is_paused = False
        self.task_id_counter = 0
        
        # 回调函数
        self.on_task_start: Optional[Callable] = None
        self.on_task_progress: Optional[Callable] = None
        self.on_task_complete: Optional[Callable] = None
        self.on_task_error: Optional[Callable] = None
        self.on_all_complete: Optional[Callable] = None
    
    def add_task(self, input_path: str, output_path: str, operation: str, config: Dict) -> int:
        """添加任务到队列"""
        task = BatchTask(
            id=self.task_id_counter,
            input_path=input_path,
            output_path=output_path,
            operation=operation,
            config=config
        )
        self.tasks.append(task)
        self.task_id_counter += 1
        return task.id
    
    def add_tasks(self, file_paths: List[str], output_dir: str, operation: str, config: Dict):
        """批量添加任务"""
        for file_path in file_paths:
            basename = os.path.basename(file_path)
            name, ext = os.path.splitext(basename)
            # 根据操作类型调整输出扩展名
            out_ext = ext
            if operation == "视频转GIF":
                out_ext = ".gif"
            elif operation in ["音频提取", "音频转换"]:
                out_ext = f".{config.get('format', 'mp3')}"
            elif operation == "视频截图":
                out_ext = ".jpg"
                
            output_path = os.path.join(output_dir, f"{name}_output{out_ext}")
            self.add_task(file_path, output_path, operation, config)
    
    def remove_task(self, task_id: int):
        """移除任务"""
        self.tasks = [t for t in self.tasks if t.id != task_id]
    
    def clear_completed(self):
        """清除已完成的任务"""
        self.tasks = [t for t in self.tasks if t.status not in [TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.CANCELLED]]
    
    def clear_all(self):
        """清除所有任务"""
        if not self.is_running:
            self.tasks = []
    
    def get_task(self, task_id: int) -> Optional[BatchTask]:
        """获取指定任务"""
        for task in self.tasks:
            if task.id == task_id:
                return task
        return None
    
    def get_pending_tasks(self) -> List[BatchTask]:
        """获取待处理任务"""
        return [t for t in self.tasks if t.status == TaskStatus.PENDING]
    
    def stop(self):
        """停止处理"""
        self.is_running = False
        self.is_paused = False
        if self.transcoder:
            self.transcoder.stop()
    
    def get_statistics(self) -> Dict:
        """获取统计信息"""
        total = len(self.tasks)
        pending = len([t for t in self.tasks if t.status == TaskStatus.PENDING])
        running = len([t for t in self.tasks if t.status == TaskStatus.RUNNING])
        completed = len([t for t in self.tasks if t.status == TaskStatus.COMPLETED])
        failed = len([t for t in self.tasks if t.status == TaskStatus.FAILED])
        
        return {
            "total": total,
            "pending": pending,
            "running": running,
            "completed": completed,
            "failed": failed,
            "progress": (completed / total * 100) if total > 0 else 0
        }
    
    async def process_all(self):
        """处理所有任务"""
        self.is_running = True
        
        # 记录本批次的任务（只统计待处理的任务）
        batch_task_ids = [t.id for t in self.get_pending_tasks()]
        
        while self.is_running:
            # 检查是否暂停
            if self.is_paused:
                await asyncio.sleep(0.1)
                continue
            
            # 获取下一个待处理任务
            pending_tasks = self.get_pending_tasks()
            if not pending_tasks:
                break
            
            task = pending_tasks[0]
            await self.process_task(task)
        
        self.is_running = False
        
        # 所有任务完成回调（只统计本批次的任务）
        if self.on_all_complete:
            batch_tasks = [t for t in self.tasks if t.id in batch_task_ids]
            completed = len([t for t in batch_tasks if t.status == TaskStatus.COMPLETED])
            failed = len([t for t in batch_tasks if t.status == TaskStatus.FAILED])
            self.on_all_complete({
                "total": len(batch_tasks),
                "completed": completed,
                "failed": failed
            })
    
    async def process_task(self, task: BatchTask):
        """处理单个任务"""
        self.current_task = task
        task.status = TaskStatus.RUNNING
        
        # 任务开始回调
        if self.on_task_start:
            self.on_task_start(task)
        
        try:
            generator = None
            
            # 根据操作类型分发任务
            if task.operation in ["视频转码", "批量转码", "单视频转码"]:
                generator = self.transcoder.start_transcode(
                    task.input_path,
                    task.output_path,
                    codec=task.config.get('codec', 'h264_nvenc'),
                    quality=task.config.get('quality', 23),
                    bitrate=task.config.get('bitrate'),
                    resolution=task.config.get('resolution', 'original'),
                    hw_decode=task.config.get('hw_decode', True)
                )
            elif task.operation in ["视频分割", "音频分割"]:
                # 视频/音频分割逻辑
                # 注意：split_video_custom 需要输出目录而不是文件路径
                output_dir = os.path.dirname(task.output_path)
                generator = self.transcoder.split_video_custom(
                    task.input_path,
                    output_dir,
                    task.config.get('segments', [])
                )
            elif task.operation == "视频合并":
                generator = self.transcoder.merge_videos(
                    task.config.get('files', []),  # 修复：使用正确的键名
                    task.output_path,
                    reencode=task.config.get('reencode', False)
                )
            elif task.operation == "视频裁剪":
                generator = self.transcoder.crop_video(
                    task.input_path,
                    task.output_path,
                    task.config.get('x'),
                    task.config.get('y'),
                    task.config.get('width'),
                    task.config.get('height')
                )
            elif task.operation == "视频旋转":
                generator = self.transcoder.rotate_video(
                    task.input_path,
                    task.output_path,
                    task.config.get('mode')
                )
            elif task.operation == "添加水印":
                generator = self.transcoder.add_watermark(
                    task.input_path,
                    task.output_path,
                    task.config.get('watermark_path'),
                    task.config.get('position'),
                    task.config.get('opacity', 0.5),
                    task.config.get('scale', 1.0)
                )
            elif task.operation == "音频提取":
                generator = self.transcoder.extract_audio(
                    task.input_path,
                    task.output_path,
                    task.config.get('format', 'mp3')
                )
            elif task.operation == "音频合并":
                generator = self.transcoder.merge_audio(
                    task.input_path,
                    task.config.get('audio_path'),
                    task.output_path
                )
            elif task.operation == "音频标准化":
                generator = self.transcoder.normalize_audio(
                    task.input_path,
                    task.output_path
                )
            elif task.operation == "音频转换":
                # 复用 extract_audio 或 start_transcode
                generator = self.transcoder.extract_audio(
                    task.input_path,
                    task.output_path,
                    task.config.get('format', 'mp3')
                )
            elif task.operation == "视频转GIF":
                generator = self.transcoder.video_to_gif(
                    task.input_path,
                    task.output_path,
                    task.config.get('fps', 15),
                    task.config.get('width', 480)
                )
            elif task.operation == "视频截图":
                generator = self.transcoder.video_snapshot(
                    task.input_path,
                    task.output_path,
                    task.config.get('time', 0)
                )
            elif task.operation == "批量截图":
                generator = self.transcoder.batch_snapshot(
                    task.input_path,
                    os.path.dirname(task.output_path),
                    task.config.get('mode'),
                    task.config.get('value')
                )
            elif task.operation == "图片序列转视频":
                generator = self.transcoder.images_to_video(
                    task.input_path, # 这里是文件夹路径
                    task.output_path,
                    task.config.get('fps', 30),
                    task.config.get('ext', 'jpg')
                )
            elif task.operation == "提取字幕":
                generator = self.transcoder.extract_subtitle(
                    task.input_path,
                    task.output_path
                )
            elif task.operation == "嵌入字幕":
                generator = self.transcoder.embed_subtitle(
                    task.input_path,
                    task.output_path,
                    task.config.get('subtitle_path'),
                    task.config.get('mode', 'burn')
                )
            elif task.operation == "音频分割":
                generator = self.transcoder.split_media_segments_v2(
                    task.input_path,
                    task.output_path,
                    task.config.get('segments')
                )
            else:
                raise ValueError(f"Unknown operation: {task.operation}")

            if generator:
                async for update in generator:
                    if update['type'] == 'progress':
                        task.progress = update['data'].get('percent', 0)
                        if self.on_task_progress:
                            self.on_task_progress(task, update['data'])
                    elif update['type'] == 'complete':
                        task.status = TaskStatus.COMPLETED
                        task.progress = 100
                        if self.on_task_complete:
                            self.on_task_complete(task)
            else:
                # 如果没有生成器返回，可能意味着操作未实现
                raise NotImplementedError(f"Operation {task.operation} not implemented in Transcoder")
        
        except Exception as e:
            task.status = TaskStatus.FAILED
            task.error_message = str(e)
            if self.on_task_error:
                self.on_task_error(task, str(e))
        
        self.current_task = None
    
    def pause(self):
        """暂停处理"""
        self.is_paused = True
    
    def resume(self):
        """恢复处理"""
        self.is_paused = False
    
    def stop(self):
        """停止处理"""
        self.is_running = False
        if self.current_task:
            self.current_task.status = TaskStatus.CANCELLED
