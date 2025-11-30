"""
测试新增功能：YouTube、X 推文分析、RAG 知识库
"""
import requests
import json


BASE_URL = "http://localhost:8000"


def test_youtube_health():
    """测试 YouTube 健康检查"""
    print("\n=== 测试 YouTube 健康检查 ===")
    response = requests.get(f"{BASE_URL}/api/youtube/health")
    print(f"状态码: {response.status_code}")
    print(f"响应: {response.json()}")
    assert response.status_code == 200


def test_youtube_analyze():
    """测试 YouTube 视频分析"""
    print("\n=== 测试 YouTube 视频分析 ===")
    
    data = {
        "video_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
        "analysis_prompt": "请简要总结这个视频的内容"
    }
    
    response = requests.post(
        f"{BASE_URL}/api/youtube/analyze",
        json=data,
        timeout=300
    )
    
    print(f"状态码: {response.status_code}")
    result = response.json()
    print(f"成功: {result.get('success')}")
    
    if result.get('success'):
        print(f"模型: {result.get('model')}")
        print(f"来自缓存: {result.get('from_cache')}")
        print(f"结果预览: {result.get('result')[:200]}...")
    else:
        print(f"错误: {result.get('error')}")


def test_x_tweets_health():
    """测试 X 推文健康检查"""
    print("\n=== 测试 X 推文健康检查 ===")
    response = requests.get(f"{BASE_URL}/api/x-tweets/health")
    print(f"状态码: {response.status_code}")
    print(f"响应: {response.json()}")
    assert response.status_code == 200


def test_x_tweets_analyze():
    """测试 X 推文分析"""
    print("\n=== 测试 X 推文分析 ===")
    
    tweets_data = [
        {
            "id": "123",
            "text": "AI技术正在改变世界，特别是在金融交易领域的应用越来越广泛。",
            "user": {
                "screen_name": "tech_enthusiast",
                "name": "Tech Enthusiast",
                "followers_count": 5000
            },
            "retweet_count": 50,
            "favorite_count": 100,
            "reply_count": 10,
            "created_at": "2024-01-01T12:00:00Z"
        },
        {
            "id": "124",
            "text": "机器学习算法在股票预测中的准确率越来越高，但风险管理依然是关键。",
            "user": {
                "screen_name": "finance_expert",
                "name": "Finance Expert",
                "followers_count": 10000
            },
            "retweet_count": 80,
            "favorite_count": 150,
            "reply_count": 20,
            "created_at": "2024-01-01T13:00:00Z"
        }
    ]
    
    data = {
        "tweets_data": tweets_data,
        "analysis_type": "summary"
    }
    
    response = requests.post(
        f"{BASE_URL}/api/x-tweets/analyze",
        json=data,
        timeout=120
    )
    
    print(f"状态码: {response.status_code}")
    result = response.json()
    print(f"成功: {result.get('success')}")
    
    if result.get('success'):
        print(f"来自缓存: {result.get('from_cache')}")
        print(f"结果预览: {result.get('result')[:200]}...")
    else:
        print(f"错误: {result.get('error')}")


def test_rag_health():
    """测试 RAG 健康检查"""
    print("\n=== 测试 RAG 健康检查 ===")
    response = requests.get(f"{BASE_URL}/api/rag/health")
    print(f"状态码: {response.status_code}")
    print(f"响应: {response.json()}")
    assert response.status_code == 200


def test_rag_workflow():
    """测试 RAG 完整工作流"""
    print("\n=== 测试 RAG 完整工作流 ===")
    
    kb_name = "test_kb"
    
    # 1. 创建知识库
    print("\n1. 创建知识库")
    response = requests.post(
        f"{BASE_URL}/api/rag/knowledge-bases",
        json={"kb_name": kb_name}
    )
    print(f"状态码: {response.status_code}")
    print(f"响应: {response.json()}")
    
    # 2. 添加文档
    print("\n2. 添加文档")
    documents = [
        {
            "content": "Python是一种高级编程语言，广泛用于数据科学、人工智能和Web开发。它以简洁易读的语法著称。",
            "metadata": {"source": "python_intro.md", "topic": "programming"}
        },
        {
            "content": "机器学习是人工智能的一个重要分支，它使计算机能够从数据中学习模式，而无需显式编程。",
            "metadata": {"source": "ml_intro.md", "topic": "ai"}
        },
        {
            "content": "深度学习是机器学习的子集，使用多层神经网络来处理复杂的模式识别任务。",
            "metadata": {"source": "dl_intro.md", "topic": "ai"}
        }
    ]
    
    response = requests.post(
        f"{BASE_URL}/api/rag/add-documents",
        json={"kb_name": kb_name, "documents": documents}
    )
    print(f"状态码: {response.status_code}")
    print(f"响应: {response.json()}")
    
    # 3. 检索知识库
    print("\n3. 检索知识库")
    response = requests.post(
        f"{BASE_URL}/api/rag/search",
        json={
            "kb_name": kb_name,
            "query": "什么是Python？",
            "k": 2,
            "score_threshold": 0.1
        }
    )
    print(f"状态码: {response.status_code}")
    result = response.json()
    print(f"成功: {result.get('success')}")
    print(f"结果数量: {result.get('count')}")
    
    if result.get('success') and result.get('results'):
        for item in result['results']:
            print(f"\n  结果 {item['index']}:")
            print(f"  内容: {item['content'][:100]}...")
            print(f"  来源: {item['source']}")
    
    # 4. 获取知识库信息
    print("\n4. 获取知识库信息")
    response = requests.get(f"{BASE_URL}/api/rag/knowledge-bases/{kb_name}")
    print(f"状态码: {response.status_code}")
    print(f"响应: {response.json()}")
    
    # 5. 清理：删除测试知识库
    print("\n5. 删除测试知识库")
    response = requests.delete(f"{BASE_URL}/api/rag/knowledge-bases/{kb_name}")
    print(f"状态码: {response.status_code}")
    print(f"响应: {response.json()}")


def test_all_health_checks():
    """测试所有健康检查"""
    print("\n" + "="*50)
    print("测试所有健康检查")
    print("="*50)
    
    try:
        test_youtube_health()
        test_x_tweets_health()
        test_rag_health()
        print("\n✅ 所有健康检查通过！")
    except Exception as e:
        print(f"\n❌ 健康检查失败: {e}")


def main():
    """主测试函数"""
    print("\n" + "="*50)
    print("开始测试新增功能")
    print("="*50)
    
    # 首先测试健康检查
    test_all_health_checks()
    
    # 测试 RAG 功能（不需要外部 API）
    try:
        test_rag_workflow()
    except Exception as e:
        print(f"\n⚠️ RAG 测试失败: {e}")
    
    # 测试 YouTube 和 X（需要 API 密钥）
    print("\n" + "="*50)
    print("以下测试需要 GEMINI_API_KEY 配置")
    print("="*50)
    
    try:
        test_x_tweets_analyze()
    except Exception as e:
        print(f"\n⚠️ X 推文分析测试失败: {e}")
    
    # YouTube 测试可能需要较长时间
    try:
        print("\n⚠️ YouTube 视频分析可能需要 1-2 分钟...")
        # test_youtube_analyze()  # 取消注释以测试
    except Exception as e:
        print(f"\n⚠️ YouTube 分析测试失败: {e}")
    
    print("\n" + "="*50)
    print("测试完成")
    print("="*50)


if __name__ == "__main__":
    main()
