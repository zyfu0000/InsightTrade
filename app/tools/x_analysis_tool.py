"""
X/Twitter 推文分析工具
使用项目配置的大模型分析推文内容（情感、趋势、摘要等）
"""
import os
import json
import hashlib
import time
import logging
import requests
from pathlib import Path
from typing import List, Dict, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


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
                logger.info(f"✅ 已加载X分析缓存文件，包含 {len(cache_data)} 条记录")
                return cache_data
        else:
            logger.info("ℹ️ X分析缓存文件不存在，将创建新缓存")
            return {}
    except Exception as e:
        logger.warning(f"⚠️ 加载X分析缓存文件失败: {e}")
        return {}


def save_analysis_cache(cache_data: dict):
    """保存分析缓存到JSON文件"""
    cache_file = get_analysis_cache_file_path()
    try:
        with open(cache_file, 'w', encoding='utf-8') as f:
            json.dump(cache_data, f, indent=2, ensure_ascii=False)
        logger.info(f"✅ X分析缓存已保存到 {cache_file}")
    except Exception as e:
        logger.error(f"❌ 保存X分析缓存文件失败: {e}")


def get_cached_analysis(tweets_data: List[Dict], analysis_type: str = "summary") -> Optional[str]:
    """从缓存中获取分析结果"""
    cache_key = generate_analysis_cache_key(tweets_data, analysis_type)
    cache_data = load_analysis_cache()
    
    if cache_key in cache_data:
        cached_result = cache_data[cache_key]
        # 检查缓存是否过期（6小时）
        if time.time() - cached_result.get('timestamp', 0) < 21600:
            logger.info(f"🎯 找到缓存分析结果，类型: {analysis_type}")
            return cached_result.get('result', '')
    
    return None


def save_analysis_result(tweets_data: List[Dict], analysis_type: str, result: str, model_name: str = ""):
    """保存分析结果到缓存"""
    cache_key = generate_analysis_cache_key(tweets_data, analysis_type)
    cache_data = load_analysis_cache()
    
    cache_data[cache_key] = {
        'analysis_type': analysis_type,
        'result': result,
        'tweet_count': len(tweets_data),
        'model': model_name,
        'timestamp': time.time()
    }
    
    save_analysis_cache(cache_data)
    logger.info(f"💾 X分析结果已缓存，类型: {analysis_type}")


def get_llm_config() -> Dict:
    """
    从项目配置中获取大模型配置
    
    Returns:
        dict: 包含 provider, model_name, api_key, backend_url 的配置
    """
    try:
        from app.services.simple_analysis_service import get_provider_and_url_by_model_sync
        from app.core.unified_config import unified_config
        
        # 获取系统配置的默认模型（使用快速分析模型）
        model_name = unified_config.get_quick_analysis_model()
        if not model_name:
            model_name = "qwen-turbo"  # 默认回退
        
        logger.info(f"📝 使用模型: {model_name}")
        
        # 获取模型的完整配置
        config = get_provider_and_url_by_model_sync(model_name)
        config["model_name"] = model_name
        
        return config
        
    except Exception as e:
        logger.error(f"❌ 获取LLM配置失败: {e}")
        # 回退到环境变量
        return {
            "provider": "google",
            "model_name": "gemini-2.5-flash",
            "api_key": os.getenv('GEMINI_API_KEY') or os.getenv('GOOGLE_API_KEY'),
            "backend_url": "https://generativelanguage.googleapis.com/v1beta"
        }


