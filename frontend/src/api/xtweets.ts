import request from './request'
import type { ApiResponse } from './request'

// X 推文分析类型
export type AnalysisType = 'summary' | 'sentiment' | 'trends' | 'trend'

// 推文数据结构
export interface TweetData {
  id: string
  text: string
  user: {
    name: string
    screen_name: string
    followers_count?: number
    verified?: boolean
  }
  created_at?: string
  retweet_count?: number
  favorite_count?: number
  reply_count?: number
  url?: string
}

// X 推文分析请求参数
export interface XTweetAnalysisRequest {
  tweets_data: TweetData[]
  analysis_type?: AnalysisType
  custom_prompt?: string
  api_key?: string
}

// 搜索推文请求参数
export interface SearchTweetsRequest {
  query: string
  limit?: number
  analysis_type?: AnalysisType
}

// 用户推文请求参数
export interface UserTweetsRequest {
  username?: string
  limit?: number
  analysis_type?: AnalysisType
}

// X 账号配置请求
export interface XAccountConfigRequest {
  username: string
  password: string
}

// X 推文分析响应
export interface XTweetAnalysisResponse {
  analysis: string
  analysis_type: AnalysisType
  tweet_count: number
  model_used: string
  timestamp: string
  cached: boolean
  tweets?: TweetData[]
  query?: string
  target_user?: string
}

// X 账号状态响应
export interface XAccountStatus {
  configured: boolean
  username: string
  cookies_valid: boolean
  last_login: string | null
}

/**
 * 分析 X/Twitter 推文（手动输入模式）
 */
export const analyzeXTweets = (data: XTweetAnalysisRequest) => {
  return request<ApiResponse<XTweetAnalysisResponse>>({
    url: '/api/x-tweets/analyze',
    method: 'post',
    data
  })
}

/**
 * 搜索并分析推文
 */
export const searchXTweets = (data: SearchTweetsRequest) => {
  return request<ApiResponse<XTweetAnalysisResponse>>({
    url: '/api/x-tweets/search',
    method: 'post',
    data
  })
}

/**
 * 获取并分析用户推文
 */
export const getUserTweets = (username: string, data?: UserTweetsRequest) => {
  return request<ApiResponse<XTweetAnalysisResponse>>({
    url: `/api/x-tweets/user/${username}`,
    method: 'post',
    data: data || {}
  })
}

/**
 * 仅抓取推文（不分析）
 */
export const scrapeSearchTweets = (data: SearchTweetsRequest) => {
  return request<ApiResponse<{ tweets: TweetData[]; tweet_count: number; query: string }>>({
    url: '/api/x-tweets/scrape/search',
    method: 'post',
    data
  })
}

/**
 * 仅抓取用户推文（不分析）
 */
export const scrapeUserTweets = (username: string, limit: number = 20) => {
  return request<ApiResponse<{ tweets: TweetData[]; tweet_count: number; target_user: string }>>({
    url: `/api/x-tweets/scrape/user/${username}`,
    method: 'post',
    params: { limit }
  })
}

/**
 * 获取推文分析历史
 */
export const getXAnalysisHistory = () => {
  return request<ApiResponse<XTweetAnalysisResponse[]>>({
    url: '/api/x-tweets/history',
    method: 'get'
  })
}

/**
 * 清除 X 推文分析缓存
 */
export const clearXTweetsCache = () => {
  return request<ApiResponse<{ message: string }>>({
    url: '/api/x-tweets/cache/clear',
    method: 'delete'
  })
}

/**
 * 配置 X 账号
 */
export const configureXAccount = (data: XAccountConfigRequest) => {
  return request<ApiResponse<{ username: string; configured: boolean }>>({
    url: '/api/x-tweets/account/config',
    method: 'post',
    data
  })
}

/**
 * 获取 X 账号状态
 */
export const getXAccountStatus = () => {
  return request<ApiResponse<XAccountStatus>>({
    url: '/api/x-tweets/account/status',
    method: 'get'
  })
}

/**
 * 健康检查
 */
export const checkXTweetsHealth = () => {
  return request<{ status: string; service: string }>({
    url: '/api/x-tweets/health',
    method: 'get'
  })
}
