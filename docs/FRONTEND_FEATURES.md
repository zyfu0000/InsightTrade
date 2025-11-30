# 前端新功能使用指南

## 📋 概述

本文档介绍了新增的三个智能工具前端页面的功能和使用方法。

## 🎯 新增功能

### 1. YouTube 视频分析 (`/tools/youtube`)

**功能描述**：
- 使用 AI 智能解读 YouTube 视频内容
- 提取关键信息和投资洞察
- 支持多种 YouTube URL 格式

**主要特性**：
- ✅ 视频链接输入与验证
- ✅ 多模型选择（Gemini 2.5 Pro/Flash, 2.0 Flash）
- ✅ 中英文输出切换
- ✅ 分析结果实时展示（Markdown 渲染）
- ✅ 缓存机制（避免重复分析）
- ✅ 历史记录查看
- ✅ 结果复制与下载
- ✅ 快速示例模板

**使用流程**：
1. 输入 YouTube 视频链接
2. 选择 AI 模型和输出语言
3. 点击"开始分析"按钮
4. 等待分析完成，查看结果
5. 可复制、下载或查看历史记录

**API 端点**：
- `POST /youtube/analyze` - 分析视频
- `GET /youtube/history` - 获取历史记录
- `DELETE /youtube/cache/clear` - 清除缓存

---

### 2. X/Twitter 推文分析 (`/tools/xtweets`)

**功能描述**：
- AI 驱动的推文智能分析
- 洞察市场情绪与趋势
- 支持批量推文分析

**主要特性**：
- ✅ 批量推文输入（每行一条）
- ✅ 三种分析类型：
  - 📝 内容摘要 - 提取关键信息
  - 😊 情感分析 - 分析市场情绪
  - 📈 趋势洞察 - 发现热点趋势
- ✅ 自定义分析提示词
- ✅ 多模型支持
- ✅ 分析结果展示（Markdown 渲染）
- ✅ 历史记录管理
- ✅ 结果复制、下载和分享
- ✅ 快速示例加载

**使用流程**：
1. 输入多条推文（每行一条）
2. 选择分析类型（摘要/情感/趋势）
3. 可选：输入自定义分析提示
4. 选择 AI 模型
5. 点击"开始分析"
6. 查看分析结果

**API 端点**：
- `POST /x-tweets/analyze` - 分析推文
- `GET /x-tweets/history` - 获取历史记录
- `DELETE /x-tweets/cache/clear` - 清除缓存

---

### 3. RAG 知识库 (`/tools/knowledge`)

**功能描述**：
- 智能知识管理系统
- 支持语义检索与问答
- 基于向量数据库的 RAG 能力

**主要特性**：
- ✅ 知识库管理：
  - 创建/删除知识库
  - 查看知识库列表
  - 显示文档数量
- ✅ 文档管理：
  - 批量添加文档
  - 删除文档
  - 查看文档列表
  - 文档元数据展示
- ✅ 语义检索：
  - 智能问答
  - 相似度搜索
  - 可配置返回数量（Top-K）
  - 相似度分数展示
- ✅ 双标签页界面：
  - 文档管理标签页
  - 检索结果标签页

**使用流程**：

**创建知识库**：
1. 点击"创建知识库"按钮
2. 输入知识库名称（英文）
3. 确认创建

**添加文档**：
1. 选择知识库
2. 点击"添加文档"按钮
3. 输入文档内容（每行一个文档）
4. 确认添加

**知识检索**：
1. 选择知识库
2. 在左侧"知识检索"区输入查询内容
3. 设置返回数量（Top-K）
4. 点击"开始检索"
5. 在右侧"检索结果"标签页查看结果

**API 端点**：
- `POST /rag-knowledge/kb/{kb_name}` - 创建知识库
- `GET /rag-knowledge/kb/list` - 获取知识库列表
- `DELETE /rag-knowledge/kb/{kb_name}` - 删除知识库
- `POST /rag-knowledge/documents` - 添加文档
- `DELETE /rag-knowledge/documents` - 删除文档
- `POST /rag-knowledge/query` - 查询知识
- `GET /rag-knowledge/kb/{kb_name}/documents` - 获取文档列表

---

## 🎨 界面设计

### 统一设计风格

所有三个页面都采用了统一的设计风格：

1. **渐变背景**：紫色渐变背景（#667eea → #764ba2）
2. **卡片布局**：使用 Element Plus Card 组件
3. **响应式设计**：支持不同屏幕尺寸
4. **图标系统**：使用 Element Plus Icons
5. **加载状态**：骨架屏 (Skeleton) 加载效果
6. **空状态**：友好的空状态提示

### 颜色方案

