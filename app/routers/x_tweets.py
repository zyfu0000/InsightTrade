"""
X/Twitter 推文分析 API 路由
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List, Dict
from datetime import datetime
from app.tools.x_analysis_tool import (
    analyze_tweets_with_gemini,
    analyze_tweet_sentiment,
    analyze_tweet_trends,
    analyze_tweet_summary,
    load_analysis_cache,
    save_analysis_cache,
    get_analysis_cache_file_path
)

router = APIRouter(prefix="/api/x-tweets", tags=["X/Twitter"])


class TweetAnalysisRequest(BaseModel):
    """推文分析请求模型"""
    tweets_data: List[Dict]
    analysis_type: str = "summary"  # summary, sentiment, trends, custom
    custom_prompt: Optional[str] = None
    api_key: Optional[str] = None


class TweetAnalysisResponse(BaseModel):
    """推文分析响应模型"""
    success: bool
    result: Optional[str] = None
    error: Optional[str] = None
    from_cache: bool = False


@router.post("/analyze")
async def analyze_tweets(request: TweetAnalysisRequest):
    """
    分析 X/Twitter 推文
    
    - **tweets_data**: 推文数据列表
    - **analysis_type**: 分析类型 (summary/sentiment/trends/custom)
    - **custom_prompt**: 自定义分析提示词（当 analysis_type 为 custom 时使用）
    - **api_key**: Gemini API 密钥（可选）
    """
    try:
        if not request.tweets_data:
            return {
                "success": False,
                "data": None,
                "message": "推文数据为空"
            }
        
        # 根据分析类型调用不同的分析函数
        if request.analysis_type == "sentiment":
            result = analyze_tweet_sentiment(request.tweets_data, request.api_key)
        elif request.analysis_type == "trends":
            result = analyze_tweet_trends(request.tweets_data, request.api_key)
        elif request.analysis_type == "summary":
            result = analyze_tweet_summary(request.tweets_data, request.api_key)
        elif request.analysis_type == "custom" and request.custom_prompt:
            result = analyze_tweets_with_gemini(
                request.tweets_data, 
                request.custom_prompt,
                request.api_key
            )
        else:
            return {
                "success": False,
                "data": None,
                "message": "无效的分析类型或缺少自定义提示词"
            }
        
        # 返回统一格式
        if result.get("success"):
            return {
                "success": True,
                "data": {
                    "analysis": result.get("result", ""),
                    "analysis_type": request.analysis_type,
                    "tweet_count": len(request.tweets_data),
                    "model_used": result.get("model", ""),
                    "timestamp": result.get("timestamp", ""),
                    "cached": result.get("from_cache", False)
                },
                "message": "分析完成"
            }
        else:
            return {
                "success": False,
                "data": None,
                "message": result.get("error", "分析失败")
            }
        
    except Exception as e:
        return {
            "success": False,
            "data": None,
            "message": str(e)
        }


@router.get("/history")
async def get_analysis_history():
    """
    获取推文分析历史记录
    """
    try:
        cache_data = load_analysis_cache()
        
        # 将缓存数据转换为历史记录列表
        history_list = []
        for cache_key, cache_item in cache_data.items():
            history_list.append({
                "analysis": cache_item.get('result', ''),
                "analysis_type": cache_item.get('analysis_type', 'summary'),
                "tweet_count": cache_item.get('tweet_count', 0),
                "model_used": "gemini (cached)",
                "timestamp": datetime.fromtimestamp(cache_item.get('timestamp', 0)).isoformat(),
                "cached": True
            })
        
        # 按时间戳倒序排序
        history_list.sort(key=lambda x: x['timestamp'], reverse=True)
        
        return {
            "success": True,
            "data": history_list,
            "message": f"获取到 {len(history_list)} 条历史记录"
        }
        
    except Exception as e:
        return {
            "success": False,
            "data": [],
            "message": str(e)
        }


@router.delete("/cache/clear")
async def clear_cache():
    """
    清除所有 X 推文分析缓存
    """
    try:
        cache_file = get_analysis_cache_file_path()
        
        if cache_file.exists():
            # 清空缓存文件
            save_analysis_cache({})
            return {
                "success": True,
                "data": None,
                "message": "缓存已清除"
            }
        else:
            return {
                "success": True,
                "data": None,
                "message": "缓存文件不存在"
            }
        
    except Exception as e:
        return {
            "success": False,
            "data": None,
            "message": f"清除缓存失败: {str(e)}"
        }


@router.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "ok", "service": "X/Twitter Analysis"}


# 示例推文数据结构说明
@router.get("/example-tweet-structure")
async def get_example_tweet_structure():
    """
    获取推文数据结构示例
    """
    return {
        "example": {
            "id": "1234567890",
            "text": "这是推文内容",
            "created_at": "2024-01-01T12:00:00Z",
            "retweet_count": 10,
            "favorite_count": 20,
            "reply_count": 5,
            "url": "https://twitter.com/user/status/1234567890",
            "user": {
                "screen_name": "username",
                "name": "User Name",
                "followers_count": 1000
            }
        }
    }
