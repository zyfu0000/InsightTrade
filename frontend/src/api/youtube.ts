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

/**
 * 分析 YouTube 视频
 */
export const analyzeYouTubeVideo = (data: YouTubeAnalysisRequest) => {
  return request<ApiResponse<YouTubeAnalysisResponse>>({
    url: '/api/youtube/analyze',
    method: 'post',
    data
  })
}

/**
 * 获取视频分析历史
 */
export const getAnalysisHistory = () => {
  return request<ApiResponse<YouTubeAnalysisResponse[]>>({
    url: '/api/youtube/history',
    method: 'get'
  })
}

/**
 * 清除 YouTube 分析缓存
 */
export const clearYouTubeCache = () => {
  return request<ApiResponse<{ message: string }>>({
    url: '/api/youtube/cache/clear',
    method: 'delete'
  })
}
