from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
import uvicorn
import os
import json
import asyncio
import tkinter as tk
from tkinter import filedialog
from core.transcoder import Transcoder

app = FastAPI()
transcoder = Transcoder()

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

def open_file_dialog():
    """Opens a native file dialog and returns the selected path."""
    root = tk.Tk()
    root.withdraw()
    root.attributes('-topmost', True)
    
    file_path = filedialog.askopenfilename(
        title="Select Video File",
        filetypes=[("Video Files", "*.mp4 *.mkv *.avi *.mov *.flv"), ("All Files", "*.*")]
    )
    root.destroy()
    return file_path

def open_directory_dialog():
    """Opens a directory selection dialog."""
    root = tk.Tk()
    root.withdraw()
    root.attributes('-topmost', True)
    
    directory = filedialog.askdirectory(
        title="Select Output Directory"
    )
    root.destroy()
    return directory

def open_subtitle_dialog():
    """Opens a subtitle file selection dialog."""
    root = tk.Tk()
    root.withdraw()
    root.attributes('-topmost', True)
    
    file_path = filedialog.askopenfilename(
        title="Select Subtitle File",
        filetypes=[("Subtitle Files", "*.srt *.ass *.ssa"), ("All Files", "*.*")]
    )
    root.destroy()
    return file_path

