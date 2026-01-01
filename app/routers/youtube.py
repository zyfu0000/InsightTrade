"""
YouTube 视频分析 API 路由
"""
from fastapi import APIRouter, HTTPException, Depends, Query
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from app.tools.youtube_tool import (
    analyze_youtube_video,
    load_cache,
    save_cache,
    get_cache_file_path
)
from app.services.youtube_oauth_service import youtube_oauth_service
from app.services.youtube_report_service import get_youtube_report_service
from app.routers.auth_db import get_current_user

router = APIRouter(prefix="/api/youtube", tags=["YouTube"])


class VideoAnalysisRequest(BaseModel):
    """视频分析请求模型"""
    video_url: str
    analysis_prompt: Optional[str] = "请总结这个视频的主要内容"
    api_key: Optional[str] = None


class OAuthCallbackRequest(BaseModel):
    """OAuth 回调请求模型"""
    code: str
    state: Optional[str] = None


class CreateReportTaskRequest(BaseModel):
    """创建报告任务请求"""
    days_range: int = Field(default=1, ge=1, le=3, description="分析天数范围 (1-3天)")
    channel_limit: int = Field(default=20, ge=1, le=50, description="频道数量限制")


@router.post("/analyze")
async def analyze_video(request: VideoAnalysisRequest):
    """
    分析 YouTube 视频
    
    - **video_url**: YouTube 视频 URL
    - **analysis_prompt**: 分析提示词（可选）
    - **api_key**: Gemini API 密钥（可选，不提供则从环境变量读取）
    """
    try:
        result = analyze_youtube_video(
            video_url=request.video_url,
            analysis_prompt=request.analysis_prompt,
            api_key=request.api_key
        )
        
        # 返回统一格式
        if result.get("success"):
            return {
                "success": True,
                "data": {
                    "video_url": request.video_url,
                    "video_id": result.get("video_id", ""),
                    "analysis": result.get("result", ""),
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
    获取视频分析历史记录
    """
    try:
        cache_data = load_cache()
        
        # 将缓存数据转换为历史记录列表
        history_list = []
        for cache_key, cache_item in cache_data.items():
            # 从缓存中提取视频ID
            from app.tools.youtube_tool import extract_video_id
            video_id = extract_video_id(cache_item.get('video_url', ''))
            
            history_list.append({
                "video_url": cache_item.get('video_url', ''),
                "video_id": video_id,
                "analysis": cache_item.get('result', ''),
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
    清除所有 YouTube 分析缓存
    """
    try:
        cache_file = get_cache_file_path()
        
        if cache_file.exists():
            # 清空缓存文件
            save_cache({})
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
    return {"status": "ok", "service": "YouTube Analysis"}


# ==================== OAuth 认证端点 ====================

@router.get("/oauth/auth-url")
async def get_oauth_auth_url(current_user = Depends(get_current_user)):
    """
    获取 YouTube OAuth 授权 URL
    """
    try:
        # 使用用户ID作为state参数
        state = str(current_user['id'])
        auth_url = youtube_oauth_service.get_auth_url(state=state)
        
        return {
            "success": True,
            "data": {
                "auth_url": auth_url
            },
            "message": "获取授权URL成功"
        }
    except Exception as e:
        return {
            "success": False,
            "data": None,
            "message": f"获取授权URL失败: {str(e)}"
        }


@router.post("/oauth/callback")
async def oauth_callback(
    code: str = Query(..., description="授权码"),
    state: Optional[str] = Query(None, description="状态参数"),
    current_user = Depends(get_current_user)
):
    """
    处理 YouTube OAuth 回调
    """
    try:
        # 验证state参数（可选）
        if state and state != str(current_user['id']):
            return {
                "success": False,
                "data": None,
                "message": "状态参数验证失败"
            }
        
        # 交换授权码获取令牌
        token_data = youtube_oauth_service.exchange_code_for_token(code)
        
        # 保存令牌
        youtube_oauth_service.save_token(str(current_user['id']), token_data)
        
        # 获取用户信息
        user_info = youtube_oauth_service.get_user_info(token_data['access_token'])
        
        return {
            "success": True,
            "data": {
                "user_info": user_info,
                "token_expires_in": token_data.get('expires_in', 3600)
            },
            "message": "YouTube 账号绑定成功"
        }
    except Exception as e:
        return {
            "success": False,
            "data": None,
            "message": f"OAuth 回调处理失败: {str(e)}"
        }


@router.get("/oauth/status")
async def get_oauth_status(current_user = Depends(get_current_user)):
    """
    检查 YouTube OAuth 认证状态
    """
    try:
        token_data = youtube_oauth_service.load_token(str(current_user['id']))
        
        if token_data and token_data.get('access_token'):
            # 获取用户信息
            try:
                user_info = youtube_oauth_service.get_user_info(token_data['access_token'])
                return {
                    "success": True,
                    "data": {
                        "authenticated": True,
                        "user_info": user_info
                    },
                    "message": "已认证"
                }
            except Exception:
                # 令牌可能已失效
                return {
                    "success": True,
                    "data": {
                        "authenticated": False
                    },
                    "message": "令牌已失效，请重新授权"
                }
        else:
            return {
                "success": True,
                "data": {
                    "authenticated": False
                },
                "message": "未认证"
            }
    except Exception as e:
        return {
            "success": False,
            "data": None,
            "message": f"检查认证状态失败: {str(e)}"
        }


@router.delete("/oauth/revoke")
async def revoke_oauth(current_user = Depends(get_current_user)):
    """
    撤销 YouTube OAuth 授权
    """
    try:
        youtube_oauth_service.delete_token(str(current_user['id']))
        
        return {
            "success": True,
            "data": None,
            "message": "YouTube 授权已撤销"
        }
    except Exception as e:
        return {
            "success": False,
            "data": None,
            "message": f"撤销授权失败: {str(e)}"
        }


# ==================== 订阅和视频端点 ====================

@router.get("/subscriptions")
async def get_subscriptions(
    max_results: int = Query(50, ge=1, le=50),
    current_user = Depends(get_current_user)
):
    """
    获取用户的 YouTube 订阅列表
    """
    try:
        token_data = youtube_oauth_service.load_token(str(current_user['id']))
        
        if not token_data or not token_data.get('access_token'):
            return {
                "success": False,
                "data": None,
                "message": "请先绑定 YouTube 账号"
            }
        
        subscriptions = youtube_oauth_service.get_subscriptions(
            token_data['access_token'],
            max_results=max_results
        )
        
        return {
            "success": True,
            "data": subscriptions,
            "message": f"获取到 {len(subscriptions)} 个订阅频道"
        }
    except Exception as e:
        return {
            "success": False,
            "data": [],
            "message": f"获取订阅列表失败: {str(e)}"
        }


@router.get("/channels/{channel_id}/videos")
async def get_channel_videos(
    channel_id: str,
    max_results: int = Query(20, ge=1, le=50),
    current_user = Depends(get_current_user)
):
    """
    获取指定频道的视频列表
    """
    try:
        token_data = youtube_oauth_service.load_token(str(current_user['id']))
        
        if not token_data or not token_data.get('access_token'):
            return {
                "success": False,
                "data": None,
                "message": "请先绑定 YouTube 账号"
            }
        
        videos = youtube_oauth_service.get_channel_videos(
            token_data['access_token'],
            channel_id,
            max_results=max_results
        )
        
        return {
            "success": True,
            "data": videos,
            "message": f"获取到 {len(videos)} 个视频"
        }
    except Exception as e:
        return {
            "success": False,
            "data": [],
            "message": f"获取频道视频失败: {str(e)}"
        }


# ==================== 报告生成端点 ====================

@router.post("/report/create")
async def create_report_task(
    request: CreateReportTaskRequest,
    current_user = Depends(get_current_user)
):
    """
    创建 YouTube 财经视频解读报告任务
    
    - **days_range**: 分析天数范围 (1-3天)
    - **channel_limit**: 频道数量限制
    """
    try:
        service = get_youtube_report_service()
        result = await service.create_task(
            user_id=str(current_user['id']),
            days_range=request.days_range,
            channel_limit=request.channel_limit
        )
        
        return {
            "success": True,
            "data": result,
            "message": "报告任务已创建"
        }
    except Exception as e:
        return {
            "success": False,
            "data": None,
            "message": f"创建报告任务失败: {str(e)}"
        }


@router.get("/report/tasks")
async def list_report_tasks(
    status: Optional[str] = Query(None, description="任务状态: pending|processing|completed|failed"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user = Depends(get_current_user)
):
    """
    获取用户的报告任务列表
    """
    try:
        service = get_youtube_report_service()
        result = await service.list_tasks(
            user_id=str(current_user['id']),
            status=status,
            page=page,
            page_size=page_size
        )
        
        return {
            "success": True,
            "data": result,
            "message": f"获取到 {len(result['tasks'])} 个任务"
        }
    except Exception as e:
        return {
            "success": False,
            "data": None,
            "message": f"获取任务列表失败: {str(e)}"
        }


@router.get("/report/tasks/{task_id}")
async def get_report_task(
    task_id: str,
    current_user = Depends(get_current_user)
):
    """
    获取报告任务详情
    """
    try:
        service = get_youtube_report_service()
        task = await service.get_task(task_id, str(current_user['id']))
        
        if not task:
            return {
                "success": False,
                "data": None,
                "message": "任务不存在"
            }
        
        return {
            "success": True,
            "data": task,
            "message": "获取任务成功"
        }
    except Exception as e:
        return {
            "success": False,
            "data": None,
            "message": f"获取任务失败: {str(e)}"
        }


@router.get("/report/tasks/{task_id}/result")
async def get_report_task_result(
    task_id: str,
    current_user = Depends(get_current_user)
):
    """
    获取报告任务结果
    """
    try:
        service = get_youtube_report_service()
        result = await service.get_task_result(task_id, str(current_user['id']))
        
        if not result:
            return {
                "success": False,
                "data": None,
                "message": "任务结果不存在或任务未完成"
            }
        
        return {
            "success": True,
            "data": result,
            "message": "获取结果成功"
        }
    except Exception as e:
        return {
            "success": False,
            "data": None,
            "message": f"获取结果失败: {str(e)}"
        }


@router.delete("/report/tasks/{task_id}")
async def delete_report_task(
    task_id: str,
    current_user = Depends(get_current_user)
):
    """
    删除报告任务
    """
    try:
        service = get_youtube_report_service()
        success = await service.delete_task(task_id, str(current_user['id']))
        
        if not success:
            return {
                "success": False,
                "data": None,
                "message": "任务不存在或删除失败"
            }
        
        return {
            "success": True,
            "data": None,
            "message": "任务已删除"
        }
    except Exception as e:
        return {
            "success": False,
            "data": None,
            "message": f"删除任务失败: {str(e)}"
        }
