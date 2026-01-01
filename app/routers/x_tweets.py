"""
X/Twitter 推文分析 API 路由
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List, Dict
from datetime import datetime
import logging

from app.tools.x_analysis_tool import (
    analyze_tweets_with_llm,
    analyze_tweet_sentiment,
    analyze_tweet_trends,
    analyze_tweet_summary,
    search_and_analyze_tweets,
    analyze_user_tweets,
    load_analysis_cache,
    save_analysis_cache,
    get_analysis_cache_file_path
)
from app.tools.x_scraper_tool import (
    scrape_x_tweets_sync,
    scrape_x_user_tweets_sync,
    load_x_account_config,
    save_x_account_config,
    get_x_account_status,
    clear_x_tweets_cache
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/x-tweets", tags=["X/Twitter"])


# ==================== 请求/响应模型 ====================

class TweetAnalysisRequest(BaseModel):
    """推文分析请求模型"""
    tweets_data: List[Dict]
    analysis_type: str = "summary"  # summary, sentiment, trends, custom
    custom_prompt: Optional[str] = None
    api_key: Optional[str] = None


class SearchTweetsRequest(BaseModel):
    """搜索推文请求模型"""
    query: str
    limit: int = 20
    analysis_type: str = "summary"  # summary, sentiment, trends


class UserTweetsRequest(BaseModel):
    """用户推文请求模型"""
    username: str
    limit: int = 20
    analysis_type: str = "summary"  # summary, sentiment, trends


class XAccountConfigRequest(BaseModel):
    """X账号配置请求模型"""
    username: str
    password: str


# ==================== 分析相关 API ====================

@router.post("/analyze")
async def analyze_tweets(request: TweetAnalysisRequest):
    """
    分析 X/Twitter 推文
    
    - **tweets_data**: 推文数据列表
    - **analysis_type**: 分析类型 (summary/sentiment/trends/custom)
    - **custom_prompt**: 自定义分析提示词（当 analysis_type 为 custom 时使用）
    - **api_key**: API 密钥（可选，优先使用系统配置）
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
            result = analyze_tweets_with_llm(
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
                    "timestamp": result.get("timestamp", datetime.now().isoformat()),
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
        logger.error(f"❌ 分析推文失败: {e}")
        return {
            "success": False,
            "data": None,
            "message": str(e)
        }


# ==================== 搜索和抓取 API ====================

@router.post("/search")
async def search_tweets(request: SearchTweetsRequest):
    """
    搜索并分析 X 推文
    
    - **query**: 搜索关键词
    - **limit**: 推文数量限制 (5-50)
    - **analysis_type**: 分析类型 (summary/sentiment/trends)
    """
    try:
        if not request.query:
            return {
                "success": False,
                "data": None,
                "message": "搜索关键词不能为空"
            }
        
        # 限制推文数量
        limit = max(5, min(50, request.limit))
        
        # 搜索并分析
        result = search_and_analyze_tweets(
            query=request.query,
            limit=limit,
            analysis_type=request.analysis_type
        )
        
        if result.get("success"):
            return {
                "success": True,
                "data": {
                    "analysis": result.get("result", ""),
                    "analysis_type": request.analysis_type,
                    "tweet_count": result.get("tweet_count", 0),
                    "tweets": result.get("tweets", []),
                    "model_used": result.get("model", ""),
                    "timestamp": result.get("timestamp", datetime.now().isoformat()),
                    "cached": result.get("from_cache", False),
                    "query": request.query
                },
                "message": "搜索和分析完成"
            }
        else:
            return {
                "success": False,
                "data": None,
                "message": result.get("error", "搜索失败")
            }
        
    except Exception as e:
        logger.error(f"❌ 搜索推文失败: {e}")
        return {
            "success": False,
            "data": None,
            "message": str(e)
        }


@router.post("/user/{username}")
async def get_user_tweets(username: str, request: UserTweetsRequest = None):
    """
    获取并分析指定用户的推文
    
    - **username**: 用户名（不含@符号）
    - **limit**: 推文数量限制 (5-50)
    - **analysis_type**: 分析类型 (summary/sentiment/trends)
    """
    try:
        if not username:
            return {
                "success": False,
                "data": None,
                "message": "用户名不能为空"
            }
        
        # 处理请求参数
        limit = 20
        analysis_type = "summary"
        if request:
            limit = max(5, min(50, request.limit))
            analysis_type = request.analysis_type
        
        # 获取并分析用户推文
        result = analyze_user_tweets(
            username=username,
            limit=limit,
            analysis_type=analysis_type
        )
        
        if result.get("success"):
            return {
                "success": True,
                "data": {
                    "analysis": result.get("result", ""),
                    "analysis_type": analysis_type,
                    "tweet_count": result.get("tweet_count", 0),
                    "tweets": result.get("tweets", []),
                    "model_used": result.get("model", ""),
                    "timestamp": result.get("timestamp", datetime.now().isoformat()),
                    "cached": result.get("from_cache", False),
                    "target_user": username
                },
                "message": "用户推文分析完成"
            }
        else:
            return {
                "success": False,
                "data": None,
                "message": result.get("error", "获取用户推文失败")
            }
        
    except Exception as e:
        logger.error(f"❌ 获取用户推文失败: {e}")
        return {
            "success": False,
            "data": None,
            "message": str(e)
        }


@router.post("/scrape/search")
async def scrape_search_tweets(request: SearchTweetsRequest):
    """
    仅抓取推文（不进行分析）
    
    - **query**: 搜索关键词
    - **limit**: 推文数量限制 (5-50)
    """
    try:
        if not request.query:
            return {
                "success": False,
                "data": None,
                "message": "搜索关键词不能为空"
            }
        
        limit = max(5, min(50, request.limit))
        
        # 仅抓取推文
        tweets = scrape_x_tweets_sync(request.query, limit)
        
        if tweets:
            return {
                "success": True,
                "data": {
                    "tweets": tweets,
                    "tweet_count": len(tweets),
                    "query": request.query
                },
                "message": f"成功抓取 {len(tweets)} 条推文"
            }
        else:
            return {
                "success": False,
                "data": None,
                "message": "未能抓取到推文，请检查X账号配置"
            }
        
    except Exception as e:
        logger.error(f"❌ 抓取推文失败: {e}")
        return {
            "success": False,
            "data": None,
            "message": str(e)
        }


@router.post("/scrape/user/{username}")
async def scrape_user_tweets(username: str, limit: int = 20):
    """
    仅抓取用户推文（不进行分析）
    
    - **username**: 用户名（不含@符号）
    - **limit**: 推文数量限制 (5-50)
    """
    try:
        if not username:
            return {
                "success": False,
                "data": None,
                "message": "用户名不能为空"
            }
        
        limit = max(5, min(50, limit))
        
        # 仅抓取用户推文
        tweets = scrape_x_user_tweets_sync(username, limit)
        
        if tweets:
            return {
                "success": True,
                "data": {
                    "tweets": tweets,
                    "tweet_count": len(tweets),
                    "target_user": username
                },
                "message": f"成功抓取用户 @{username} 的 {len(tweets)} 条推文"
            }
        else:
            return {
                "success": False,
                "data": None,
                "message": f"未能抓取到用户 @{username} 的推文，请检查用户名和X账号配置"
            }
        
    except Exception as e:
        logger.error(f"❌ 抓取用户推文失败: {e}")
        return {
            "success": False,
            "data": None,
            "message": str(e)
        }


# ==================== 账号配置 API ====================

@router.post("/account/config")
async def configure_x_account(request: XAccountConfigRequest):
    """
    配置 X 账号
    
    - **username**: X 用户名
    - **password**: X 密码
    """
    try:
        if not request.username or not request.password:
            return {
                "success": False,
                "data": None,
                "message": "用户名和密码不能为空"
            }
        
        # 保存配置
        save_x_account_config({
            "username": request.username,
            "password": request.password,
            "configured_at": datetime.now().isoformat()
        })
        
        return {
            "success": True,
            "data": {
                "username": request.username,
                "configured": True
            },
            "message": "X 账号配置已保存"
        }
        
    except Exception as e:
        logger.error(f"❌ 配置X账号失败: {e}")
        return {
            "success": False,
            "data": None,
            "message": str(e)
        }


@router.get("/account/status")
async def get_account_status():
    """
    获取 X 账号状态
    """
    try:
        status = get_x_account_status()
        
        return {
            "success": True,
            "data": status,
            "message": "获取账号状态成功"
        }
        
    except Exception as e:
        logger.error(f"❌ 获取账号状态失败: {e}")
        return {
            "success": False,
            "data": None,
            "message": str(e)
        }


# ==================== 历史和缓存 API ====================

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
                "model_used": cache_item.get('model', 'cached'),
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
        logger.error(f"❌ 获取历史记录失败: {e}")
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
        
        # 同时清除推文缓存
        clear_x_tweets_cache()
        
        return {
            "success": True,
            "data": None,
            "message": "缓存已清除"
        }
        
    except Exception as e:
        logger.error(f"❌ 清除缓存失败: {e}")
        return {
            "success": False,
            "data": None,
            "message": f"清除缓存失败: {str(e)}"
        }


# ==================== 健康检查 ====================

@router.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "ok", "service": "X/Twitter Analysis"}


# ==================== 示例数据 ====================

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
            "url": "https://x.com/user/status/1234567890",
            "user": {
                "screen_name": "username",
                "name": "User Name",
                "followers_count": 1000,
                "verified": False
            }
        }
    }
