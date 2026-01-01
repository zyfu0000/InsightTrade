"""
YouTube 视频分析工具
使用 Gemini API 直接分析 YouTube 视频内容
"""
import os
import re
import json
import time
import hashlib
import requests
from pathlib import Path
from typing import Optional


def extract_video_id(video_url: str) -> str:
    """从各种格式的URL中提取YouTube视频ID"""
    patterns = [
        r'(?:https?://)?(?:www\.)?youtube\.com/watch\?.*v=([a-zA-Z0-9_-]{11})',
        r'(?:https?://)?youtu\.be/([a-zA-Z0-9_-]{11})',
        r'(?:https?://)?(?:www\.)?youtube\.com/embed/([a-zA-Z0-9_-]{11})',
        r'(?:https?://)?(?:www\.)?youtube\.com/v/([a-zA-Z0-9_-]{11})',
        r'(?:https?://)?m\.youtube\.com/watch\?.*v=([a-zA-Z0-9_-]{11})',
    ]
    
    for pattern in patterns:
        match = re.search(pattern, video_url)
        if match:
            video_id = match.group(1)
            if len(video_id) == 11:
                return video_id
    
    print(f"⚠️ 无法从URL提取视频ID: {video_url}")
    return ""


def get_cache_file_path() -> Path:
    """获取缓存文件路径"""
    # 在项目根目录创建缓存目录
    cache_dir = Path(__file__).parent.parent.parent / "data" / "cache"
    cache_dir.mkdir(parents=True, exist_ok=True)
    return cache_dir / "youtube_analysis_cache.json"


def generate_cache_key(video_url: str, analysis_prompt: str) -> str:
    """生成缓存键值"""
    content = f"{video_url}|{analysis_prompt}"
    return hashlib.md5(content.encode('utf-8')).hexdigest()


def load_cache() -> dict:
    """从JSON文件加载缓存"""
    cache_file = get_cache_file_path()
    try:
        if cache_file.exists():
            with open(cache_file, 'r', encoding='utf-8') as f:
                cache_data = json.load(f)
                print(f"✅ 已加载缓存文件，包含 {len(cache_data)} 条记录")
                return cache_data
        else:
            print("ℹ️ 缓存文件不存在，将创建新缓存")
            return {}
    except Exception as e:
        print(f"⚠️ 加载缓存文件失败: {e}")
        return {}


def save_cache(cache_data: dict):
    """保存缓存到JSON文件"""
    cache_file = get_cache_file_path()
    try:
        with open(cache_file, 'w', encoding='utf-8') as f:
            json.dump(cache_data, f, indent=2, ensure_ascii=False)
        print(f"✅ 缓存已保存到 {cache_file}，包含 {len(cache_data)} 条记录")
    except Exception as e:
        print(f"❌ 保存缓存文件失败: {e}")


def get_cached_result(video_url: str, analysis_prompt: str) -> str:
    """从缓存中获取分析结果"""
    cache_key = generate_cache_key(video_url, analysis_prompt)
    cache_data = load_cache()
    
    if cache_key in cache_data:
        cached_result = cache_data[cache_key]
        print(f"🎯 找到缓存结果，视频: {video_url[:50]}...")
        return cached_result.get('result', '')
    
    return ""


def save_analysis_result(video_url: str, analysis_prompt: str, result: str):
    """保存分析结果到缓存"""
    cache_key = generate_cache_key(video_url, analysis_prompt)
    cache_data = load_cache()
    
    cache_data[cache_key] = {
        'video_url': video_url,
        'analysis_prompt': analysis_prompt,
        'result': result,
        'timestamp': time.time()
    }
    
    save_cache(cache_data)
    print(f"💾 分析结果已缓存，视频: {video_url[:50]}...")


