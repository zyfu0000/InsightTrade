import request from './request'
import type { ApiResponse } from './request'

// YouTube 视频分析请求参数
export interface YouTubeAnalysisRequest {
  video_url: string
}

// YouTube 视频分析响应
export interface YouTubeAnalysisResponse {
  video_url: string
  video_id: string
  analysis: string
  model_used: string
  timestamp: string
  cached: boolean
}

// YouTube 用户信息
export interface YouTubeUserInfo {
  id: string
  title: string
  thumbnail: string
  description: string
  subscriber_count: number
  video_count: number
}

// YouTube 订阅频道
export interface YouTubeSubscription {
  id: string
  title: string
  description: string
  thumbnail: string
  published_at: string
  total_item_count: number
}

// YouTube 视频信息
export interface YouTubeVideo {
  video_id: string
  title: string
  description: string
  thumbnail: string
  published_at: string
  channel_title: string
  url: string
  duration?: string
  view_count?: number
}

/**
 * 分析 YouTube 视频
 */
export const analyzeYouTubeVideo = (data: YouTubeAnalysisRequest): Promise<ApiResponse<YouTubeAnalysisResponse>> => {
  return request({
    url: '/api/youtube/analyze',
    method: 'post',
    data
  }) as Promise<ApiResponse<YouTubeAnalysisResponse>>
}

/**
 * 获取视频分析历史
 */
export const getAnalysisHistory = (): Promise<ApiResponse<YouTubeAnalysisResponse[]>> => {
  return request({
    url: '/api/youtube/history',
    method: 'get'
  }) as Promise<ApiResponse<YouTubeAnalysisResponse[]>>
}

/**
 * 清除 YouTube 分析缓存
 */
export const clearYouTubeCache = (): Promise<ApiResponse<{ message: string }>> => {
  return request({
    url: '/api/youtube/cache/clear',
    method: 'delete'
  }) as Promise<ApiResponse<{ message: string }>>
}

// ==================== OAuth 相关接口 ====================

/**
 * 获取 YouTube OAuth 授权 URL
 */
export const getOAuthAuthUrl = (): Promise<ApiResponse<{ auth_url: string }>> => {
  return request({
    url: '/api/youtube/oauth/auth-url',
    method: 'get'
  }) as Promise<ApiResponse<{ auth_url: string }>>
}

/**
 * 处理 OAuth 回调
 */
export const handleOAuthCallback = (code: string, state?: string): Promise<ApiResponse<{
  user_info: YouTubeUserInfo
  token_expires_in: number
}>> => {
  return request({
    url: '/api/youtube/oauth/callback',
    method: 'post',
    params: { code, state }
  }) as Promise<ApiResponse<{
    user_info: YouTubeUserInfo
    token_expires_in: number
  }>>
}

/**
 * 检查 OAuth 认证状态
 */
export const checkOAuthStatus = (): Promise<ApiResponse<{
  authenticated: boolean
  user_info?: YouTubeUserInfo
}>> => {
  return request({
    url: '/api/youtube/oauth/status',
    method: 'get'
  }) as Promise<ApiResponse<{
    authenticated: boolean
    user_info?: YouTubeUserInfo
  }>>
}

/**
 * 撤销 OAuth 授权
 */
export const revokeOAuth = (): Promise<ApiResponse<null>> => {
  return request({
    url: '/api/youtube/oauth/revoke',
    method: 'delete'
  }) as Promise<ApiResponse<null>>
}

/**
 * 获取用户的 YouTube 订阅列表
 */
export const getSubscriptions = (maxResults = 50): Promise<ApiResponse<YouTubeSubscription[]>> => {
  return request({
    url: '/api/youtube/subscriptions',
    method: 'get',
    params: { max_results: maxResults }
  }) as Promise<ApiResponse<YouTubeSubscription[]>>
}

/**
 * 获取指定频道的视频列表
 */
export const getChannelVideos = (channelId: string, maxResults = 20): Promise<ApiResponse<YouTubeVideo[]>> => {
  return request({
    url: `/api/youtube/channels/${channelId}/videos`,
    method: 'get',
    params: { max_results: maxResults }
  }) as Promise<ApiResponse<YouTubeVideo[]>>
}
