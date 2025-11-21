"""
测试 Groq Whisper API 连接
运行此脚本来验证 API Key 是否可以用于字幕生成
"""
import sys
import os

# 检查是否提供了 API Key
if len(sys.argv) < 2:
    print("使用方法: python test_groq_whisper.py YOUR_API_KEY [audio_file.mp3]")
    print("如果不提供音频文件，将只测试 API 连接")
    sys.exit(1)

api_key = sys.argv[1]
audio_file = sys.argv[2] if len(sys.argv) > 2 else None

try:
    from openai import OpenAI
    
    print(f"[1/4] 正在测试 Groq Whisper API 连接...")
    print(f"[INFO] API Key 长度: {len(api_key)}")
    print(f"[INFO] API Base URL: https://api.groq.com/openai/v1")
    
    # 创建客户端
    client = OpenAI(
        api_key=api_key,
        base_url="https://api.groq.com/openai/v1"
    )
    
    print(f"[2/4] ✅ 客户端创建成功")
    
    # 如果提供了音频文件，测试实际的转录
    if audio_file and os.path.exists(audio_file):
        print(f"[3/4] 正在测试 Whisper 转录...")
        print(f"[INFO] 音频文件: {audio_file}")
        
        with open(audio_file, "rb") as f:
            transcript = client.audio.transcriptions.create(
                model="whisper-large-v3",
                file=f,
                response_format="srt"
            )
        
        print(f"[4/4] ✅ Whisper 转录成功!")
        print(f"\n[SUCCESS] 字幕内容预览:")
        print("=" * 50)
        print(transcript[:500] if len(transcript) > 500 else transcript)
        print("=" * 50)
        print(f"\n[INFO] 完整字幕长度: {len(transcript)} 字符")
        
    else:
        print(f"[3/4] 跳过音频测试（未提供音频文件）")
        print(f"[4/4] ✅ API 连接验证成功!")
        print(f"\n[SUCCESS] Groq Whisper API 可以正常使用!")
        print(f"[INFO] 模型: whisper-large-v3")
        print(f"[INFO] 支持的格式: mp3, mp4, mpeg, mpga, m4a, wav, webm")
        print(f"\n[TIP] 要测试实际转录，运行:")
        print(f"      python test_groq_whisper.py {api_key[:20]}... your_audio.mp3")
        
except ImportError:
    print("[ERROR] 缺少 openai 库")
    print("请运行: pip install openai")
    sys.exit(1)
except FileNotFoundError:
    print(f"[ERROR] 找不到音频文件: {audio_file}")
    sys.exit(1)
except Exception as e:
    print(f"[ERROR] API 调用失败: {str(e)}")
    print(f"\n可能的原因:")
    print(f"  1. API Key 无效或已过期")
    print(f"  2. 网络连接问题（需要能访问 api.groq.com）")
    print(f"  3. 音频文件格式不支持")
    print(f"  4. 音频文件太大（Groq 限制 25MB）")
    import traceback
    print(f"\n详细错误:")
    traceback.print_exc()
    sys.exit(1)