def call_openai_compatible_api(
    prompt: str,
    provider: str,
    model_name: str,
    api_key: str,
    backend_url: str
) -> Dict:
    """
    调用 OpenAI 兼容的 API
    
    Args:
        prompt: 提示词
        provider: 供应商名称
        model_name: 模型名称
        api_key: API 密钥
        backend_url: API 基础 URL
        
    Returns:
        dict: 包含 success, result/error 的响应
    """
    try:
        # 构建请求 URL
        if provider == "google":
            # Google Gemini 使用不同的 API 格式
            api_url = f"{backend_url}/models/{model_name}:generateContent"
            headers = {
                "x-goog-api-key": api_key,
                "Content-Type": "application/json"
            }
            request_data = {
                "contents": [{
                    "parts": [{"text": prompt}]
                }]
            }
        else:
            # OpenAI 兼容格式
            api_url = f"{backend_url}/chat/completions"
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            }
            request_data = {
                "model": model_name,
                "messages": [
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.7,
                "max_tokens": 4096
            }
        
        logger.info(f"📡 正在调用 {provider} API ({model_name})...")
        
        response = requests.post(
            api_url,
            headers=headers,
            json=request_data,
            timeout=120
        )
        
        logger.info(f"📊 HTTP状态码: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            
            # 解析响应
            if provider == "google":
                # Gemini 响应格式
                if "candidates" in result and len(result["candidates"]) > 0:
                    candidate = result["candidates"][0]
                    if "content" in candidate and "parts" in candidate["content"]:
                        content_parts = candidate["content"]["parts"]
                        if len(content_parts) > 0 and "text" in content_parts[0]:
                            return {
                                "success": True,
                                "result": content_parts[0]["text"],
                                "model": model_name
                            }
            else:
                # OpenAI 兼容响应格式
                if "choices" in result and len(result["choices"]) > 0:
                    message = result["choices"][0].get("message", {})
                    content = message.get("content", "")
                    if content:
                        return {
                            "success": True,
                            "result": content,
                            "model": model_name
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
            
    except requests.exceptions.Timeout:
        return {
            "success": False,
            "error": "请求超时，请稍后重试"
        }
    except Exception as e:
        logger.error(f"❌ API调用异常: {e}")
        return {
            "success": False,
            "error": f"API调用异常: {e}"
        }


def analyze_tweets_with_llm(
    tweets_data: List[Dict], 
    analysis_prompt: str = "请总结这些推文的主要内容和趋势",
    api_key: Optional[str] = None
) -> dict:
    """
    使用项目配置的大模型分析推文内容
    
    Args:
        tweets_data: 推文数据列表
        analysis_prompt: 分析提示词
        api_key: API密钥（可选，优先使用项目配置）
        
    Returns:
        dict: 包含分析结果和状态的字典
    """
    try:
        if not tweets_data:
            return {
                "success": False,
                "error": "没有推文数据可供分析"
            }
        
        # 检查缓存
        cached_result = get_cached_analysis(tweets_data, "custom")
        if cached_result:
            logger.info("🎯 使用缓存分析结果")
            return {
                "success": True,
                "result": cached_result,
                "from_cache": True,
                "model": "cached",
                "timestamp": datetime.now().isoformat()
            }
        
        # 获取 LLM 配置
        llm_config = get_llm_config()
        provider = llm_config.get("provider", "google")
        model_name = llm_config.get("model_name", "gemini-2.5-flash")
        config_api_key = llm_config.get("api_key")
        backend_url = llm_config.get("backend_url", "")
        
        # 使用传入的 api_key 或配置中的
        final_api_key = api_key or config_api_key
        
        if not final_api_key:
            return {
                "success": False,
                "error": "未配置 API 密钥，请在系统设置中配置大模型"
            }
        
        logger.info(f"🤖 正在使用 {provider}/{model_name} 分析 {len(tweets_data)} 条推文")
        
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
        
        # 构建完整提示词
        full_prompt = f"{analysis_prompt}\n\n以下是需要分析的推文数据：\n\n{all_tweets_text}\n\n请用中文进行详细分析。"
        
        # 调用 API
        response = call_openai_compatible_api(
            prompt=full_prompt,
            provider=provider,
            model_name=model_name,
            api_key=final_api_key,
            backend_url=backend_url
        )
        
        if response.get("success"):
            analysis_text = response.get("result", "")
            final_result = f"✅ {model_name} 推文分析结果：\n\n{analysis_text}"
            
            # 保存到缓存
            save_analysis_result(tweets_data, "custom", final_result, model_name)
            
            return {
                "success": True,
                "result": final_result,
                "from_cache": False,
                "model": model_name,
                "timestamp": datetime.now().isoformat()
            }
        else:
            return response
                
    except Exception as e:
        logger.error(f"❌ 分析推文时发生异常: {e}")
        return {
            "success": False,
            "error": f"分析推文时发生异常：{e}"
        }


# 保持向后兼容的别名
def analyze_tweets_with_gemini(
    tweets_data: List[Dict], 
    analysis_prompt: str = "请总结这些推文的主要内容和趋势",
    api_key: Optional[str] = None
) -> dict:
    """向后兼容的别名，实际调用 analyze_tweets_with_llm"""
    return analyze_tweets_with_llm(tweets_data, analysis_prompt, api_key)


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
    return analyze_tweets_with_llm(tweets_data, sentiment_prompt, api_key)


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
    return analyze_tweets_with_llm(tweets_data, trend_prompt, api_key)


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
    return analyze_tweets_with_llm(tweets_data, summary_prompt, api_key)


def search_and_analyze_tweets(
    query: str, 
    limit: int = 20, 
    analysis_type: str = "summary",
    x_username: str = None, 
    x_password: str = None
) -> dict:
    """
    搜索并分析X推文
    
    Args:
        query: 搜索查询
        limit: 推文数量限制
        analysis_type: 分析类型 (summary/sentiment/trends)
        x_username: X用户名
        x_password: X密码
    
    Returns:
        分析结果
    """
    try:
        from app.tools.x_scraper_tool import scrape_x_tweets_sync
        
        # 1. 抓取推文
        logger.info(f"🔍 正在搜索推文: {query}")
        tweets_data = scrape_x_tweets_sync(query, limit, x_username, x_password)
        
        if not tweets_data:
            return {
                "success": False,
                "error": f"未能获取到推文数据。可能原因：\n1. 网络连接问题\n2. X账号认证失败\n3. 搜索查询无结果\n\n💡 请检查X账号设置和网络连接。"
            }
        
        logger.info(f"✅ 成功获取 {len(tweets_data)} 条推文")
        
        # 2. 进行分析
        if analysis_type == "sentiment":
            result = analyze_tweet_sentiment(tweets_data)
        elif analysis_type == "trends":
            result = analyze_tweet_trends(tweets_data)
        else:
            result = analyze_tweet_summary(tweets_data)
        
        # 添加推文数据到结果
        if result.get("success"):
            result["tweets"] = tweets_data
            result["tweet_count"] = len(tweets_data)
        
        return result
        
    except Exception as e:
        return {
            "success": False,
            "error": f"搜索和分析过程中发生错误：{e}"
        }


def analyze_user_tweets(
    username: str, 
    limit: int = 20, 
    analysis_type: str = "summary",
    x_username: str = None, 
    x_password: str = None
) -> dict:
    """
    分析指定用户的推文
    
    Args:
        username: 目标用户名
        limit: 推文数量限制
        analysis_type: 分析类型 (summary/sentiment/trends)
        x_username: X登录用户名
        x_password: X登录密码
    
    Returns:
        分析结果
    """
    try:
        from app.tools.x_scraper_tool import scrape_x_user_tweets_sync
        
        # 1. 抓取用户推文
        logger.info(f"👤 正在获取用户 @{username} 的推文")
        tweets_data = scrape_x_user_tweets_sync(username, limit, x_username, x_password)
        
        if not tweets_data:
            return {
                "success": False,
                "error": f"未能获取到用户 @{username} 的推文数据。可能原因：\n1. 用户不存在或账号已私有\n2. X账号认证失败\n3. 网络连接问题\n\n💡 请检查用户名和X账号设置。"
            }
        
        logger.info(f"✅ 成功获取用户 @{username} 的 {len(tweets_data)} 条推文")
        
        # 2. 进行分析
        if analysis_type == "sentiment":
            result = analyze_tweet_sentiment(tweets_data)
        elif analysis_type == "trends":
            result = analyze_tweet_trends(tweets_data)
        else:
            result = analyze_tweet_summary(tweets_data)
        
        # 添加推文数据到结果
        if result.get("success"):
            result["tweets"] = tweets_data
            result["tweet_count"] = len(tweets_data)
            result["target_user"] = username
        
        return result
        
    except Exception as e:
        return {
            "success": False,
            "error": f"分析用户推文过程中发生错误：{e}"
        }
