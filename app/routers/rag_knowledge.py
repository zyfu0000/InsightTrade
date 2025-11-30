"""
RAG 知识库 API 路由
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Optional
from app.tools.rag_tool import (
    RAGTool,
    get_all_knowledge_bases,
    create_knowledge_base
)

router = APIRouter(prefix="/api/rag", tags=["RAG Knowledge Base"])


class CreateKBRequest(BaseModel):
    """创建知识库请求"""
    kb_name: str
    embedding_model: Optional[str] = "nomic-embed-text"


class AddDocumentsRequest(BaseModel):
    """添加文档请求"""
    kb_name: str
    documents: List[Dict]  # [{"content": "...", "metadata": {...}}]


class SearchRequest(BaseModel):
    """检索请求"""
    kb_name: str
    query: str
    k: int = 3
    score_threshold: float = 0.15


class KBInfoResponse(BaseModel):
    """知识库信息响应"""
    success: bool
    name: Optional[str] = None
    path: Optional[str] = None
    exists: Optional[bool] = None
    embedding_model: Optional[str] = None
    error: Optional[str] = None


@router.get("/knowledge-bases")
async def list_knowledge_bases():
    """
    获取所有知识库列表
    """
    try:
        kb_list = get_all_knowledge_bases()
        return {
            "success": True,
            "data": kb_list,
            "message": f"获取到 {len(kb_list)} 个知识库"
        }
    except Exception as e:
        return {
            "success": False,
            "data": None,
            "message": str(e)
        }


@router.post("/knowledge-bases")
async def create_kb(request: CreateKBRequest):
    """
    创建新知识库
    
    - **kb_name**: 知识库名称
    - **embedding_model**: 嵌入模型名称（可选）
    """
    try:
        result = create_knowledge_base(request.kb_name)
        
        if result.get("success"):
            return {
                "success": True,
                "data": {
                    "kb_name": request.kb_name,
                    "message": result.get("message", "知识库创建成功")
                },
                "message": "创建成功"
            }
        else:
            return {
                "success": False,
                "data": None,
                "message": result.get("error", "创建失败")
            }
        
    except Exception as e:
        return {
            "success": False,
            "data": None,
            "message": str(e)
        }


@router.get("/knowledge-bases/{kb_name}")
async def get_kb_info(kb_name: str):
    """
    获取知识库信息
    
    - **kb_name**: 知识库名称
    """
    try:
        rag_tool = RAGTool(kb_name)
        info = rag_tool.get_knowledge_base_info()
        
        if info.get("success"):
            return {
                "success": True,
                "data": info,
                "message": "获取成功"
            }
        else:
            return {
                "success": False,
                "data": None,
                "message": info.get("error", "获取失败")
            }
        
    except Exception as e:
        return {
            "success": False,
            "data": None,
            "message": str(e)
        }


@router.delete("/knowledge-bases/{kb_name}")
async def delete_kb(kb_name: str):
    """
    删除知识库
    
    - **kb_name**: 知识库名称
    """
    try:
        rag_tool = RAGTool(kb_name)
        result = rag_tool.delete_knowledge_base()
        
        if result.get("success"):
            return {
                "success": True,
                "data": None,
                "message": "删除成功"
            }
        else:
            return {
                "success": False,
                "data": None,
                "message": result.get("error", "删除失败")
            }
        
    except Exception as e:
        return {
            "success": False,
            "data": None,
            "message": str(e)
        }


@router.post("/add-documents")
async def add_documents(request: AddDocumentsRequest):
    """
    向知识库添加文档
    
    - **kb_name**: 知识库名称
    - **documents**: 文档列表，每个文档包含 content 和 metadata
    """
    try:
        rag_tool = RAGTool(request.kb_name)
        result = rag_tool.add_documents(request.documents)
        
        if result.get("success"):
            return {
                "success": True,
                "data": {
                    "count": result.get("count", 0)
                },
                "message": f"成功添加 {result.get('count', 0)} 个文档"
            }
        else:
            return {
                "success": False,
                "data": None,
                "message": result.get("error", "添加失败")
            }
        
    except Exception as e:
        return {
            "success": False,
            "data": None,
            "message": str(e)
        }


@router.post("/search")
async def search_knowledge_base(request: SearchRequest):
    """
    检索知识库
    
    - **kb_name**: 知识库名称
    - **query**: 查询文本
    - **k**: 返回结果数量（默认3）
    - **score_threshold**: 相似度阈值（默认0.15）
    """
    try:
        rag_tool = RAGTool(request.kb_name)
        result = rag_tool.search(
            query=request.query,
            k=request.k,
            score_threshold=request.score_threshold
        )
        
        if result.get("success"):
            return {
                "success": True,
                "data": {
                    "query": request.query,
                    "results": result.get("results", []),
                    "kb_name": request.kb_name
                },
                "message": f"找到 {len(result.get('results', []))} 个相关结果"
            }
        else:
            return {
                "success": False,
                "data": None,
                "message": result.get("error", "检索失败")
            }
        
    except Exception as e:
        return {
            "success": False,
            "data": None,
            "message": str(e)
        }


@router.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "ok", "service": "RAG Knowledge Base"}
