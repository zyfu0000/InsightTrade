"""
X/Twitter 推文爬取工具
使用 Twikit 库抓取 X 平台推文数据
"""
import asyncio
import json
import hashlib
import time
import logging
from pathlib import Path
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)


def get_x_cache_file_path() -> Path:
    """获取X推文缓存文件路径"""
    cache_dir = Path(__file__).parent.parent.parent / "data" / "cache"
    cache_dir.mkdir(parents=True, exist_ok=True)
    return cache_dir / "x_tweets_cache.json"


def get_x_cookies_file_path() -> Path:
    """获取X账号Cookies文件路径"""
    cache_dir = Path(__file__).parent.parent.parent / "data" / "cache"
    cache_dir.mkdir(parents=True, exist_ok=True)
    return cache_dir / "x_cookies.json"


def get_x_account_config_path() -> Path:
    """获取X账号配置文件路径"""
    cache_dir = Path(__file__).parent.parent.parent / "data" / "cache"
    cache_dir.mkdir(parents=True, exist_ok=True)
    return cache_dir / "x_account_config.json"


def generate_x_cache_key(query: str, limit: int = 20) -> str:
    """生成X推文缓存键值"""
    content = f"{query}|{limit}"
    return hashlib.md5(content.encode('utf-8')).hexdigest()


def load_x_cache() -> dict:
    """从JSON文件加载X推文缓存"""
    cache_file = get_x_cache_file_path()
    try:
        if cache_file.exists():
            with open(cache_file, 'r', encoding='utf-8') as f:
                cache_data = json.load(f)
                logger.info(f"✅ 已加载X推文缓存文件，包含 {len(cache_data)} 条记录")
                return cache_data
        else:
            logger.info("ℹ️ X推文缓存文件不存在，将创建新缓存")
            return {}
    except Exception as e:
        logger.warning(f"⚠️ 加载X推文缓存文件失败: {e}")
        return {}


def save_x_cache(cache_data: dict):
    """保存X推文缓存到JSON文件"""
    cache_file = get_x_cache_file_path()
    try:
        with open(cache_file, 'w', encoding='utf-8') as f:
            json.dump(cache_data, f, indent=2, ensure_ascii=False)
        logger.info(f"✅ X推文缓存已保存到 {cache_file}，包含 {len(cache_data)} 条记录")
    except Exception as e:
        logger.error(f"❌ 保存X推文缓存文件失败: {e}")


def get_cached_x_tweets(query: str, limit: int = 20) -> List[Dict]:
    """从缓存中获取X推文"""
    cache_key = generate_x_cache_key(query, limit)
    cache_data = load_x_cache()
    
    if cache_key in cache_data:
        cached_result = cache_data[cache_key]
        # 检查缓存是否过期（1小时）
        if time.time() - cached_result.get('timestamp', 0) < 3600:
            logger.info(f"🎯 找到缓存结果，查询: {query[:50]}...")
            return cached_result.get('tweets', [])
    
    return []


def save_x_tweets_to_cache(query: str, limit: int, tweets: List[Dict]):
    """保存X推文到缓存"""
    cache_key = generate_x_cache_key(query, limit)
    cache_data = load_x_cache()
    
    cache_data[cache_key] = {
        'query': query,
        'limit': limit,
        'tweets': tweets,
        'timestamp': time.time()
    }
    
    save_x_cache(cache_data)
    logger.info(f"💾 X推文结果已缓存，查询: {query[:50]}...")


def load_x_account_config() -> Dict:
    """加载X账号配置"""
    config_file = get_x_account_config_path()
    try:
        if config_file.exists():
            with open(config_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}
    except Exception as e:
        logger.warning(f"⚠️ 加载X账号配置失败: {e}")
        return {}