@app.get("/")
async def get():
    with open("static/index.html", "r", encoding="utf-8") as f:
        return HTMLResponse(f.read())

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            print(f"[DEBUG] Received WebSocket message: {message.get('type', 'unknown')}")
            
            if message['type'] == 'request_file_dialog':
                loop = asyncio.get_event_loop()
                file_path = await loop.run_in_executor(None, open_file_dialog)
                
                if file_path:
                    # Get video information
                    video_info = await transcoder.get_video_info(file_path)
                    
                    await websocket.send_json({
                        "type": "file_selected",
                        "path": file_path,
                        "name": os.path.basename(file_path),
                        "info": video_info
                    })
            
            elif message['type'] == 'select_output_directory':
                loop = asyncio.get_event_loop()
                directory = await loop.run_in_executor(None, open_directory_dialog)
                
                if directory:
                    await websocket.send_json({
                        "type": "output_directory_selected",
                        "path": directory
                    })
            
            elif message['type'] == 'select_subtitle_file':
                loop = asyncio.get_event_loop()
                file_path = await loop.run_in_executor(None, open_subtitle_dialog)
                
                if file_path:
                    await websocket.send_json({
                        "type": "subtitle_file_selected",
                        "path": file_path,
                        "name": os.path.basename(file_path)
                    })
            
            elif message['type'] == 'start_transcode':
                input_path = message['input_path']
                output_directory = message.get('output_directory', 'E:\\OUTPUT')
                codec = message.get('codec', 'h264_nvenc')
                preset = message.get('preset', 'p4')
                quality = message.get('quality', 28)
                hw_decode = message.get('hw_decode', True)
                resolution = message.get('resolution', 'original')
                burn_subtitle = message.get('burn_subtitle', False)
                subtitle_path = message.get('subtitle_path', None)
                
                # Create output directory if it doesn't exist
                os.makedirs(output_directory, exist_ok=True)
                
                # Generate output path
                basename = os.path.basename(input_path)
                name, ext = os.path.splitext(basename)
                output_path = os.path.join(output_directory, f"{name}_nvenc{ext}")
                
                await websocket.send_json({"type": "log", "data": f"🎬 Input: {basename}"})
                await websocket.send_json({"type": "log", "data": f"⚙️ Codec: {codec}, Preset: {preset}, Quality: {quality}, Resolution: {resolution}"})
                if burn_subtitle and subtitle_path:
                    await websocket.send_json({"type": "log", "data": f"📝 Subtitle: {os.path.basename(subtitle_path)}"})
                await websocket.send_json({"type": "log", "data": f"📁 Output: {output_path}"})
                
                async for update in transcoder.start_transcode(
                    input_path, output_path, codec, preset, quality, hw_decode, resolution, burn_subtitle, subtitle_path
                ):
                    await websocket.send_json(update)
            
            elif message['type'] == 'start_split':
                input_path = message['input_path']
                output_directory = message.get('output_directory', 'E:\\OUTPUT')
                split_duration = message.get('split_duration', 600)
                
                # Create output directory if it doesn't exist
                os.makedirs(output_directory, exist_ok=True)
                
                await websocket.send_json({"type": "log", "data": f"🎬 Input: {os.path.basename(input_path)}"})
                await websocket.send_json({"type": "log", "data": f"✂️ Split duration: {split_duration}s"})
                await websocket.send_json({"type": "log", "data": f"📁 Output directory: {output_directory}"})
                
                async for update in transcoder.split_video(input_path, output_directory, split_duration):
                    await websocket.send_json(update)

            elif message['type'] == 'start_split_custom':
                input_path = message['input_path']
                output_directory = message.get('output_directory', 'E:\\OUTPUT')
                segments = message.get('segments', [])
                
                # Create output directory if it doesn't exist
                os.makedirs(output_directory, exist_ok=True)
                
                await websocket.send_json({"type": "log", "data": f"🎬 Input: {os.path.basename(input_path)}"})
                await websocket.send_json({"type": "log", "data": f"✂️ Custom Split: {len(segments)} parts"})
                await websocket.send_json({"type": "log", "data": f"📁 Output directory: {output_directory}"})
                
                async for update in transcoder.split_video_custom(input_path, output_directory, segments):
                    await websocket.send_json(update)

            elif message['type'] == 'select_merge_audio_file':
                loop = asyncio.get_event_loop()
                # Open dialog for audio files
                file_path = await loop.run_in_executor(None, lambda: open_file_dialog(
                    filetypes=[("Audio files", "*.mp3 *.aac *.wav *.flac *.m4a"), ("All files", "*.*")]
                ))
                
                if file_path:
                    await websocket.send_json({
                        "type": "merge_audio_file_selected",
                        "path": file_path,
                        "name": os.path.basename(file_path)
                    })

            elif message['type'] == 'start_extract_audio':
                input_path = message['input_path']
                output_directory = message.get('output_directory', 'E:\\OUTPUT')
                audio_format = message.get('audio_format', 'mp3')
                
                os.makedirs(output_directory, exist_ok=True)
                
                await websocket.send_json({"type": "log", "data": f"🎬 Input: {os.path.basename(input_path)}"})
                await websocket.send_json({"type": "log", "data": f"🎵 Extracting Audio to: {audio_format.upper()}"})
                
                async for update in transcoder.extract_audio(input_path, output_directory, audio_format):
                    await websocket.send_json(update)

            elif message['type'] == 'start_merge_audio':
                input_path = message['input_path']
                output_directory = message.get('output_directory', 'E:\\OUTPUT')
                audio_path = message.get('audio_path')
                
                os.makedirs(output_directory, exist_ok=True)
                
                await websocket.send_json({"type": "log", "data": f"🎬 Video Input: {os.path.basename(input_path)}"})
                await websocket.send_json({"type": "log", "data": f"🎵 Audio Input: {os.path.basename(audio_path)}"})
                await websocket.send_json({"type": "log", "data": f"🔄 Merging..."})
                
                async for update in transcoder.merge_audio(input_path, audio_path, output_directory):
                    await websocket.send_json(update)

            elif message['type'] == 'start_generate_subtitle':
                print(f"[DEBUG] Received start_generate_subtitle request")
                input_path = message['input_path']
                api_key = message['api_key']
                api_base_url = message.get('api_base_url')
                provider = message.get('provider', 'openai')
                
                print(f"[DEBUG] Input path: {input_path}")
                print(f"[DEBUG] Provider: {provider}")
                print(f"[DEBUG] API Base URL: {api_base_url}")
                print(f"[DEBUG] API Key length: {len(api_key) if api_key else 0}")
                
                await websocket.send_json({"type": "log", "data": f"🎬 Input: {os.path.basename(input_path)}"})
                
                print(f"[DEBUG] Starting subtitle generation...")
                async for update in transcoder.generate_subtitles(input_path, api_key, api_base_url, provider):
                    print(f"[DEBUG] Sending update: {update.get('type', 'unknown')}")
                    await websocket.send_json(update)
                print(f"[DEBUG] Subtitle generation completed")

            elif message['type'] == 'save_generated_subtitle':
                content = message['content']
                input_path = message['input_path']
                output_directory = message.get('output_directory', 'E:\\OUTPUT')
                
                os.makedirs(output_directory, exist_ok=True)
                
                basename = os.path.basename(input_path)
                name, _ = os.path.splitext(basename)
                output_path = os.path.join(output_directory, f"{name}.srt")
                
                try:
                    with open(output_path, "w", encoding="utf-8") as f:
                        f.write(content)
                    await websocket.send_json({"type": "log", "data": f"✅ Subtitle saved to: {output_path}"})
                except Exception as e:
                    await websocket.send_json({"type": "error", "data": f"Failed to save subtitle: {str(e)}"})

            elif message['type'] == 'burn_generated_subtitle':
                content = message['content']
                input_path = message['input_path']
                output_directory = message.get('output_directory', 'E:\\OUTPUT')
                
                # Transcode settings
                codec = message.get('codec', 'h264_nvenc')
                preset = message.get('preset', 'p4')
                quality = message.get('quality', 28)
                hw_decode = message.get('hw_decode', True)
                resolution = message.get('resolution', 'original')
                position = message.get('position', 'bottom') # Not used in backend yet, but good to have
                style = message.get('style', 'outline') # Not used in backend yet
                
                os.makedirs(output_directory, exist_ok=True)
                
                # Save subtitle to temp file
                temp_srt = input_path + ".temp.srt"
                try:
                    with open(temp_srt, "w", encoding="utf-8") as f:
                        f.write(content)
                    
                    basename = os.path.basename(input_path)
                    name, ext = os.path.splitext(basename)
                    output_path = os.path.join(output_directory, f"{name}_subbed{ext}")
                    
                    await websocket.send_json({"type": "log", "data": f"🎬 Input: {basename}"})
                    await websocket.send_json({"type": "log", "data": f"🔥 Burning generated subtitles..."})
                    await websocket.send_json({"type": "log", "data": f"📁 Output: {output_path}"})
                    
                    # Map position/style to force_style
                    style_opts = []
                    if position == 'bottom': style_opts.append('Alignment=2')
                    elif position == 'top': style_opts.append('Alignment=6')
                    elif position == 'center': style_opts.append('Alignment=10')
                    
                    if style == 'outline': style_opts.append('Outline=1,Shadow=0')
                    elif style == 'box': style_opts.append('BorderStyle=3,Outline=0,Shadow=0')
                    elif style == 'glow': style_opts.append('Outline=1,Shadow=2')
                    
                    subtitle_style = ','.join(style_opts)
                    
                    async for update in transcoder.start_transcode(
                        input_path, output_path, codec, preset, quality, hw_decode, resolution, 
                        burn_subtitle=True, subtitle_path=temp_srt, subtitle_style=subtitle_style
                    ):
                        await websocket.send_json(update)
                        
                except Exception as e:
                    await websocket.send_json({"type": "error", "data": f"Error burning subtitle: {str(e)}"})
                finally:
                    if os.path.exists(temp_srt):
                        os.remove(temp_srt)
                    
    except WebSocketDisconnect:
        print("Client disconnected")

if __name__ == "__main__":
    import webbrowser
    import threading
    import time
    
    def open_browser():
        time.sleep(1.5)
        webbrowser.open("http://127.0.0.1:8000")
    
    threading.Thread(target=open_browser, daemon=True).start()
    
    print("🚀 Starting NVENC Transcoder...")
    print("📡 Server running at http://127.0.0.1:8000")
    uvicorn.run(app, host="127.0.0.1", port=8000)
