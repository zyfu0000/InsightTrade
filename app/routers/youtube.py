"""
YouTube 视频分析 API 路由
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from app.tools.youtube_tool import (
    analyze_youtube_video,
    load_cache,
    save_cache,
    get_cache_file_path
)

router = APIRouter(prefix="/api/youtube", tags=["YouTube"])


class VideoAnalysisRequest(BaseModel):
    """视频分析请求模型"""
    video_url: str
    analysis_prompt: Optional[str] = "请总结这个视频的主要内容"
    api_key: Optional[str] = None


class VideoAnalysisResponse(BaseModel):
    """视频分析响应模型"""
    success: bool
    result: Optional[str] = None
    error: Optional[str] = None
    model: Optional[str] = None
    from_cache: bool = False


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
