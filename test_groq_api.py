"""
测试 Groq API 连接
运行此脚本来验证 API Key 是否有效
"""
import sys

# 检查是否提供了 API Key
if len(sys.argv) < 2:
    print("使用方法: python test_groq_api.py YOUR_API_KEY")
    sys.exit(1)

api_key = sys.argv[1]

try:
    from openai import OpenAI
    
    print(f"[1/3] 正在测试 Groq API 连接...")
    print(f"[INFO] API Key 长度: {len(api_key)}")
    
    # 创建客户端
    client = OpenAI(
        api_key=api_key,
        base_url="https://api.groq.com/openai/v1"
    )
    
    print(f"[2/3] 正在测试 API 调用...")
    
    # 测试一个简单的调用（列出模型）
    try:
        # Groq 使用 OpenAI 兼容的 API
        # 我们可以尝试一个简单的聊天完成来测试连接
        response = client.chat.completions.create(
            model="llama3-8b-8192",  # Groq 的一个免费模型
            messages=[{"role": "user", "content": "Say 'test' if you can hear me"}],
            max_tokens=10
        )
        print(f"[3/3] ✅ API 连接成功!")
        print(f"[INFO] 响应: {response.choices[0].message.content}")
        print(f"\n[SUCCESS] Groq API 工作正常!")
        print(f"[INFO] 你可以使用此 API Key 进行字幕生成")
        
    except Exception as e:
        print(f"[ERROR] API 调用失败: {str(e)}")
        print(f"\n可能的原因:")
        print(f"  1. API Key 无效或已过期")
        print(f"  2. 网络连接问题")
        print(f"  3. Groq 服务暂时不可用")
        sys.exit(1)
        
except ImportError:
    print("[ERROR] 缺少 openai 库")
    print("请运行: pip install openai")
    sys.exit(1)
except Exception as e:
    print(f"[ERROR] 未知错误: {str(e)}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
