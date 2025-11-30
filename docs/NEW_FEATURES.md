# 新增功能说明文档

本文档说明从 trading.ai 项目迁移过来的三大功能模块。

## 📺 YouTube 视频解读功能

### 功能描述
使用 Gemini API 直接分析 YouTube 视频内容，无需字幕即可获取视频摘要、关键信息等。

### API 端点

#### 1. 分析 YouTube 视频
```http
POST /api/youtube/analyze
Content-Type: application/json

{
  "video_url": "https://www.youtube.com/watch?v=VIDEO_ID",
  "analysis_prompt": "请总结这个视频的主要内容",
  "api_key": "可选，不提供则从环境变量读取"
}
```

**响应示例：**
```json
{
  "success": true,
  "result": "✅ Gemini gemini-2.5-pro 视频分析结果：\n\n这个视频主要讲解了...",
  "model": "gemini-2.5-pro",
  "from_cache": false
}
```

#### 2. 健康检查
```http
GET /api/youtube/health
```

### 配置要求
在 `.env` 文件中配置：
```bash
# Gemini API 密钥（必需）
GEMINI_API_KEY=your_gemini_api_key_here
# 或使用 GOOGLE_API_KEY
GOOGLE_API_KEY=your_google_api_key_here
```

### 使用示例

**Python 客户端：**
```python
import requests

url = "http://localhost:8000/api/youtube/analyze"
data = {
    "video_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
    "analysis_prompt": "请详细分析这个视频的内容，包括主要观点和关键信息"
}

response = requests.post(url, json=data)
result = response.json()

if result["success"]:
    print(result["result"])
else:
    print(f"错误: {result['error']}")
```

**cURL 示例：**
```bash
curl -X POST http://localhost:8000/api/youtube/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "video_url": "https://www.youtube.com/watch?v=VIDEO_ID",
    "analysis_prompt": "请总结这个视频的主要内容"
  }'
```

### 功能特点
- ✅ 自动缓存分析结果，避免重复调用
- ✅ 支持多种 YouTube URL 格式
- ✅ 多模型自动轮换（gemini-2.5-pro → gemini-2.5-flash → gemini-2.0-flash）
- ✅ 详细的错误处理和日志记录

---

## 🐦 X/Twitter 推文分析功能

### 功能描述
使用 Gemini API 分析 X/Twitter 推文内容，支持情感分析、趋势分析和内容摘要。

### API 端点

#### 1. 分析推文
```http
POST /api/x-tweets/analyze
Content-Type: application/json

{
  "tweets_data": [
    {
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
  ],
  "analysis_type": "summary",
  "custom_prompt": "可选，当 analysis_type 为 custom 时使用",
  "api_key": "可选"
}
```

**分析类型（analysis_type）：**
- `summary` - 内容摘要
- `sentiment` - 情感分析
- `trends` - 趋势分析
- `custom` - 自定义分析（需提供 custom_prompt）

**响应示例：**
```json
{
  "success": true,
  "result": "✅ Gemini推文分析结果：\n\n根据这些推文...",
  "from_cache": false
}
```

#### 2. 获取推文数据结构示例
```http
GET /api/x-tweets/example-tweet-structure
```

#### 3. 健康检查
```http
GET /api/x-tweets/health
```

### 配置要求
与 YouTube 功能相同，需要配置 Gemini API 密钥。

### 使用示例

**Python 客户端：**
```python
import requests

url = "http://localhost:8000/api/x-tweets/analyze"
data = {
    "tweets_data": [
        {
            "id": "123",
            "text": "AI技术正在改变世界",
            "user": {
                "screen_name": "ai_enthusiast",
                "name": "AI Enthusiast",
                "followers_count": 5000
            },
            "retweet_count": 50,
            "favorite_count": 100,
            "reply_count": 10
        }
    ],
    "analysis_type": "sentiment"
}

response = requests.post(url, json=data)
result = response.json()

if result["success"]:
    print(result["result"])
```

