# 🚀 快速启动指南

## 新功能概述

本项目新增了三个强大的 AI 智能工具：

1. **YouTube 视频分析** - AI 智能解读视频内容
2. **X/Twitter 推文分析** - 市场情绪与趋势洞察
3. **RAG 知识库** - 智能知识管理与检索

---

## 📋 前置要求

### 1. 环境配置

确保 `.env` 文件中配置了以下内容：

```bash
# Gemini API Key（YouTube 和 X 推文分析必需）
GEMINI_API_KEY=your_gemini_api_key_here

# Ollama 配置（RAG 知识库推荐）
OPENAI_BASE_URL=http://127.0.0.1:11434/v1
```

### 2. Python 依赖

所有依赖已包含在 `pyproject.toml` 中，无需额外安装。

### 3. 前端依赖

前端已包含所有必要依赖（`marked` 等），无需额外安装。

---

## 🏃 启动步骤

### 方式一：完整启动（推荐）

#### 1. 启动后端服务

```bash
cd /Users/zhiyangfu/Workspace/AI/InsightTrade
python -m uvicorn app.main:app --reload --port 8000
```

#### 2. 启动前端开发服务器

打开新的终端窗口：

```bash
cd /Users/zhiyangfu/Workspace/AI/InsightTrade/frontend
npm run dev
```

#### 3. 访问应用

浏览器打开：http://localhost:5173

点击左侧菜单中的 **"智能工具"**，即可看到三个新功能：
- 📹 YouTube 视频分析
- 🐦 X 推文分析
- 📚 RAG 知识库

---

### 方式二：仅测试后端 API

#### 1. 启动后端服务

```bash
cd /Users/zhiyangfu/Workspace/AI/InsightTrade
python -m uvicorn app.main:app --reload --port 8000
```

#### 2. 访问 API 文档

浏览器打开：http://localhost:8000/docs

在 Swagger UI 中可以找到以下 API 分组：
- **youtube** - YouTube 视频分析接口
- **x-tweets** - X 推文分析接口
- **rag-knowledge** - RAG 知识库接口

#### 3. 运行测试脚本

```bash
python tests/test_new_features.py
```

---

## 🎯 快速体验

### 1️⃣ YouTube 视频分析

**步骤**：
1. 访问 `/tools/youtube`
2. 输入 YouTube 视频链接（例如：`https://www.youtube.com/watch?v=xxxxx`）
3. 选择 AI 模型（推荐 Gemini 2.5 Pro）
4. 选择输出语言（中文/英文）
5. 点击"开始分析"

**示例 API 调用**：

```bash
curl -X POST "http://localhost:8000/youtube/analyze" \
  -H "Content-Type: application/json" \
  -d '{
    "video_url": "https://www.youtube.com/watch?v=xxxxx",
    "model": "gemini-2.5-pro",
    "language": "zh"
  }'
```

---

### 2️⃣ X/Twitter 推文分析

**步骤**：
1. 访问 `/tools/xtweets`
2. 输入多条推文（每行一条）
3. 选择分析类型：
   - **内容摘要** - 提取关键信息
   - **情感分析** - 分析市场情绪
   - **趋势洞察** - 发现热点趋势
4. 可选：输入自定义分析提示
5. 点击"开始分析"

**示例 API 调用**：

```bash
curl -X POST "http://localhost:8000/x-tweets/analyze" \
  -H "Content-Type: application/json" \
  -d '{
    "tweets": [
      "Just announced: Major breakthrough in AI technology!",
      "The market is responding positively to the latest earnings report.",
      "Investors should watch closely for next quarter performance."
    ],
    "analysis_type": "summary",
    "model": "gemini-2.5-pro"
  }'
```

---

### 3️⃣ RAG 知识库

**步骤**：

**创建知识库**：
1. 访问 `/tools/knowledge`
2. 点击"创建知识库"按钮
3. 输入知识库名称（例如：`trading_knowledge`）
4. 确认创建

**添加文档**：
1. 选择刚创建的知识库
2. 点击"添加文档"按钮
3. 输入文档内容（每行一个文档）
4. 确认添加

