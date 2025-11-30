import request from './request'
import type { ApiResponse } from './request'

// 知识库信息
export interface KnowledgeBase {
  name: string
  document_count: number
  created_at?: string
}

// 文档信息
export interface Document {
  id: string
  content: string
  metadata: Record<string, any>
}

// RAG 查询请求参数
export interface RAGQueryRequest {
  kb_name: string
  query: string
  top_k?: number
}

// RAG 查询响应
export interface RAGQueryResponse {
  query: string
  results: Array<{
    content: string
    metadata: Record<string, any>
    score: number
  }>
  kb_name: string
}

// 添加文档请求参数
export interface AddDocumentRequest {
  kb_name: string
  documents: string[]
  metadatas?: Array<Record<string, any>>
}

/**
 * 创建知识库
 */
export const createKnowledgeBase = (kb_name: string) => {
  return request<ApiResponse<{ message: string; kb_name: string }>>({
    url: `/api/rag-knowledge/kb/${kb_name}`,
    method: 'post'
  })
}

/**
 * 获取知识库列表
 */
export const listKnowledgeBases = () => {
  return request<ApiResponse<KnowledgeBase[]>>({
    url: '/api/rag-knowledge/kb/list',
    method: 'get'
  })
}

/**
 * 删除知识库
 */
export const deleteKnowledgeBase = (kb_name: string) => {
  return request<ApiResponse<{ message: string }>>({
    url: `/api/rag-knowledge/kb/${kb_name}`,
    method: 'delete'
  })
}

/**
 * 添加文档到知识库
 */
export const addDocuments = (data: AddDocumentRequest) => {
  return request<ApiResponse<{ message: string; count: number }>>({
    url: '/api/rag-knowledge/documents',
    method: 'post',
    data
  })
}

/**
 * 删除知识库中的文档
 */
export const deleteDocuments = (kb_name: string, doc_ids: string[]) => {
  return request<ApiResponse<{ message: string }>>({
    url: '/api/rag-knowledge/documents',
    method: 'delete',
    data: { kb_name, doc_ids }
  })
}

/**
 * RAG 查询
 */
export const queryKnowledge = (data: RAGQueryRequest) => {
  return request<ApiResponse<RAGQueryResponse>>({
    url: '/api/rag-knowledge/query',
    method: 'post',
    data
  })
}

/**
 * 获取知识库文档列表
 */
export const getDocuments = (kb_name: string) => {
  return request<ApiResponse<Document[]>>({
    url: `/api/rag-knowledge/kb/${kb_name}/documents`,
    method: 'get'
  })
}