### 功能特点
- ✅ 支持多种分析类型（摘要、情感、趋势）
- ✅ 自动缓存分析结果（6小时有效期）
- ✅ 支持自定义分析提示词
- ✅ 批量分析多条推文

---

## 📚 RAG 知识库功能

### 功能描述
基于向量数据库（Chroma）的 RAG（检索增强生成）知识库系统，支持文档管理和语义检索。

### API 端点

#### 1. 获取所有知识库列表
```http
GET /api/rag/knowledge-bases
```

**响应示例：**
```json
{
  "success": true,
  "knowledge_bases": ["finance", "tech", "general"],
  "count": 3
}
```

#### 2. 创建新知识库
```http
POST /api/rag/knowledge-bases
Content-Type: application/json

{
  "kb_name": "my_knowledge_base",
  "embedding_model": "nomic-embed-text"
}
```

#### 3. 获取知识库信息
```http
GET /api/rag/knowledge-bases/{kb_name}
```

#### 4. 删除知识库
```http
DELETE /api/rag/knowledge-bases/{kb_name}
```

#### 5. 添加文档到知识库
```http
POST /api/rag/add-documents
Content-Type: application/json

{
  "kb_name": "my_knowledge_base",
  "documents": [
    {
      "content": "文档内容1",
      "metadata": {
        "source": "document1.pdf",
        "page": 1
      }
    },
    {
      "content": "文档内容2",
      "metadata": {
        "source": "document2.pdf",
        "page": 1
      }
    }
  ]
}
```

#### 6. 检索知识库
```http
POST /api/rag/search
Content-Type: application/json

{
  "kb_name": "my_knowledge_base",
  "query": "什么是人工智能？",
  "k": 3,
  "score_threshold": 0.15
}
```

**响应示例：**
```json
{
  "success": true,
  "results": [
    {
      "index": 1,
      "content": "人工智能（AI）是计算机科学的一个分支...",
      "metadata": {"source": "ai_intro.pdf", "page": 1},
      "source": "ai_intro.pdf"
    }
  ],
  "count": 1
}
```

#### 7. 健康检查
```http
GET /api/rag/health
```

### 配置要求

**1. 嵌入模型配置**

在 `.env` 文件中配置：
```bash
# Ollama 本地嵌入模型（推荐）
OPENAI_BASE_URL=http://127.0.0.1:11434/v1

# 或使用 OpenAI 兼容的服务
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_API_KEY=your_api_key
```

**2. 安装 Ollama（可选，推荐本地部署）**
```bash
# 下载并安装 Ollama
# 访问 https://ollama.ai/download

# 拉取嵌入模型
ollama pull nomic-embed-text
```

### 使用示例

**创建知识库并添加文档：**
```python
import requests

base_url = "http://localhost:8000/api/rag"

# 1. 创建知识库
create_response = requests.post(
    f"{base_url}/knowledge-bases",
    json={"kb_name": "tech_docs"}
)
print(create_response.json())

# 2. 添加文档
documents = [
    {
        "content": "Python是一种高级编程语言，广泛用于数据科学和人工智能。",
        "metadata": {"source": "python_intro.md", "topic": "programming"}
    },
    {
        "content": "机器学习是人工智能的一个子领域，专注于从数据中学习模式。",
        "metadata": {"source": "ml_intro.md", "topic": "ai"}
    }
]

add_response = requests.post(
    f"{base_url}/add-documents",
    json={"kb_name": "tech_docs", "documents": documents}
)
print(add_response.json())

# 3. 检索知识库
search_response = requests.post(
    f"{base_url}/search",
    json={
        "kb_name": "tech_docs",
        "query": "什么是Python？",
        "k": 2
    }
)
result = search_response.json()

if result["success"]:
    for item in result["results"]:
        print(f"\n内容: {item['content']}")
        print(f"来源: {item['source']}")
```

