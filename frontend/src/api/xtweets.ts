import request from './request'
import type { ApiResponse } from './request'

// X 推文分析类型
export type AnalysisType = 'summary' | 'sentiment' | 'trend'

// X 推文分析请求参数
export interface XTweetAnalysisRequest {
  tweets: string[]
  analysis_type?: AnalysisType
  custom_prompt?: string
}

// X 推文分析响应
export interface XTweetAnalysisResponse {
  analysis: string
  analysis_type: AnalysisType
  tweet_count: number
  model_used: string
  timestamp: string
  cached: boolean
}

/**
 * 分析 X/Twitter 推文
 */
export const analyzeXTweets = (data: XTweetAnalysisRequest) => {
  return request<ApiResponse<XTweetAnalysisResponse>>({
    url: '/api/x-tweets/analyze',
    method: 'post',
    data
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
