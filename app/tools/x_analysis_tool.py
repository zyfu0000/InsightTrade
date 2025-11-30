"""
X/Twitter 推文分析工具
使用 Gemini API 分析推文内容（情感、趋势、摘要等）
"""
import os
import json
import hashlib
import time
import requests
from pathlib import Path
from typing import List, Dict, Optional


def get_analysis_cache_file_path() -> Path:
    """获取分析缓存文件路径"""
    cache_dir = Path(__file__).parent.parent.parent / "data" / "cache"
    cache_dir.mkdir(parents=True, exist_ok=True)
    return cache_dir / "x_analysis_cache.json"


def generate_analysis_cache_key(tweets_data: List[Dict], analysis_type: str = "summary") -> str:
    """生成分析缓存键值"""
    tweet_ids = [str(tweet.get('id', '')) for tweet in tweets_data]
    content = f"{','.join(tweet_ids)}|{analysis_type}"
    return hashlib.md5(content.encode('utf-8')).hexdigest()


def load_analysis_cache() -> dict:
    """从JSON文件加载分析缓存"""
    cache_file = get_analysis_cache_file_path()
    try:
        if cache_file.exists():
            with open(cache_file, 'r', encoding='utf-8') as f:
                cache_data = json.load(f)
                print(f"✅ 已加载X分析缓存文件，包含 {len(cache_data)} 条记录")
                return cache_data
        else:
            print("ℹ️ X分析缓存文件不存在，将创建新缓存")
            return {}
    except Exception as e:
        print(f"⚠️ 加载X分析缓存文件失败: {e}")
        return {}


def save_analysis_cache(cache_data: dict):
    """保存分析缓存到JSON文件"""
    cache_file = get_analysis_cache_file_path()
    try:
        with open(cache_file, 'w', encoding='utf-8') as f:
            json.dump(cache_data, f, indent=2, ensure_ascii=False)
        print(f"✅ X分析缓存已保存到 {cache_file}")
    except Exception as e:
        print(f"❌ 保存X分析缓存文件失败: {e}")


def get_cached_analysis(tweets_data: List[Dict], analysis_type: str = "summary") -> Optional[str]:
    """从缓存中获取分析结果"""
    cache_key = generate_analysis_cache_key(tweets_data, analysis_type)
    cache_data = load_analysis_cache()
    
    if cache_key in cache_data:
        cached_result = cache_data[cache_key]
        # 检查缓存是否过期（6小时）
        if time.time() - cached_result.get('timestamp', 0) < 21600:
            print(f"🎯 找到缓存分析结果，类型: {analysis_type}")
            return cached_result.get('result', '')
    
    return None


def save_analysis_result(tweets_data: List[Dict], analysis_type: str, result: str):
    """保存分析结果到缓存"""
    cache_key = generate_analysis_cache_key(tweets_data, analysis_type)
    cache_data = load_analysis_cache()
    
    cache_data[cache_key] = {
        'analysis_type': analysis_type,
        'result': result,
        'tweet_count': len(tweets_data),
        'timestamp': time.time()
    }
    
    save_analysis_cache(cache_data)
    print(f"💾 X分析结果已缓存，类型: {analysis_type}")