### 功能特点
- ✅ 基于 Chroma 向量数据库
- ✅ 支持语义相似度检索
- ✅ 可配置相似度阈值
- ✅ 支持文档元数据管理
- ✅ 自动持久化到磁盘

---

## 🔧 安装和部署

### 1. 安装依赖

所有依赖已包含在 `pyproject.toml` 中：

```bash
# 使用 pip
pip install -e .

# 或使用 uv（推荐，更快）
uv pip install -e .
```

主要依赖包括：
- `langchain-google-genai>=2.1.12` - Gemini API 集成
- `chromadb>=1.0.12` - 向量数据库
- `requests>=2.32.4` - HTTP 请求

### 2. 配置环境变量

在 `.env` 文件中添加或确认以下配置：

```bash
# Gemini API（YouTube 和 X 分析必需）
GEMINI_API_KEY=your_gemini_api_key_here
# 或
GOOGLE_API_KEY=your_google_api_key_here

# Ollama 本地模型（RAG 功能推荐）
OPENAI_BASE_URL=http://127.0.0.1:11434/v1
```

### 3. 启动服务

```bash
# 启动后端 API
cd /Users/zhiyangfu/Workspace/AI/InsightTrade
python -m uvicorn app.main:app --reload --port 8000

# 或使用项目脚本
python app/main.py
```

### 4. 验证功能

访问 API 文档：
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

测试健康检查：
```bash
curl http://localhost:8000/api/youtube/health
curl http://localhost:8000/api/x-tweets/health
curl http://localhost:8000/api/rag/health
```

---

## 📊 数据存储

### YouTube 分析缓存
- 位置：`data/cache/youtube_analysis_cache.json`
- 格式：JSON
- 用途：避免重复分析同一视频

### X 推文分析缓存
- 位置：`data/cache/x_analysis_cache.json`
- 格式：JSON
- 有效期：6小时

### RAG 知识库
- 位置：`data/kb/{kb_name}/vectorstore/`
- 格式：Chroma 向量数据库文件
- 持久化：自动保存到磁盘

---

## 🚀 前端集成（待实现）

前端 Vue3 页面需要创建以下组件：

1. **YouTube 视频解读页面** (`frontend/src/views/YouTubeAnalysis.vue`)
   - 视频 URL 输入
   - 分析类型选择
   - 结果展示

2. **X 推文分析页面** (`frontend/src/views/XTweetAnalysis.vue`)
   - 推文数据输入
   - 分析类型选择
   - 批量分析支持

3. **RAG 知识库管理页面** (`frontend/src/views/KnowledgeBase.vue`)
   - 知识库列表
   - 文档上传
   - 检索界面

---

## 📝 注意事项

1. **API 密钥安全**
   - 不要在前端直接暴露 API 密钥
   - 建议在后端统一管理密钥

2. **速率限制**
   - Gemini API 有调用频率限制
   - 建议使用缓存机制减少重复调用

3. **数据隐私**
   - YouTube 和 X 数据仅用于分析
   - 不会永久存储原始数据（仅缓存分析结果）

4. **Ollama 本地部署**
   - RAG 功能推荐使用本地 Ollama
   - 避免嵌入向量传输到云端

---

## 🐛 故障排查

### YouTube 分析失败
- 检查 GEMINI_API_KEY 是否正确
- 确认视频 URL 格式正确
- 查看后端日志了解详细错误

### X 分析失败
- 确认推文数据格式正确
- 检查 API 密钥配置

### RAG 检索无结果
- 确认知识库已创建并包含文档
- 降低 score_threshold 阈值（如 0.1）
- 检查 Ollama 服务是否运行

---

## 📚 相关文档

- [API 文档](http://localhost:8000/docs)
- [配置指南](./configuration_guide.md)
- [开发指南](./DEVELOPMENT.md)

---

**迁移完成时间**: 2025-11-30
**版本**: v1.0.0-preview
