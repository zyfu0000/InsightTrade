# YouTube 功能快速启动指南

## 🚀 5 分钟快速开始

### 第一步：获取 Google OAuth 凭据

1. 访问 [Google Cloud Console](https://console.cloud.google.com/)
2. 创建新项目或选择现有项目
3. 启用 **YouTube Data API v3**
4. 创建 **OAuth 2.0 客户端 ID**（Web 应用）
5. 添加重定向 URI：
   - `http://localhost:5173/oauth/youtube/callback`
   - `http://localhost:5173`
6. 保存 **客户端 ID** 和 **客户端密钥**

### 第二步：配置环境变量

在项目根目录的 `.env` 文件中添加：

```bash
# YouTube OAuth 配置
YOUTUBE_CLIENT_ID=你的客户端ID.apps.googleusercontent.com
YOUTUBE_CLIENT_SECRET=你的客户端密钥
YOUTUBE_REDIRECT_URI=http://localhost:5173/oauth/youtube/callback

# Gemini API 密钥（用于视频分析）
GEMINI_API_KEY=你的Gemini_API密钥
```

### 第三步：启动服务

#### 启动后端
```bash
python main.py
```

#### 启动前端
```bash
cd frontend
npm run dev
```

### 第四步：使用功能

1. 访问：http://localhost:5173/tools/youtube-browser
2. 点击"绑定 YouTube 账号"
3. 授权后即可浏览订阅和解读视频

## 📝 功能说明

### 1. YouTube 视频浏览器（推荐）✨

**路径**：`/tools/youtube-browser`

**功能**：
- 📺 浏览你的 YouTube 订阅频道
- 🎬 查看频道视频列表
- 🤖 一键 AI 解读视频内容

**使用流程**：
```
绑定账号 -> 选择频道 -> 选择视频 -> AI 解读
```

### 2. YouTube 视频分析（原有功能）

**路径**：`/tools/youtube`

**功能**：
- 直接输入任意 YouTube 视频链接
- AI 快速解读视频内容

## 🔧 故障排除

### 问题 1：重定向 URI 不匹配

**错误**：`redirect_uri_mismatch`

**解决**：
1. 检查 Google Cloud Console 中的重定向 URI
2. 确保与 `.env` 中的 `YOUTUBE_REDIRECT_URI` 完全一致
3. 包括协议（http/https）和端口号

### 问题 2：未找到客户端 ID

**错误**：`需要设置 YOUTUBE_CLIENT_ID 环境变量`

**解决**：
1. 检查 `.env` 文件是否存在
2. 确认环境变量名称正确
3. 重启后端服务

### 问题 3：授权后无法访问订阅

**错误**：`请先绑定 YouTube 账号`

**解决**：
1. 确认 OAuth 回调成功
2. 检查浏览器控制台错误
3. 清除浏览器缓存重试

## 📚 详细文档

- **完整配置指南**：`docs/YOUTUBE_OAUTH_SETUP.md`
- **迁移完成报告**：`YOUTUBE_MIGRATION_COMPLETE.md`
- **API 文档**：访问 http://localhost:8000/docs

## 🎯 功能演示

### 场景 1：浏览投资频道视频

```
1. 进入 YouTube 浏览器
2. 在左侧找到投资类频道（如：财经新闻频道）
3. 点击频道，查看最新视频
4. 选择感兴趣的视频
5. 点击"开始解读"获取 AI 分析
```

### 场景 2：快速分析单个视频

```
1. 复制任意 YouTube 视频链接
2. 进入 YouTube 视频分析页面
3. 粘贴链接
4. 点击"开始分析"
5. 查看 AI 解读结果
```

## 💡 最佳实践

1. **首次使用**：先绑定账号并浏览订阅，熟悉界面
2. **API 配额**：避免短时间内频繁请求，注意配额限制
3. **缓存利用**：相同视频的分析会自动使用缓存，节省 API 调用
4. **结果保存**：重要的分析结果可以下载为 Markdown 文件

## 🔐 安全提示

1. **保密凭据**：不要将 `.env` 文件提交到 Git
2. **定期刷新**：建议定期更换 OAuth 客户端密钥
3. **权限最小化**：只授予 YouTube 只读权限
4. **监控使用**：定期检查 API 配额使用情况

## 🆘 获取帮助

如果遇到问题：

1. 查看 `docs/YOUTUBE_OAUTH_SETUP.md` 详细配置指南
2. 检查后端日志：`logs/app.log`
3. 查看浏览器控制台错误
4. 访问 API 文档：http://localhost:8000/docs

---

**快速开始视频教程**：待补充
**预计配置时间**：5-10 分钟
**技术支持**：查看项目 README.md