def analyze_tweets_with_gemini(
    tweets_data: List[Dict], 
    analysis_prompt: str = "请总结这些推文的主要内容和趋势",
    api_key: Optional[str] = None
) -> dict:
    """
    使用Gemini分析推文内容
    
    Args:
        tweets_data: 推文数据列表
        analysis_prompt: 分析提示词
        api_key: Gemini API密钥
        
    Returns:
        dict: 包含分析结果和状态的字典
    """
    try:
        if not api_key:
            api_key = os.getenv('GEMINI_API_KEY') or os.getenv('GOOGLE_API_KEY')
        
        if not api_key:
            return {
                "success": False,
                "error": "需要设置GEMINI_API_KEY或GOOGLE_API_KEY环境变量"
            }
        
        if not tweets_data:
            return {
                "success": False,
                "error": "没有推文数据可供分析"
            }
        
        # 检查缓存
        cached_result = get_cached_analysis(tweets_data, "custom")
        if cached_result:
            print("🎯 使用缓存分析结果")
            return {
                "success": True,
                "result": cached_result,
                "from_cache": True
            }
        
        print(f"🤖 正在使用Gemini分析 {len(tweets_data)} 条推文")
        
        # 构造推文文本
        tweet_texts = []
        for i, tweet in enumerate(tweets_data, 1):
            user_info = tweet.get('user', {})
            tweet_text = f"""
推文 {i}:
用户: @{user_info.get('screen_name', 'unknown')} ({user_info.get('name', 'Unknown')})
粉丝数: {user_info.get('followers_count', 0)}
内容: {tweet.get('text', '')}
转发: {tweet.get('retweet_count', 0)} | 点赞: {tweet.get('favorite_count', 0)} | 回复: {tweet.get('reply_count', 0)}
时间: {tweet.get('created_at', '')}
"""
            tweet_texts.append(tweet_text)
        
        all_tweets_text = "\n".join(tweet_texts)
        
        api_url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent"
        
        headers = {
            "x-goog-api-key": api_key,
            "Content-Type": "application/json"
        }
        
        request_data = {
            "contents": [{
                "parts": [
                    {"text": f"{analysis_prompt}\n\n以下是需要分析的推文数据：\n\n{all_tweets_text}\n\n请用中文进行详细分析。"}
                ]
            }]
        }
        
        print("📡 正在调用Gemini API分析推文...")
        
        response = requests.post(
            api_url,
            headers=headers,
            json=request_data,
            timeout=120
        )
        
        print(f"📊 HTTP状态码: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            
            if "candidates" in result and len(result["candidates"]) > 0:
                candidate = result["candidates"][0]
                if "content" in candidate and "parts" in candidate["content"]:
                    content_parts = candidate["content"]["parts"]
                    if len(content_parts) > 0 and "text" in content_parts[0]:
                        analysis_text = content_parts[0]["text"]
                        print(f"✅ Gemini分析成功")
                        
                        final_result = f"✅ Gemini推文分析结果：\n\n{analysis_text}"
                        
                        # 保存到缓存
                        save_analysis_result(tweets_data, "custom", final_result)
                        
                        return {
                            "success": True,
                            "result": final_result,
                            "from_cache": False
                        }
            
            return {
                "success": False,
                "error": "API响应格式异常"
            }
        else:
            error_info = ""
            try:
                error_data = response.json()
                error_info = json.dumps(error_data, indent=2, ensure_ascii=False)
            except:
                error_info = response.text
            
            return {
                "success": False,
                "error": f"API调用失败: HTTP {response.status_code}",
                "details": error_info
            }
                
    except Exception as e:
        print(f"❌ 未知错误: {e}")
        return {
            "success": False,
            "error": f"分析推文时发生异常：{e}"
        }


def analyze_tweet_sentiment(tweets_data: List[Dict], api_key: Optional[str] = None) -> dict:
    """分析推文情感倾向"""
    sentiment_prompt = """
请对这些推文进行情感分析，包括：
1. 整体情感倾向（积极/中性/消极）
2. 情感分布比例
3. 主要情感关键词
4. 情感变化趋势（如果有时间序列）
5. 具体的情感表达分析

请提供详细的分析报告。
"""
    return analyze_tweets_with_gemini(tweets_data, sentiment_prompt, api_key)


def analyze_tweet_trends(tweets_data: List[Dict], api_key: Optional[str] = None) -> dict:
    """分析推文趋势和热点"""
    trend_prompt = """
请对这些推文进行趋势分析，包括：
1. 主要讨论话题和热点
2. 关键词频率分析
3. 用户参与度分析（转发、点赞、回复数据）
4. 影响力用户识别
5. 话题发展趋势
6. 潜在的病毒式传播内容

请提供详细的趋势分析报告。
"""
    return analyze_tweets_with_gemini(tweets_data, trend_prompt, api_key)


def analyze_tweet_summary(tweets_data: List[Dict], api_key: Optional[str] = None) -> dict:
    """生成推文摘要"""
    summary_prompt = """
请对这些推文进行摘要分析，包括：
1. 主要内容概述
2. 重要观点提取
3. 关键信息总结
4. 用户互动概况
5. 时间线总结

请提供简洁明了的摘要报告。
"""
    return analyze_tweets_with_gemini(tweets_data, summary_prompt, api_key)
