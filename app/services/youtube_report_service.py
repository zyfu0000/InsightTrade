"""
YouTube 视频解读报告服务
负责生成财经博主视频分析报告的异步任务处理
"""

import asyncio
import uuid
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from enum import Enum

from app.core.database import get_mongo_db
from app.services.youtube_oauth_service import youtube_oauth_service
from app.tools.youtube_tool import analyze_youtube_video
from app.services.notifications_service import get_notifications_service
from app.models.notification import NotificationCreate
from app.utils.timezone import now_tz

logger = logging.getLogger(__name__)


class ReportTaskStatus(str, Enum):
    """报告任务状态"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


# 财经相关关键词（扩展更多）
FINANCE_KEYWORDS = [
    # 中文关键词
    '财经', '金融', '投资', '股票', '基金', '理财', '经济', '商业',
    '加密', '币', '美股', '港股', 'A股', '期货', '外汇', '债券',
    '资产', '财富', '交易', '分析', '行情', '牛市', '熊市', '大盘',
    '科技股', '成长股', '价值投资', '量化', '宏观', '研报', '券商',
    # 英文关键词
    'finance', 'investment', 'stock', 'market', 'trading', 'economy',
    'money', 'wealth', 'business', 'crypto', 'bitcoin', 'ethereum',
    'forex', 'options', 'futures', 'etf', 'portfolio', 'dividend',
    'nasdaq', 'nyse', 's&p', 'dow', 'fed', 'interest rate', 'inflation',
    'earnings', 'ipo', 'spac', 'hedge fund', 'venture', 'fintech',
    'wallstreet', 'investor', 'trader', 'analysis', 'financial'
]


def is_finance_channel(channel: Dict[str, Any]) -> bool:
    """判断是否为财经相关频道"""
    channel_text = (channel.get('title', '') + ' ' + channel.get('description', '')).lower()
    return any(keyword.lower() in channel_text for keyword in FINANCE_KEYWORDS)


def is_recent_video(video: Dict[str, Any], days_range: int) -> bool:
    """判断视频是否在最近N天内发布"""
    try:
        published_at = video.get('published_at', '')
        if not published_at:
            return False
        video_date = datetime.fromisoformat(published_at.replace('Z', '+00:00'))
        now = datetime.now(video_date.tzinfo) if video_date.tzinfo else datetime.now()
        # 🔥 修复：使用 total_seconds() 精确计算，而不是 .days
        diff_seconds = (now - video_date).total_seconds()
        diff_days = diff_seconds / (24 * 60 * 60)
        return diff_days <= days_range
    except Exception as e:
        logger.warning(f"解析视频日期失败: {e}")
        return False


class YouTubeReportService:
    """YouTube 报告生成服务"""
    
    COLLECTION = "youtube_report_tasks"
    
    def __init__(self):
        self.notifications_service = get_notifications_service()
    
    async def _ensure_indexes(self):
        """确保数据库索引"""
        try:
            db = get_mongo_db()
            await db[self.COLLECTION].create_index([("user_id", 1), ("created_at", -1)])
            await db[self.COLLECTION].create_index([("task_id", 1)], unique=True)
            await db[self.COLLECTION].create_index([("status", 1)])
        except Exception as e:
            logger.warning(f"创建索引失败(忽略): {e}")
    
    async def create_task(
        self,
        user_id: str,
        days_range: int = 1,
        channel_limit: int = 20
    ) -> Dict[str, Any]:
        """
        创建报告生成任务
        
        Args:
            user_id: 用户ID
            days_range: 分析天数范围 (1-3天)
            channel_limit: 频道数量限制
        
        Returns:
            任务信息
        """
        await self._ensure_indexes()
        
        task_id = f"yt_report_{uuid.uuid4().hex[:12]}"
        now = now_tz()
        
        task_doc = {
            "task_id": task_id,
            "user_id": user_id,
            "task_type": "youtube_report",
            "status": ReportTaskStatus.PENDING.value,
            "progress": 0,
            "days_range": days_range,
            "channel_limit": channel_limit,
            "created_at": now,
            "started_at": None,
            "completed_at": None,
            "result": None,
            "error_message": None,
            "stock_code": "YouTube",  # 用于任务中心显示
            "stock_name": f"财经视频报告({days_range}天)",  # 用于任务中心显示
        }
        
        db = get_mongo_db()
        await db[self.COLLECTION].insert_one(task_doc)
        
        logger.info(f"✅ 创建 YouTube 报告任务: {task_id}, 用户: {user_id}")
        
        # 异步启动任务执行
        asyncio.create_task(self._execute_task(task_id, user_id, days_range, channel_limit))
        
        return {
            "task_id": task_id,
            "status": ReportTaskStatus.PENDING.value,
            "message": "任务已创建，正在后台处理"
        }
    
    async def _execute_task(
        self,
        task_id: str,
        user_id: str,
        days_range: int,
        channel_limit: int
    ):
        """执行报告生成任务"""
        db = get_mongo_db()
        
        try:
            # 更新状态为处理中
            await db[self.COLLECTION].update_one(
                {"task_id": task_id},
                {"$set": {
                    "status": ReportTaskStatus.PROCESSING.value,
                    "started_at": now_tz()
                }}
            )
            
            logger.info(f"🚀 开始执行 YouTube 报告任务: {task_id}")
            
            # 1. 获取用户的 YouTube 令牌
            token_data = youtube_oauth_service.load_token(user_id)
            if not token_data or not token_data.get('access_token'):
                raise Exception("请先绑定 YouTube 账号")
            
            access_token = token_data['access_token']
            
            # 2. 获取订阅列表
            await self._update_progress(task_id, 10, "正在获取订阅列表...")
            subscriptions = youtube_oauth_service.get_subscriptions(access_token, max_results=50)
            
            # 3. 过滤财经频道
            finance_channels = [ch for ch in subscriptions if is_finance_channel(ch)][:channel_limit]
            
            if not finance_channels:
                raise Exception("未找到财经相关的订阅频道")
            
            logger.info(f"📺 找到 {len(finance_channels)} 个财经频道")
            await self._update_progress(task_id, 20, f"找到 {len(finance_channels)} 个财经频道")
            
            # 4. 遍历频道获取视频并分析
            all_analyses = []
            total_channels = len(finance_channels)
            
            for idx, channel in enumerate(finance_channels):
                try:
                    channel_progress = 20 + int((idx / total_channels) * 60)
                    await self._update_progress(
                        task_id, 
                        channel_progress, 
                        f"正在分析频道: {channel.get('title', '未知')} ({idx+1}/{total_channels})"
                    )
                    
                    # 获取频道视频
                    videos = youtube_oauth_service.get_channel_videos(
                        access_token, 
                        channel['id'], 
                        max_results=20
                    )
                    
                    # 过滤最近N天的视频
                    recent_videos = [v for v in videos if is_recent_video(v, days_range)]
                    
                    logger.info(f"📺 频道 {channel.get('title')}: 获取 {len(videos)} 个视频，最近{days_range}天有 {len(recent_videos)} 个")
                    
                    if not recent_videos:
                        continue
                    
                    # 分析每个视频（带重试机制）
                    for video in recent_videos:
                        try:
                            video_url = video.get('url', '')
                            if not video_url:
                                logger.warning(f"视频URL为空，跳过: {video.get('title', '')}")
                                continue
                            
                            # 🔥 添加重试机制
                            result = None
                            max_retries = 2
                            for retry in range(max_retries):
                                result = analyze_youtube_video(video_url=video_url)
                                if result.get('success'):
                                    break
                                elif retry < max_retries - 1:
                                    logger.warning(f"视频分析失败，重试 {retry + 1}/{max_retries}: {video.get('title', '')}")
                                    await asyncio.sleep(2)
                            
                            if result and result.get('success'):
                                all_analyses.append({
                                    'channel': channel,
                                    'video': video,
                                    'analysis': {
                                        'analysis': result.get('result', ''),
                                        'cached': result.get('from_cache', False)
                                    }
                                })
                                logger.info(f"✅ 分析成功: {video.get('title', '')[:30]}...")
                            else:
                                logger.warning(f"❌ 视频分析最终失败: {video.get('title', '')}, 错误: {result.get('error', '未知')}")
                            
                            # 添加延迟避免请求过快
                            await asyncio.sleep(1)
                            
                        except Exception as e:
                            logger.warning(f"分析视频异常: {video.get('title', '')}, 错误: {e}")
                            
                except Exception as e:
                    logger.warning(f"处理频道失败: {channel.get('title', '')}, 错误: {e}")
            
            # 5. 生成报告
            await self._update_progress(task_id, 85, "正在生成报告...")
            
            if not all_analyses:
                raise Exception("未找到可分析的视频")
            
            report_content = self._generate_report_content(
                all_analyses, 
                len(finance_channels), 
                days_range
            )
            
            # 6. 保存结果
            await db[self.COLLECTION].update_one(
                {"task_id": task_id},
                {"$set": {
                    "status": ReportTaskStatus.COMPLETED.value,
                    "progress": 100,
                    "completed_at": now_tz(),
                    "result": {
                        "report": report_content,
                        "total_channels": len(finance_channels),
                        "total_videos": len(all_analyses),
                        "days_range": days_range
                    }
                }}
            )
            
            logger.info(f"✅ YouTube 报告任务完成: {task_id}, 分析了 {len(all_analyses)} 个视频")
            
            # 7. 发送通知
            await self._send_completion_notification(user_id, task_id, len(all_analyses))
            
        except Exception as e:
            error_msg = str(e)
            logger.error(f"❌ YouTube 报告任务失败: {task_id}, 错误: {error_msg}")
            
            await db[self.COLLECTION].update_one(
                {"task_id": task_id},
                {"$set": {
                    "status": ReportTaskStatus.FAILED.value,
                    "completed_at": now_tz(),
                    "error_message": error_msg
                }}
            )
            
            # 发送失败通知
            await self._send_failure_notification(user_id, task_id, error_msg)
    
    async def _update_progress(self, task_id: str, progress: int, message: str):
        """更新任务进度"""
        db = get_mongo_db()
        await db[self.COLLECTION].update_one(
            {"task_id": task_id},
            {"$set": {
                "progress": progress,
                "progress_message": message
            }}
        )
        logger.debug(f"📊 任务 {task_id} 进度: {progress}% - {message}")
    
    def _generate_report_content(
        self, 
        analyses: List[Dict[str, Any]], 
        total_channels: int,
        days_range: int
    ) -> str:
        """生成报告内容"""
        now = datetime.now()
        report_date = now.strftime("%Y-%m-%d %H:%M")
        
        report = f"# 📊 财经博主视频分析报告\n\n"
        report += f"**生成时间**: {report_date}\n\n"
        report += f"**分析范围**: 最近 {days_range} 天视频\n\n"
        report += f"**财经频道数**: {total_channels} 个\n\n"
        report += f"**分析视频数**: {len(analyses)} 个\n\n"
        report += f"---\n\n"
        
        # 一、总体结论
        report += f"## 📈 一、总体结论\n\n"
        report += f"### 核心观点汇总\n\n"
        
        for idx, item in enumerate(analyses):
            video = item['video']
            channel = item['channel']
            analysis_text = item['analysis']['analysis']
            
            # 提取摘要
            first_paragraph = analysis_text.split('\n\n')[0] if analysis_text else ''
            summary = first_paragraph[:100] + ('...' if len(first_paragraph) > 100 else '')
            
            report += f"{idx + 1}. **{channel.get('title', '未知频道')}** - {video.get('title', '未知视频')}\n"
            report += f"   - {summary}\n\n"
        
        # 二、频道详细分析
        report += f"---\n\n## 📺 二、分频道详细分析\n\n"
        
        # 按频道分组
        channel_groups: Dict[str, List[Dict]] = {}
        for item in analyses:
            channel_id = item['channel'].get('id', 'unknown')
            if channel_id not in channel_groups:
                channel_groups[channel_id] = []
            channel_groups[channel_id].append(item)
        
        for channel_id, items in channel_groups.items():
            channel = items[0]['channel']
            report += f"### {channel.get('title', '未知频道')}\n\n"
            report += f"**频道简介**: {channel.get('description', '暂无简介')[:200]}\n\n"
            report += f"**本次分析视频数**: {len(items)} 个\n\n"
            
            for idx, item in enumerate(items):
                video = item['video']
                analysis = item['analysis']
                
                report += f"#### {idx + 1}. {video.get('title', '未知视频')}\n\n"
                report += f"- **发布时间**: {video.get('published_at', '未知')}\n"
                report += f"- **分析状态**: {'来自缓存' if analysis.get('cached') else '新分析'}\n\n"
                report += f"**详细解读**:\n\n{analysis.get('analysis', '无内容')}\n\n"
                report += f"---\n\n"
        
        # 三、报告说明
        report += f"## 📝 三、报告说明\n\n"
        report += f"- 本报告由 AI 自动生成，仅供参考\n"
        report += f"- 分析内容基于 YouTube 视频，使用 Gemini AI 模型进行解读\n"
        report += f"- 包含最近{days_range}天发布的所有财经视频\n"
        report += f"- 建议结合多方信息综合判断，谨慎决策\n"
        report += f"- 报告生成时间: {report_date}\n"
        
        return report
    
    async def _send_completion_notification(self, user_id: str, task_id: str, video_count: int):
        """发送任务完成通知"""
        try:
            notification = NotificationCreate(
                user_id=user_id,
                type="analysis",
                title="📊 YouTube 解读报告已完成",
                content=f"您的财经视频解读报告已生成完成，共分析 {video_count} 个视频。点击查看详情。",
                link=f"/tasks?tab=completed&task_id={task_id}",
                source="youtube_report",
                severity="success"
            )
            await self.notifications_service.create_and_publish(notification)
            logger.info(f"✅ 已发送完成通知给用户: {user_id}")
        except Exception as e:
            logger.error(f"发送通知失败: {e}")
    
    async def _send_failure_notification(self, user_id: str, task_id: str, error_msg: str):
        """发送任务失败通知"""
        try:
            notification = NotificationCreate(
                user_id=user_id,
                type="alert",
                title="❌ YouTube 解读报告生成失败",
                content=f"报告生成失败: {error_msg[:100]}",
                link=f"/tasks?tab=failed&task_id={task_id}",
                source="youtube_report",
                severity="error"
            )
            await self.notifications_service.create_and_publish(notification)
            logger.info(f"✅ 已发送失败通知给用户: {user_id}")
        except Exception as e:
            logger.error(f"发送通知失败: {e}")
    
    async def get_task(self, task_id: str, user_id: str) -> Optional[Dict[str, Any]]:
        """获取任务详情"""
        db = get_mongo_db()
        task = await db[self.COLLECTION].find_one({
            "task_id": task_id,
            "user_id": user_id
        })
        
        if task:
            task['_id'] = str(task['_id'])
            return task
        return None
    
    async def get_task_result(self, task_id: str, user_id: str) -> Optional[Dict[str, Any]]:
        """获取任务结果"""
        task = await self.get_task(task_id, user_id)
        if task and task.get('status') == ReportTaskStatus.COMPLETED.value:
            return task.get('result')
        return None
    
    async def list_tasks(
        self, 
        user_id: str, 
        status: Optional[str] = None,
        page: int = 1,
        page_size: int = 20
    ) -> Dict[str, Any]:
        """获取用户的报告任务列表"""
        db = get_mongo_db()
        
        query = {"user_id": user_id}
        if status:
            query["status"] = status
        
        total = await db[self.COLLECTION].count_documents(query)
        
        cursor = db[self.COLLECTION].find(query)\
            .sort("created_at", -1)\
            .skip((page - 1) * page_size)\
            .limit(page_size)
        
        tasks = []
        async for task in cursor:
            task['_id'] = str(task['_id'])
            tasks.append(task)
        
        return {
            "tasks": tasks,
            "total": total,
            "page": page,
            "page_size": page_size
        }
    
    async def delete_task(self, task_id: str, user_id: str) -> bool:
        """删除任务"""
        db = get_mongo_db()
        result = await db[self.COLLECTION].delete_one({
            "task_id": task_id,
            "user_id": user_id
        })
        return result.deleted_count > 0


# 单例
_youtube_report_service: Optional[YouTubeReportService] = None


def get_youtube_report_service() -> YouTubeReportService:
    """获取 YouTube 报告服务实例"""
    global _youtube_report_service
    if _youtube_report_service is None:
        _youtube_report_service = YouTubeReportService()
    return _youtube_report_service