def save_x_account_config(config: Dict):
    """保存X账号配置"""
    config_file = get_x_account_config_path()
    try:
        with open(config_file, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
        logger.info("✅ X账号配置已保存")
    except Exception as e:
        logger.error(f"❌ 保存X账号配置失败: {e}")


def get_x_account_status() -> Dict:
    """获取X账号状态"""
    cookies_file = get_x_cookies_file_path()
    config = load_x_account_config()
    
    status = {
        "configured": bool(config.get("username")),
        "username": config.get("username", ""),
        "cookies_valid": cookies_file.exists(),
        "last_login": config.get("last_login", None)
    }
    
    return status


async def scrape_x_tweets_with_twikit(
    query: str, 
    limit: int = 20, 
    username: str = None, 
    password: str = None
) -> List[Dict]:
    """
    使用Twikit抓取X推文
    
    Args:
        query: 搜索查询
        limit: 推文数量限制
        username: X用户名（可选）
        password: X密码（可选）
    
    Returns:
        推文列表
    """
    try:
        # 首先检查缓存
        cached_tweets = get_cached_x_tweets(query, limit)
        if cached_tweets:
            logger.info("🎯 使用缓存结果，跳过API调用")
            return cached_tweets
            
        from twikit import Client
        
        logger.info(f"🐦 正在使用Twikit抓取X推文: {query}")
        
        # 初始化客户端
        client = Client('zh-CN')
        
        # 检查是否有保存的cookies
        cookies_file = get_x_cookies_file_path()
        
        # 如果没有提供用户名密码，尝试从配置中获取
        if not username or not password:
            config = load_x_account_config()
            username = username or config.get("username")
            password = password or config.get("password")
        
        if username and password:
            # 如果提供了用户名密码，尝试登录
            try:
                login_result = await client.login(
                    auth_info_1=username,
                    password=password,
                    cookies_file=str(cookies_file)
                )
                if login_result is not None:
                    logger.info("✅ X账号登录成功")
                    # 保存配置
                    save_x_account_config({
                        "username": username,
                        "password": password,
                        "last_login": time.strftime("%Y-%m-%d %H:%M:%S")
                    })
                else:
                    logger.warning("⚠️ X账号登录返回空结果，但可能仍然成功")
                    
            except Exception as e:
                logger.error(f"❌ X账号登录失败: {e}")
                # 尝试使用已保存的cookies
                if cookies_file.exists():
                    try:
                        client.load_cookies(str(cookies_file))
                        logger.info("✅ 使用已保存的cookies")
                    except Exception as cookie_error:
                        logger.error(f"❌ 加载cookies失败: {cookie_error}")
                        return []
                else:
                    logger.warning("💡 无可用的认证方式，请检查账号信息")
                    return []
        else:
            # 尝试使用已保存的cookies
            if cookies_file.exists():
                try:
                    client.load_cookies(str(cookies_file))
                    logger.info("✅ 使用已保存的cookies")
                except Exception as cookie_error:
                    logger.error(f"❌ 加载cookies失败: {cookie_error}")
                    logger.warning("💡 请提供X账号用户名和密码进行登录")
                    return []
            else:
                logger.warning("💡 请提供X账号用户名和密码进行登录")
                return []
        
        # 搜索推文
        logger.info(f"🔍 正在搜索推文: {query}")
        tweets = await client.search_tweet(query, product='Latest', count=limit)
        
        # 处理推文数据
        tweet_list = []
        for tweet in tweets:
            try:
                tweet_data = {
                    'id': tweet.id,
                    'text': tweet.text,
                    'user': {
                        'name': tweet.user.name,
                        'screen_name': tweet.user.screen_name,
                        'followers_count': getattr(tweet.user, 'followers_count', 0),
                        'verified': getattr(tweet.user, 'verified', False)
                    },
                    'created_at': str(tweet.created_at) if hasattr(tweet, 'created_at') else '',
                    'retweet_count': getattr(tweet, 'retweet_count', 0),
                    'favorite_count': getattr(tweet, 'favorite_count', 0),
                    'reply_count': getattr(tweet, 'reply_count', 0),
                    'url': f"https://x.com/{tweet.user.screen_name}/status/{tweet.id}"
                }
                tweet_list.append(tweet_data)
            except Exception as e:
                logger.warning(f"⚠️ 处理推文数据时出错: {e}")
                continue
        
        logger.info(f"✅ 成功获取 {len(tweet_list)} 条推文")
        
        # 保存到缓存
        save_x_tweets_to_cache(query, limit, tweet_list)
        
        return tweet_list
        
    except ImportError:
        logger.error("❌ 未安装 twikit 库，请运行: pip install twikit")
        return []
    except Exception as e:
        logger.error(f"❌ Twikit抓取推文失败: {e}")
        return []


async def scrape_x_user_tweets(
    username: str, 
    limit: int = 20, 
    x_username: str = None, 
    x_password: str = None
) -> List[Dict]:
    """
    抓取指定用户的推文
    
    Args:
        username: 目标用户的用户名
        limit: 推文数量限制
        x_username: X登录用户名
        x_password: X登录密码
    
    Returns:
        推文列表
    """
    try:
        # 检查缓存
        cache_key = f"user:{username}"
        cached_tweets = get_cached_x_tweets(cache_key, limit)
        if cached_tweets:
            logger.info(f"🎯 使用缓存结果，用户: {username}")
            return cached_tweets
            
        from twikit import Client
        
        logger.info(f"🐦 正在抓取用户 @{username} 的推文")
        
        # 初始化客户端
        client = Client('zh-CN')
        
        # 登录处理
        cookies_file = get_x_cookies_file_path()
        
        # 如果没有提供用户名密码，尝试从配置中获取
        if not x_username or not x_password:
            config = load_x_account_config()
            x_username = x_username or config.get("username")
            x_password = x_password or config.get("password")
        
        if x_username and x_password:
            try:
                login_result = await client.login(
                    auth_info_1=x_username,
                    password=x_password,
                    cookies_file=str(cookies_file)
                )
                if login_result is not None:
                    logger.info("✅ X账号登录成功")
                else:
                    logger.warning("⚠️ X账号登录返回空结果，但可能仍然成功")
            except Exception as e:
                logger.error(f"❌ X账号登录失败: {e}")
                if cookies_file.exists():
                    try:
                        client.load_cookies(str(cookies_file))
                        logger.info("✅ 使用已保存的cookies")
                    except Exception as cookie_error:
                        logger.error(f"❌ 加载cookies失败: {cookie_error}")
                        return []
                else:
                    return []
        else:
            if cookies_file.exists():
                try:
                    client.load_cookies(str(cookies_file))
                    logger.info("✅ 使用已保存的cookies")
                except Exception as cookie_error:
                    logger.error(f"❌ 加载cookies失败: {cookie_error}")
                    return []
            else:
                logger.warning("💡 请提供X账号用户名和密码进行登录")
                return []
        
        # 获取用户信息
        user = await client.get_user_by_screen_name(username)
        
        # 获取用户推文
        tweets = await user.get_tweets('Tweets', count=limit)
        
        # 处理推文数据
        tweet_list = []
        for tweet in tweets:
            try:
                tweet_data = {
                    'id': tweet.id,
                    'text': tweet.text,
                    'user': {
                        'name': user.name,
                        'screen_name': user.screen_name,
                        'followers_count': getattr(user, 'followers_count', 0),
                        'verified': getattr(user, 'verified', False)
                    },
                    'created_at': str(tweet.created_at) if hasattr(tweet, 'created_at') else '',
                    'retweet_count': getattr(tweet, 'retweet_count', 0),
                    'favorite_count': getattr(tweet, 'favorite_count', 0),
                    'reply_count': getattr(tweet, 'reply_count', 0),
                    'url': f"https://x.com/{user.screen_name}/status/{tweet.id}"
                }
                tweet_list.append(tweet_data)
            except Exception as e:
                logger.warning(f"⚠️ 处理推文数据时出错: {e}")
                continue
        
        logger.info(f"✅ 成功获取用户 @{username} 的 {len(tweet_list)} 条推文")
        
        # 保存到缓存
        save_x_tweets_to_cache(cache_key, limit, tweet_list)
        
        return tweet_list
        
    except ImportError:
        logger.error("❌ 未安装 twikit 库，请运行: pip install twikit")
        return []
    except Exception as e:
        logger.error(f"❌ 抓取用户推文失败: {e}")
        return []


def scrape_x_tweets_sync(
    query: str, 
    limit: int = 20, 
    username: str = None, 
    password: str = None
) -> List[Dict]:
    """
    同步版本的X推文抓取
    
    Args:
        query: 搜索查询
        limit: 推文数量限制
        username: X用户名（可选）
        password: X密码（可选）
    
    Returns:
        推文列表
    """
    try:
        # 检查是否在事件循环中运行
        try:
            loop = asyncio.get_running_loop()
            # 如果已经在事件循环中，创建新的任务
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor() as executor:
                future = executor.submit(
                    asyncio.run, 
                    scrape_x_tweets_with_twikit(query, limit, username, password)
                )
                return future.result()
        except RuntimeError:
            # 没有运行的事件循环，直接使用asyncio.run
            return asyncio.run(scrape_x_tweets_with_twikit(query, limit, username, password))
    except Exception as e:
        logger.error(f"❌ 同步抓取推文失败: {e}")
        return []


def scrape_x_user_tweets_sync(
    username: str, 
    limit: int = 20, 
    x_username: str = None, 
    x_password: str = None
) -> List[Dict]:
    """
    同步版本的用户推文抓取
    
    Args:
        username: 目标用户的用户名
        limit: 推文数量限制
        x_username: X登录用户名
        x_password: X登录密码
    
    Returns:
        推文列表
    """
    try:
        try:
            loop = asyncio.get_running_loop()
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor() as executor:
                future = executor.submit(
                    asyncio.run, 
                    scrape_x_user_tweets(username, limit, x_username, x_password)
                )
                return future.result()
        except RuntimeError:
            return asyncio.run(scrape_x_user_tweets(username, limit, x_username, x_password))
    except Exception as e:
        logger.error(f"❌ 同步抓取用户推文失败: {e}")
        return []


def clear_x_tweets_cache():
    """清除X推文缓存"""
    cache_file = get_x_cache_file_path()
    try:
        if cache_file.exists():
            cache_file.unlink()
            logger.info("✅ X推文缓存已清除")
        return True
    except Exception as e:
        logger.error(f"❌ 清除X推文缓存失败: {e}")
        return False