**知识检索**：
1. 在左侧"知识检索"区输入查询内容
2. 设置返回数量（Top-K）
3. 点击"开始检索"
4. 在右侧"检索结果"标签页查看结果

**示例 API 调用**：

```bash
# 创建知识库
curl -X POST "http://localhost:8000/rag-knowledge/kb/trading_knowledge"

# 添加文档
curl -X POST "http://localhost:8000/rag-knowledge/documents" \
  -H "Content-Type: application/json" \
  -d '{
    "kb_name": "trading_knowledge",
    "documents": [
      "股票投资的核心原则是价值投资。",
      "技术分析通过研究历史价格和成交量来预测未来走势。",
      "基本面分析关注公司的财务状况和行业地位。"
    ]
  }'

# 查询知识
curl -X POST "http://localhost:8000/rag-knowledge/query" \
  -H "Content-Type: application/json" \
  -d '{
    "kb_name": "trading_knowledge",
    "query": "什么是价值投资？",
    "top_k": 3
  }'
```

---

## 📊 功能特性

### YouTube 视频分析
- ✅ 支持多种 YouTube URL 格式
- ✅ 三种 Gemini 模型自动轮换
- ✅ 智能缓存机制
- ✅ 历史记录管理
- ✅ Markdown 格式输出
- ✅ 结果复制与下载

### X/Twitter 推文分析
- ✅ 批量推文分析
- ✅ 三种分析类型（摘要/情感/趋势）
- ✅ 自定义分析提示
- ✅ 6小时缓存机制
- ✅ 历史记录管理
- ✅ Markdown 格式输出

### RAG 知识库
- ✅ 多知识库管理
- ✅ 批量文档添加
- ✅ 语义相似度检索
- ✅ 向量数据库持久化
- ✅ 文档元数据支持
- ✅ Top-K 配置

---

## 🔍 故障排查

### 问题 1: 后端启动失败

**原因**：依赖未安装或版本不匹配

**解决方案**：
```bash
pip install -r requirements.txt
# 或使用 uv
uv pip install -e .
```

### 问题 2: Gemini API 调用失败

**原因**：API Key 未配置或无效

**解决方案**：
1. 检查 `.env` 文件中的 `GEMINI_API_KEY`
2. 确认 API Key 有效
3. 查看后端日志获取详细错误信息

### 问题 3: 前端无法访问后端 API

**原因**：CORS 配置或端口问题

**解决方案**：
1. 确认后端运行在 8000 端口
2. 检查 `frontend/src/api/request.ts` 中的 API 基础 URL
3. 查看浏览器控制台的网络请求

### 问题 4: RAG 知识库检索失败

**原因**：Ollama 未启动或向量数据库初始化失败

**解决方案**：
1. 确认 Ollama 服务运行正常
2. 检查 `OPENAI_BASE_URL` 配置
3. 查看 `data/kb/` 目录权限

---

## 📚 相关文档

| 文档 | 说明 |
|------|------|
| [FRONTEND_FEATURES.md](./docs/FRONTEND_FEATURES.md) | 前端功能详细指南 |
| [FRONTEND_UPDATE_SUMMARY.md](./docs/FRONTEND_UPDATE_SUMMARY.md) | 前端更新总结 |
| [NEW_FEATURES.md](./docs/NEW_FEATURES.md) | 后端 API 文档 |
| [MIGRATION_SUMMARY.md](./MIGRATION_SUMMARY.md) | 功能迁移总结 |

---

## 🎉 开始使用

现在您已经了解了如何启动和使用新功能！

**推荐操作顺序**：
1. ✅ 启动后端和前端服务
2. ✅ 访问 http://localhost:5173
3. ✅ 点击"智能工具"菜单
4. ✅ 依次体验三个功能
5. ✅ 查看 API 文档了解更多细节

**获取帮助**：
- 查看完整文档：`docs/` 目录
- 运行测试脚本：`tests/test_new_features.py`
- 查看 API 文档：http://localhost:8000/docs

---

**祝您使用愉快！** 🚀

---

**最后更新**: 2025-11-30  
**版本**: 1.0.0