def analyze_youtube_video(
    video_url: str, 
    analysis_prompt: str = "请总结这个视频的主要内容",
    api_key: Optional[str] = None
) -> dict:
    """
    使用 Gemini API 分析 YouTube 视频
    
    Args:
        video_url: YouTube 视频URL
        analysis_prompt: 分析提示词
        api_key: Gemini API密钥，如果不提供则从环境变量获取
        
    Returns:
        dict: 包含分析结果和状态的字典
    """
    try:
        # 首先检查缓存
        cached_result = get_cached_result(video_url, analysis_prompt)
        if cached_result:
            print("🎯 使用缓存结果，跳过API调用")
            # 提取视频ID用于返回
            video_id = extract_video_id(video_url)
            return {
                "success": True,
                "result": cached_result,
                "video_id": video_id,
                "timestamp": str(time.time()),
                "from_cache": True
            }
        
        # 获取API密钥
        if not api_key:
            api_key = os.getenv('GEMINI_API_KEY') or os.getenv('GOOGLE_API_KEY')
        
        if not api_key:
            return {
                "success": False,
                "error": "需要设置GEMINI_API_KEY或GOOGLE_API_KEY环境变量"
            }
        
        # 验证视频URL
        video_id = extract_video_id(video_url)
        if not video_id:
            return {
                "success": False,
                "error": "无法从提供的URL中提取有效的视频ID"
            }
        
        print(f"🎥 提取的视频ID: {video_id}")
        print(f"📺 原始URL: {video_url}")
        
        # 可用的模型列表
        available_models = [
            {"name": "gemini-3-pro-preview", "timeout": 300},
            {"name": "gemini-3-flash-preview", "timeout": 300},
            {"name": "gemini-2.5-flash", "timeout": 300},
            {"name": "gemini-2.5-flash-lite", "timeout": 300},
            {"name": "gemini-2.5-pro", "timeout": 300},
            {"name": "gemini-2.0-flash", "timeout": 300},
            {"name": "gemini-2.0-flash-lite", "timeout": 300},
        ]
        
        headers = {
            "x-goog-api-key": api_key,
            "Content-Type": "application/json"
        }
        
        request_data = {
            "contents": [{
                "parts": [
                    {"text": f"{analysis_prompt}\n\n请基于视频实际内容进行分析，用中文回复。"},
                    {
                        "file_data": {
                            "file_uri": video_url
                        }
                    }
                ]
            }]
        }
        
        # 逐个尝试模型
        last_error = None
        for i, model in enumerate(available_models):
            model_name = model["name"]
            timeout = model["timeout"]
            
            api_url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent"
            
            print(f"🤖 尝试模型 {i+1}/{len(available_models)}: {model_name}")
            
            try:
                start_time = time.time()
                response = requests.post(
                    api_url,
                    headers=headers,
                    json=request_data,
                    timeout=timeout
                )
                
                elapsed_time = time.time() - start_time
                print(f"📊 HTTP状态码: {response.status_code} (耗时: {elapsed_time:.2f}秒)")
                
                if response.status_code == 200:
                    result = response.json()
                    
                    if "candidates" in result and len(result["candidates"]) > 0:
                        candidate = result["candidates"][0]
                        if "content" in candidate and "parts" in candidate["content"]:
                            content_parts = candidate["content"]["parts"]
                            if len(content_parts) > 0 and "text" in content_parts[0]:
                                analysis_text = content_parts[0]["text"]
                                print(f"✅ 模型 {model_name} 分析成功")
                                
                                final_result = f"✅ Gemini {model_name} 视频分析结果：\n\n{analysis_text}"
                                
                                # 保存到缓存
                                save_analysis_result(video_url, analysis_prompt, final_result)
                                
                                return {
                                    "success": True,
                                    "result": final_result,
                                    "video_id": video_id,
                                    "model": model_name,
                                    "timestamp": str(time.time()),
                                    "from_cache": False
                                }
                
                last_error = f"模型 {model_name} 调用失败: HTTP {response.status_code}"
                
            except requests.exceptions.Timeout:
                print(f"⏰ 模型 {model_name} 请求超时")
                last_error = f"模型 {model_name} 超时"
            except Exception as e:
                print(f"❌ 模型 {model_name} 错误: {e}")
                last_error = f"模型 {model_name} 错误: {e}"
        
        return {
            "success": False,
            "error": f"所有Gemini模型都调用失败。最后错误：{last_error}"
        }
            
    except Exception as e:
        print(f"❌ 未知错误: {e}")
        return {
            "success": False,
            "error": f"处理视频时发生异常：{e}"
        }