- **主色调**：紫色系（#667eea, #764ba2）
- **YouTube 页面**：紫色主题
- **X 推文页面**：Twitter 蓝色强调（#1DA1F2）
- **知识库页面**：绿色强调（#67c23a）

---

## 📦 技术栈

### 前端框架
- **Vue 3** - Composition API
- **TypeScript** - 类型安全
- **Element Plus** - UI 组件库
- **Vue Router** - 路由管理
- **Axios** - HTTP 请求

### 核心依赖
- `marked` - Markdown 渲染
- `@element-plus/icons-vue` - 图标库
- `dayjs` - 时间处理

---

## 🚀 快速开始

### 1. 启动后端服务

```bash
cd /Users/zhiyangfu/Workspace/AI/InsightTrade
python -m uvicorn app.main:app --reload --port 8000
```

### 2. 启动前端开发服务器

```bash
cd frontend
npm install  # 首次运行
npm run dev
```

### 3. 访问页面

- YouTube 视频分析: http://localhost:5173/tools/youtube
- X 推文分析: http://localhost:5173/tools/xtweets
- RAG 知识库: http://localhost:5173/tools/knowledge

---

## 🔧 配置要求

### 环境变量

在 `.env` 文件中配置：

```bash
# Gemini API（YouTube 和 X 分析必需）
GEMINI_API_KEY=your_gemini_api_key_here

# Ollama（RAG 功能推荐）
OPENAI_BASE_URL=http://127.0.0.1:11434/v1
```

### 浏览器要求

- Chrome/Edge 最新版本
- Firefox 最新版本
- Safari 14+

---

## 📝 API 集成

### API 文件结构

```
frontend/src/api/
├── youtube.ts     # YouTube 视频分析 API
├── xtweets.ts     # X 推文分析 API
└── knowledge.ts   # RAG 知识库 API
```

### 统一响应格式

所有 API 都遵循统一的响应格式：

```typescript
interface ApiResponse<T = any> {
  success: boolean
  data: T
  message: string
  code?: number
  timestamp?: string
}
```

---

## 🎯 最佳实践

### 1. YouTube 视频分析

**推荐用法**：
- 使用 Gemini 2.5 Pro 获得最佳分析质量
- 对于长视频，优先使用缓存机制
- 定期清理缓存以释放存储空间

**注意事项**：
- 视频链接必须是有效的 YouTube URL
- 某些私有视频可能无法分析
- API 有调用频率限制

### 2. X 推文分析

**推荐用法**：
- 批量分析 5-20 条推文效果最佳
- 根据需求选择合适的分析类型
- 使用自定义提示词获得更精准的分析

**注意事项**：
- 推文内容应该相关性较高
- 避免包含过多不相关信息
- 注意缓存有效期（6小时）

### 3. RAG 知识库

**推荐用法**：
- 按主题创建不同的知识库
- 文档内容应该结构化、清晰
- 使用合适的 Top-K 值（通常 3-5）

**注意事项**：
- 知识库名称只能使用英文
- 定期清理不再使用的知识库
- 文档删除后无法恢复

---

## 🐛 常见问题

### Q1: 页面无法加载？
**A**: 检查后端服务是否正常运行，确认 API 端点配置正确。

### Q2: 分析失败？
**A**: 
1. 检查 API Key 是否配置正确
2. 确认网络连接正常
3. 查看后端日志获取详细错误信息

### Q3: 缓存如何工作？
**A**: 
- YouTube 分析：永久缓存（直到手动清除）
- X 推文分析：6小时有效期
- 知识库：自动持久化到磁盘

### Q4: 如何提高分析质量？
**A**: 
1. 选择更强大的 AI 模型
2. 提供更具体的自定义提示词
3. 确保输入内容质量高、相关性强

---

## 📚 相关文档

- [后端 API 文档](./NEW_FEATURES.md)
- [迁移总结](../MIGRATION_SUMMARY.md)
- [项目 README](../README.md)

---

## 🔄 更新日志

### v1.0.0 (2025-11-30)

**新增功能**：
- ✅ YouTube 视频分析页面
- ✅ X/Twitter 推文分析页面
- ✅ RAG 知识库管理页面
- ✅ 统一的 API 集成
- ✅ 响应式界面设计
- ✅ Markdown 渲染支持
- ✅ 历史记录管理
- ✅ 缓存机制

---

## 💡 未来计划

- [ ] 支持更多视频平台（Bilibili、YouTube Shorts）
- [ ] 增强推文情感分析可视化
- [ ] 知识库文档分类和标签系统
- [ ] 批量导入/导出功能
- [ ] 多语言界面支持
- [ ] 移动端适配优化
- [ ] WebSocket 实时更新
- [ ] AI 分析结果对比功能

---

**作者**: TradingAgents-CN Team  
**更新时间**: 2025-11-30  
**版本**: 1.0.0
