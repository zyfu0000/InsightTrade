# YouTube OAuth 配置指南

本文档说明如何配置 YouTube OAuth 功能，让用户可以浏览订阅的频道并使用 AI 解读视频内容。

## 1. 前提条件

- Google Cloud Platform 账号
- YouTube 频道（用于测试）

## 2. 创建 Google Cloud 项目

### 2.1 访问 Google Cloud Console

访问：https://console.cloud.google.com/

### 2.2 创建新项目

1. 点击顶部项目下拉菜单
2. 点击"新建项目"
3. 输入项目名称（如：InsightTrade YouTube）
4. 点击"创建"

## 3. 启用 YouTube Data API v3

### 3.1 启用 API

1. 在左侧菜单选择"API 和服务" > "库"
2. 搜索"YouTube Data API v3"
3. 点击进入，点击"启用"

## 4. 创建 OAuth 2.0 凭据

### 4.1 配置 OAuth 同意屏幕

1. 在左侧菜单选择"API 和服务" > "OAuth 同意屏幕"
2. 选择"外部"（或"内部"如果是 Google Workspace 组织）
3. 点击"创建"

#### 填写应用信息：

- **应用名称**：InsightTrade
- **用户支持电子邮件**：你的邮箱
- **应用徽标**：（可选）
- **应用首页链接**：http://localhost:5173
- **应用隐私政策链接**：（可选）
- **应用服务条款链接**：（可选）
- **已获授权的网域**：localhost
- **开发者联系信息**：你的邮箱

#### 添加作用域：

1. 点击"添加或移除作用域"
2. 搜索并添加：`https://www.googleapis.com/auth/youtube.readonly`
3. 点击"更新"
4. 点击"保存并继续"

#### 测试用户：

1. 点击"添加用户"
2. 输入你的 Google 账号邮箱
3. 点击"保存并继续"

### 4.2 创建 OAuth 客户端 ID

1. 在左侧菜单选择"API 和服务" > "凭据"
2. 点击"创建凭据" > "OAuth 客户端 ID"
3. 应用类型选择"Web 应用"
4. 名称：InsightTrade Web Client

#### 配置重定向 URI：

**开发环境：**
- `http://localhost:5173/oauth/youtube/callback`
- `http://localhost:5173`

**生产环境（根据实际情况添加）：**
- `https://yourdomain.com/oauth/youtube/callback`

5. 点击"创建"
6. **保存客户端 ID 和客户端密钥**

## 5. 配置环境变量

### 5.1 后端配置

在项目根目录的 `.env` 文件中添加：

```bash
# YouTube OAuth 配置
YOUTUBE_CLIENT_ID=你的客户端ID.apps.googleusercontent.com
YOUTUBE_CLIENT_SECRET=你的客户端密钥
YOUTUBE_REDIRECT_URI=http://localhost:5173/oauth/youtube/callback

# YouTube API 密钥（用于视频分析）
GEMINI_API_KEY=你的Gemini API密钥
```

### 5.2 前端配置（可选）

如果需要在前端使用不同的重定向 URI，可以在前端环境变量中配置：

```bash
# frontend/.env.local
VITE_YOUTUBE_REDIRECT_URI=http://localhost:5173/oauth/youtube/callback
```

## 6. 重启服务

### 6.1 重启后端

```bash
# 停止当前运行的后端
# 重新启动
cd /path/to/InsightTrade
python main.py
```

### 6.2 重启前端

```bash
cd frontend
npm run dev
```

## 7. 测试功能

### 7.1 访问 YouTube 浏览器

1. 访问：http://localhost:5173/tools/youtube-browser
2. 点击"绑定 YouTube 账号"按钮
3. 在弹出的 Google 授权页面登录并授权
4. 授权成功后会自动跳转回应用

### 7.2 功能测试

- **订阅列表**：左侧显示你的 YouTube 订阅频道
- **视频列表**：点击频道后中间显示该频道的视频
- **视频解读**：点击视频后在右侧点击"开始解读"按钮

## 8. 常见问题

### 8.1 重定向 URI 不匹配

**错误信息**：`redirect_uri_mismatch`

**解决方案**：
1. 检查 Google Cloud Console 中配置的重定向 URI 是否与 `.env` 中的一致
2. 确保 URI 完全匹配（包括协议、端口号等）
3. 重新保存 OAuth 客户端配置后等待几分钟生效

### 8.2 授权码已过期

**错误信息**：`invalid_grant`

**解决方案**：
1. 重新进行授权流程
2. 检查系统时间是否准确
3. 清除浏览器缓存后重试

### 8.3 API 配额限制

YouTube Data API v3 有每日配额限制（默认 10,000 单位）

**查询配额使用情况**：
1. Google Cloud Console > "API 和服务" > "配额和系统限制"
2. 搜索"YouTube Data API v3"

**请求增加配额**：
如果需要更高的配额，可以在配额页面申请增加

## 9. 生产环境部署

### 9.1 更新重定向 URI

1. 在 Google Cloud Console 添加生产环境的重定向 URI
2. 更新 `.env` 文件中的 `YOUTUBE_REDIRECT_URI`
3. 重启服务

### 9.2 OAuth 应用验证

如果需要公开使用，需要提交 OAuth 应用进行 Google 审核：

1. 完善 OAuth 同意屏幕信息
2. 准备隐私政策和服务条款页面
3. 在 Google Cloud Console 提交审核

## 10. 安全建议

1. **保密客户端密钥**：不要提交到 Git 仓库
2. **使用 HTTPS**：生产环境必须使用 HTTPS
3. **定期轮换密钥**：建议定期更换客户端密钥
4. **最小权限原则**：只请求必要的 OAuth 作用域
5. **监控 API 使用**：定期检查 API 配额使用情况

## 11. 功能架构

### 11.1 认证流程

```
用户 -> 前端 -> 后端获取授权URL 
    -> Google OAuth -> 用户授权 
    -> 回调后端 -> 交换令牌 
    -> 保存令牌 -> 返回用户信息
```

### 11.2 令牌管理

- **存储位置**：`data/oauth_tokens/youtube_{user_id}.json`
- **令牌类型**：Access Token + Refresh Token
- **自动刷新**：令牌过期前5分钟自动刷新
- **用户隔离**：每个用户独立的令牌文件

### 11.3 API 端点

**OAuth 认证：**
- `GET /api/youtube/oauth/auth-url` - 获取授权URL
- `POST /api/youtube/oauth/callback` - 处理授权回调
- `GET /api/youtube/oauth/status` - 检查认证状态
- `DELETE /api/youtube/oauth/revoke` - 撤销授权

**YouTube 数据：**
- `GET /api/youtube/subscriptions` - 获取订阅列表
- `GET /api/youtube/channels/{id}/videos` - 获取频道视频
- `POST /api/youtube/analyze` - 分析视频内容

## 12. 参考资源

- [YouTube Data API v3 文档](https://developers.google.com/youtube/v3)
- [Google OAuth 2.0 文档](https://developers.google.com/identity/protocols/oauth2)
- [API 配额管理](https://console.cloud.google.com/apis/api/youtube.googleapis.com/quotas)
