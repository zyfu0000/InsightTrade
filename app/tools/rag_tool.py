"""
RAG 知识库工具
提供向量数据库检索和知识库管理功能
"""
import os
from typing import List, Dict, Optional
from pathlib import Path


class RAGTool:
    """RAG知识库工具类"""
    
    def __init__(self, kb_name: str, embedding_model: str = "nomic-embed-text"):
        """
        初始化RAG工具
        
        Args:
            kb_name: 知识库名称
            embedding_model: 嵌入模型名称
        """
        self.kb_name = kb_name
        self.embedding_model = embedding_model
        self.vectorstore = None
        self.kb_path = Path(__file__).parent.parent.parent / "data" / "kb" / kb_name
        self.kb_path.mkdir(parents=True, exist_ok=True)
    
    def get_embedding_function(self):
        """获取嵌入函数"""
        try:
            # 优先使用OpenAI兼容的嵌入模型
            from langchain_openai import OpenAIEmbeddings
            base_url = os.getenv('OPENAI_BASE_URL', 'http://127.0.0.1:11434/v1')
            return OpenAIEmbeddings(
                base_url=base_url,
                model=self.embedding_model
            )
        except Exception as e:
            print(f"⚠️ 使用OpenAI嵌入模型失败，尝试Ollama: {e}")
            try:
                from langchain_ollama import OllamaEmbeddings
                return OllamaEmbeddings(model=self.embedding_model)
            except Exception as e:
                print(f"❌ 无法加载嵌入模型: {e}")
                raise
    
    def initialize_vectorstore(self):
        """初始化向量数据库"""
        try:
            from langchain_chroma import Chroma
            
            persist_directory = str(self.kb_path / "vectorstore")
            
            self.vectorstore = Chroma(
                collection_name=self.kb_name,
                embedding_function=self.get_embedding_function(),
                persist_directory=persist_directory,
            )
            
            print(f"✅ 向量数据库已初始化: {self.kb_name}")
            return True
            
        except Exception as e:
            print(f"❌ 初始化向量数据库失败: {e}")
            return False
    
    def add_documents(self, documents: List[Dict]) -> dict:
        """
        添加文档到知识库
        
        Args:
            documents: 文档列表，每个文档包含 content 和 metadata
            
        Returns:
            dict: 操作结果
        """
        try:
            if not self.vectorstore:
                if not self.initialize_vectorstore():
                    return {
                        "success": False,
                        "error": "向量数据库初始化失败"
                    }
            
            from langchain.schema import Document
            
            docs = [
                Document(
                    page_content=doc['content'],
                    metadata=doc.get('metadata', {})
                )
                for doc in documents
            ]
            
            self.vectorstore.add_documents(docs)
            
            return {
                "success": True,
                "message": f"成功添加 {len(documents)} 个文档到知识库 {self.kb_name}"
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": f"添加文档失败: {e}"
            }
    
    def search(
        self, 
        query: str, 
        k: int = 3, 
        score_threshold: float = 0.15
    ) -> dict:
        """
        检索知识库
        
        Args:
            query: 查询文本
            k: 返回结果数量
            score_threshold: 相似度阈值
            
        Returns:
            dict: 检索结果
        """
        try:
            if not self.vectorstore:
                if not self.initialize_vectorstore():
                    return {
                        "success": False,
                        "error": "向量数据库初始化失败"
                    }
            
            retriever = self.vectorstore.as_retriever(
                search_type="similarity_score_threshold",
                search_kwargs={
                    "k": k,
                    "score_threshold": score_threshold,
                }
            )
            
            results = retriever.invoke(query)
            
            formatted_results = []
            for i, doc in enumerate(results, 1):
                formatted_results.append({
                    "index": i,
                    "content": doc.page_content,
                    "metadata": doc.metadata,
                    "source": doc.metadata.get("source", "unknown")
                })
            
            return {
                "success": True,
                "results": formatted_results,
                "count": len(formatted_results)
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": f"检索失败: {e}"
            }
    
    def delete_knowledge_base(self) -> dict:
        """删除知识库"""
        try:
            import shutil
            
            if self.kb_path.exists():
                shutil.rmtree(self.kb_path)
                self.vectorstore = None
                
                return {
                    "success": True,
                    "message": f"知识库 {self.kb_name} 已删除"
                }
            else:
                return {
                    "success": False,
                    "error": "知识库不存在"
                }
                
        except Exception as e:
            return {
                "success": False,
                "error": f"删除知识库失败: {e}"
            }
    
    def get_knowledge_base_info(self) -> dict:
        """获取知识库信息"""
        try:
            if not self.kb_path.exists():
                return {
                    "success": False,
                    "error": "知识库不存在"
                }
            
            vectorstore_path = self.kb_path / "vectorstore"
            
            info = {
                "success": True,
                "name": self.kb_name,
                "path": str(self.kb_path),
                "exists": vectorstore_path.exists(),
                "embedding_model": self.embedding_model
            }
            
            return info
            
        except Exception as e:
            return {
                "success": False,
                "error": f"获取知识库信息失败: {e}"
            }


def get_all_knowledge_bases() -> List[str]:
    """获取所有知识库列表"""
    kb_root = Path(__file__).parent.parent.parent / "data" / "kb"
    
    if not kb_root.exists():
        kb_root.mkdir(parents=True, exist_ok=True)
        return []
    
    kb_names = [
        f.name for f in kb_root.iterdir() 
        if f.is_dir() and not f.name.startswith('.')
    ]
    
    return kb_names


def create_knowledge_base(kb_name: str) -> dict:
    """创建新知识库"""
    try:
        rag_tool = RAGTool(kb_name)
        if rag_tool.initialize_vectorstore():
            return {
                "success": True,
                "message": f"知识库 {kb_name} 创建成功"
            }
        else:
            return {
                "success": False,
                "error": "创建知识库失败"
            }
    except Exception as e:
        return {
            "success": False,
            "error": f"创建知识库失败: {e}"
        }
