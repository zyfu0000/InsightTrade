"""
YouTube OAuth2 认证服务
"""
import os
import json
import time
import requests
from pathlib import Path
from typing import Optional, Dict, List
from urllib.parse import urlencode


class YouTubeOAuthService:
    """YouTube OAuth2 认证管理服务"""
    
    def __init__(self):
        # 从环境变量获取配置
        self.client_id = os.getenv('YOUTUBE_CLIENT_ID')
        self.client_secret = os.getenv('YOUTUBE_CLIENT_SECRET')
        self.redirect_uri = os.getenv('YOUTUBE_REDIRECT_URI', 'http://localhost:5173/oauth/youtube/callback')
        
        self.scope = 'https://www.googleapis.com/auth/youtube.readonly'
        self.auth_url = 'https://accounts.google.com/o/oauth2/v2/auth'
        self.token_url = 'https://oauth2.googleapis.com/token'
        self.user_info_url = 'https://www.googleapis.com/youtube/v3/channels'
        self.subscriptions_url = 'https://www.googleapis.com/youtube/v3/subscriptions'
        self.search_url = 'https://www.googleapis.com/youtube/v3/search'
        self.videos_url = 'https://www.googleapis.com/youtube/v3/videos'
        
        # 本地令牌存储目录
        self.token_dir = Path(__file__).parent.parent.parent / "data" / "oauth_tokens"
        self.token_dir.mkdir(parents=True, exist_ok=True)
        
        print(f"🔍 YouTube OAuth 服务初始化:")
        print(f"   CLIENT_ID: {'已设置' if self.client_id else '未设置'}")
        print(f"   CLIENT_SECRET: {'已设置' if self.client_secret else '未设置'}")
        print(f"   REDIRECT_URI: {self.redirect_uri}")
    
    def get_auth_url(self, state: Optional[str] = None) -> str:
        """生成 YouTube OAuth2 授权 URL"""
        if not self.client_id:
            raise ValueError("需要设置 YOUTUBE_CLIENT_ID 环境变量")
        
        params = {
            'client_id': self.client_id,
            'redirect_uri': self.redirect_uri,
            'response_type': 'code',
            'scope': self.scope,
            'access_type': 'offline',
            'prompt': 'consent'
        }
        
        if state:
            params['state'] = state
        
        return f"{self.auth_url}?{urlencode(params)}"
    
    def exchange_code_for_token(self, code: str) -> Dict:
        """用授权码换取访问令牌"""
        if not self.client_id or not self.client_secret:
            raise ValueError("需要设置 YOUTUBE_CLIENT_ID 和 YOUTUBE_CLIENT_SECRET 环境变量")
        
        data = {
            'client_id': self.client_id,
            'client_secret': self.client_secret,
            'code': code,
            'grant_type': 'authorization_code',
            'redirect_uri': self.redirect_uri
        }
        
        response = requests.post(self.token_url, data=data)
        
        if response.status_code == 200:
            token_data = response.json()
            # 添加过期时间戳
            token_data['expires_at'] = time.time() + token_data.get('expires_in', 3600)
            return token_data
        else:
            raise Exception(f"获取访问令牌失败: {response.status_code} - {response.text}")
    
    def refresh_access_token(self, refresh_token: str) -> Dict:
        """刷新访问令牌"""
        if not self.client_id or not self.client_secret:
            raise ValueError("需要设置 YOUTUBE_CLIENT_ID 和 YOUTUBE_CLIENT_SECRET 环境变量")
        
        data = {
            'client_id': self.client_id,
            'client_secret': self.client_secret,
            'refresh_token': refresh_token,
            'grant_type': 'refresh_token'
        }
        
        response = requests.post(self.token_url, data=data)
        
        if response.status_code == 200:
            token_data = response.json()
            # 添加过期时间戳
            token_data['expires_at'] = time.time() + token_data.get('expires_in', 3600)
            # 保留原refresh_token（如果新响应中没有）
            if 'refresh_token' not in token_data:
                token_data['refresh_token'] = refresh_token
            return token_data
        else:
            raise Exception(f"刷新访问令牌失败: {response.status_code} - {response.text}")
    
    def get_user_info(self, access_token: str) -> Dict:
        """获取用户的 YouTube 频道信息"""
        headers = {
            'Authorization': f'Bearer {access_token}',
            'Accept': 'application/json'
        }
        
        params = {
            'part': 'snippet,statistics',
            'mine': 'true'
        }
        
        response = requests.get(self.user_info_url, headers=headers, params=params)
        
        if response.status_code == 200:
            data = response.json()
            if 'items' in data and len(data['items']) > 0:
                channel = data['items'][0]
                snippet = channel['snippet']
                statistics = channel.get('statistics', {})
                
                return {
                    'id': channel['id'],
                    'title': snippet['title'],
                    'thumbnail': snippet['thumbnails']['default']['url'],
                    'description': snippet.get('description', ''),
                    'subscriber_count': statistics.get('subscriberCount', 0),
                    'video_count': statistics.get('videoCount', 0)
                }
            else:
                raise Exception("未找到 YouTube 频道信息")
        else:
            raise Exception(f"获取用户信息失败: {response.status_code} - {response.text}")
    
    def get_subscriptions(self, access_token: str, max_results: int = 50) -> List[Dict]:
        """获取用户的 YouTube 订阅列表"""
        headers = {
            'Authorization': f'Bearer {access_token}',
            'Accept': 'application/json'
        }
        
        params = {
            'part': 'snippet,contentDetails',
            'mine': 'true',
            'maxResults': max_results,
            'order': 'relevance'
        }
        
        response = requests.get(self.subscriptions_url, headers=headers, params=params)
        
        if response.status_code == 200:
            data = response.json()
            subscriptions = []
            
            if 'items' in data:
                for item in data['items']:
                    snippet = item['snippet']
                    subscription = {
                        'id': snippet['resourceId']['channelId'],
                        'title': snippet['title'],
                        'description': snippet.get('description', ''),
                        'thumbnail': snippet['thumbnails']['default']['url'],
                        'published_at': snippet['publishedAt'],
                        'total_item_count': item.get('contentDetails', {}).get('totalItemCount', 0)
                    }
                    subscriptions.append(subscription)
            
            return subscriptions
        else:
            raise Exception(f"获取订阅列表失败: {response.status_code} - {response.text}")
    
    def get_channel_videos(self, access_token: str, channel_id: str, max_results: int = 20) -> List[Dict]:
        """获取指定频道的视频列表"""
        headers = {
            'Authorization': f'Bearer {access_token}',
            'Accept': 'application/json'
        }
        
        params = {
            'part': 'snippet',
            'channelId': channel_id,
            'type': 'video',
            'order': 'date',
            'maxResults': max_results
        }
        
        response = requests.get(self.search_url, headers=headers, params=params)
        
        if response.status_code == 200:
            data = response.json()
            videos = []
            
            if 'items' in data:
                video_ids = [item['id']['videoId'] for item in data['items']]
                
                # 获取视频详细信息（包含时长、观看次数等）
                video_details = self._get_video_details(access_token, video_ids)
                
                for item in data['items']:
                    video_id = item['id']['videoId']
                    snippet = item['snippet']
                    details = video_details.get(video_id, {})
                    
                    video = {
                        'video_id': video_id,
                        'title': snippet['title'],
                        'description': snippet.get('description', ''),
                        'thumbnail': snippet['thumbnails']['medium']['url'],
                        'published_at': snippet['publishedAt'],
                        'channel_title': snippet['channelTitle'],
                        'url': f"https://www.youtube.com/watch?v={video_id}",
                        'duration': details.get('duration', ''),
                        'view_count': details.get('view_count', 0)
                    }
                    videos.append(video)
            
            return videos
        else:
            raise Exception(f"获取频道视频失败: {response.status_code} - {response.text}")
    
    def _get_video_details(self, access_token: str, video_ids: List[str]) -> Dict[str, Dict]:
        """获取视频详细信息"""
        if not video_ids:
            return {}
        
        headers = {
            'Authorization': f'Bearer {access_token}',
            'Accept': 'application/json'
        }
        
        params = {
            'part': 'contentDetails,statistics',
            'id': ','.join(video_ids)
        }
        
        response = requests.get(self.videos_url, headers=headers, params=params)
        
        if response.status_code == 200:
            data = response.json()
            details = {}
            
            if 'items' in data:
                for item in data['items']:
                    video_id = item['id']
                    content_details = item.get('contentDetails', {})
                    statistics = item.get('statistics', {})
                    
                    details[video_id] = {
                        'duration': content_details.get('duration', ''),
                        'view_count': int(statistics.get('viewCount', 0))
                    }
            
            return details
        else:
            return {}
    
    def save_token(self, user_id: str, token_data: Dict):
        """保存用户令牌到本地文件"""
        token_file = self.token_dir / f"youtube_{user_id}.json"
        
        try:
            with open(token_file, 'w', encoding='utf-8') as f:
                json.dump(token_data, f, indent=2)
            print(f"✅ YouTube 令牌已保存: {token_file}")
        except Exception as e:
            print(f"❌ 保存 YouTube 令牌失败: {e}")
            raise
    
    def load_token(self, user_id: str) -> Optional[Dict]:
        """从本地文件加载用户令牌"""
        token_file = self.token_dir / f"youtube_{user_id}.json"
        
        try:
            if token_file.exists():
                with open(token_file, 'r', encoding='utf-8') as f:
                    token_data = json.load(f)
                
                # 检查令牌是否过期
                if self._is_token_expired(token_data):
                    # 尝试刷新令牌
                    if token_data.get('refresh_token'):
                        try:
                            new_token = self.refresh_access_token(token_data['refresh_token'])
                            self.save_token(user_id, new_token)
                            return new_token
                        except Exception as e:
                            print(f"❌ 刷新令牌失败: {e}")
                            return None
                    else:
                        return None
                
                return token_data
            else:
                return None
        except Exception as e:
            print(f"❌ 加载 YouTube 令牌失败: {e}")
            return None
    
    def _is_token_expired(self, token_data: Dict) -> bool:
        """检查令牌是否过期"""
        if 'expires_at' in token_data:
            # 提前5分钟刷新
            return time.time() > (token_data['expires_at'] - 300)
        return True
    
    def delete_token(self, user_id: str):
        """删除用户令牌"""
        token_file = self.token_dir / f"youtube_{user_id}.json"
        
        try:
            if token_file.exists():
                token_file.unlink()
                print(f"🗑️ YouTube 令牌已删除: {token_file}")
        except Exception as e:
            print(f"❌ 删除 YouTube 令牌失败: {e}")


# 全局实例
youtube_oauth_service = YouTubeOAuthService()
