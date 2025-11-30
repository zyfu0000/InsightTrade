<template>
  <div class="knowledge-base">
    <!-- 页面头部 -->
    <div class="page-header">
      <div class="header-content">
        <div class="title-section">
          <h1 class="page-title">
            <el-icon class="title-icon"><FolderOpened /></el-icon>
            RAG 知识库
          </h1>
          <p class="page-description">
            智能知识管理系统，支持语义检索与问答
          </p>
        </div>
        <div class="header-actions">
          <el-button @click="showCreateKB" :icon="Plus" type="primary">
            创建知识库
          </el-button>
          <el-button @click="loadKnowledgeBases" :icon="Refresh" type="primary" plain>
            刷新列表
          </el-button>
        </div>
      </div>
    </div>

    <!-- 主要内容区 -->
    <div class="kb-container">
      <el-row :gutter="24">
        <!-- 左侧：知识库列表 -->
        <el-col :span="8">
          <el-card class="kb-list-card" shadow="hover">
            <template #header>
              <div class="card-header">
                <h3>📚 知识库列表</h3>
                <el-tag type="info" size="small">{{ knowledgeBases.length }} 个</el-tag>
              </div>
            </template>

            <div v-if="loading" class="loading-placeholder">
              <el-skeleton :rows="5" animated />
            </div>

            <div v-else-if="knowledgeBases.length === 0" class="empty-state">
              <el-empty description="暂无知识库" :image-size="100">
                <el-button type="primary" @click="showCreateKB">创建第一个知识库</el-button>
              </el-empty>
            </div>

            <div v-else class="kb-list">
              <div
                v-for="kb in knowledgeBases"
                :key="kb.name"
                class="kb-item"
                :class="{ active: selectedKB === kb.name }"
                @click="selectKB(kb.name)"
              >
                <div class="kb-info">
                  <div class="kb-name">
                    <el-icon><Folder /></el-icon>
                    {{ kb.name }}
                  </div>
                  <div class="kb-meta">
                    <el-tag size="small" type="info">{{ kb.document_count }} 文档</el-tag>
                  </div>
                </div>
                <div class="kb-actions">
                  <el-button
                    size="small"
                    type="danger"
                    :icon="Delete"
                    link
                    @click.stop="deleteKB(kb.name)"
                  />
                </div>
              </div>
            </div>
          </el-card>

          <!-- 查询区域 -->
          <el-card v-if="selectedKB" class="query-card" shadow="hover" style="margin-top: 16px">
            <template #header>
              <div class="card-header">
                <h3>🔍 知识检索</h3>
              </div>
            </template>

            <el-form :model="queryForm" label-width="80px">
              <el-form-item label="查询内容">
                <el-input
                  v-model="queryForm.query"
                  type="textarea"
                  :rows="4"
                  placeholder="输入问题或关键词..."
                />
              </el-form-item>

              <el-form-item label="返回数量">
                <el-input-number
                  v-model="queryForm.top_k"
                  :min="1"
                  :max="10"
                  style="width: 100%"
                />
              </el-form-item>

              <el-form-item>
                <el-button
                  type="primary"
                  style="width: 100%"
                  :loading="querying"
                  @click="queryKnowledge"
                  :disabled="!queryForm.query"
                >
                  <el-icon v-if="!querying"><Search /></el-icon>
                  {{ querying ? '检索中...' : '开始检索' }}
                </el-button>
              </el-form-item>
            </el-form>
          </el-card>
        </el-col>

        <!-- 右侧：文档管理与检索结果 -->
        <el-col :span="16">
          <el-tabs v-model="activeTab" v-if="selectedKB">
            <!-- 文档管理 -->
            <el-tab-pane label="文档管理" name="documents">
              <el-card shadow="hover">
                <template #header>
                  <div class="card-header">
                    <h3>📄 文档管理</h3>
                    <el-button @click="showAddDoc" :icon="Plus" type="primary" size="small">
                      添加文档
                    </el-button>
                  </div>
                </template>

                <div v-if="loadingDocs" class="loading-placeholder">
                  <el-skeleton :rows="5" animated />
                </div>

                <div v-else-if="documents.length === 0" class="empty-state">
                  <el-empty description="暂无文档" :image-size="100">
                    <el-button type="primary" @click="showAddDoc">添加第一个文档</el-button>
                  </el-empty>
                </div>

                <div v-else class="doc-list">
                  <div v-for="doc in documents" :key="doc.id" class="doc-item">
                    <div class="doc-content">
                      <div class="doc-text">{{ truncateText(doc.content, 150) }}</div>
                      <div class="doc-meta">
                        <el-tag v-for="(value, key) in doc.metadata" :key="key" size="small">
                          {{ key }}: {{ value }}
                        </el-tag>
                      </div>
                    </div>
                    <div class="doc-actions">
                      <el-button
                        size="small"
                        type="danger"
                        :icon="Delete"
                        @click="deleteDoc(doc.id)"
                      >
                        删除
                      </el-button>
                    </div>
                  </div>
                </div>
              </el-card>
            </el-tab-pane>

            <!-- 检索结果 -->
            <el-tab-pane label="检索结果" name="results">
              <el-card shadow="hover">
                <template #header>
                  <div class="card-header">
                    <h3>🎯 检索结果</h3>
                    <el-tag v-if="queryResults" type="success" size="small">
                      找到 {{ queryResults.results.length }} 条相关结果
                    </el-tag>
                  </div>
                </template>

                <div v-if="querying" class="loading-placeholder">
                  <el-skeleton :rows="5" animated />
                </div>

                <div v-else-if="!queryResults" class="empty-state">
                  <el-empty description="请在左侧输入查询内容" :image-size="120" />
                </div>

                <div v-else class="result-list">
                  <div v-for="(item, index) in queryResults.results" :key="index" class="result-item">
                    <div class="result-header">
                      <el-tag type="primary" size="small">相似度: {{ (item.score * 100).toFixed(1) }}%</el-tag>
                    </div>
                    <div class="result-content">
                      {{ item.content }}
                    </div>
                    <div class="result-meta">
                      <el-tag v-for="(value, key) in item.metadata" :key="key" size="small">
                        {{ key }}: {{ value }}
                      </el-tag>
                    </div>
                  </div>
                </div>
              </el-card>
            </el-tab-pane>
          </el-tabs>

          <el-empty v-else description="请先选择或创建知识库" :image-size="200" />
        </el-col>
      </el-row>
    </div>

    <!-- 创建知识库对话框 -->
    <el-dialog v-model="createKBVisible" title="创建知识库" width="400px">
      <el-form :model="createForm" label-width="80px">
        <el-form-item label="知识库名">
          <el-input
            v-model="createForm.kb_name"
            placeholder="请输入知识库名称（英文）"
            clearable
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createKBVisible = false">取消</el-button>
        <el-button type="primary" @click="createKB" :disabled="!createForm.kb_name">
          创建
        </el-button>
      </template>
    </el-dialog>

    <!-- 添加文档对话框 -->
    <el-dialog v-model="addDocVisible" title="添加文档" width="600px">
      <el-form :model="addDocForm" label-width="80px">
        <el-form-item label="文档内容">
          <el-input
            v-model="documentsText"
            type="textarea"
            :rows="10"
            placeholder="输入文档内容，每行一个文档..."
          />
          <div class="input-hint">
            已输入 <el-tag size="small">{{ documentInputCount }}</el-tag> 个文档
          </div>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="addDocVisible = false">取消</el-button>
        <el-button
          type="primary"
          @click="addDocuments"
          :disabled="documentInputCount === 0"
          :loading="addingDoc"
        >
          添加
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  FolderOpened,
  Plus,
  Refresh,
  Folder,
  Delete,
  Search
} from '@element-plus/icons-vue'
import {
  createKnowledgeBase,
  listKnowledgeBases,
  deleteKnowledgeBase,
  addDocuments as addDocsAPI,
  deleteDocuments,
  queryKnowledge as queryKnowledgeAPI,
  getDocuments
} from '@/api/knowledge'
import type { KnowledgeBase, Document, RAGQueryResponse } from '@/api/knowledge'

// 状态
const loading = ref(false)
const loadingDocs = ref(false)
const querying = ref(false)
const addingDoc = ref(false)
const knowledgeBases = ref<KnowledgeBase[]>([])
const selectedKB = ref<string>('')
const documents = ref<Document[]>([])
const queryResults = ref<RAGQueryResponse | null>(null)
const activeTab = ref('documents')

// 对话框
const createKBVisible = ref(false)
const addDocVisible = ref(false)

// 表单
const createForm = reactive({
  kb_name: ''
})

const queryForm = reactive({
  query: '',
  top_k: 3
})

const addDocForm = reactive({
  documents: [] as string[]
})

const documentsText = ref('')

// 计算文档数量
const documentInputCount = computed(() => {
  return documentsText.value.split('\n').filter(d => d.trim()).length
})

// 加载知识库列表
const loadKnowledgeBases = async () => {
  loading.value = true
  try {
    const response = await listKnowledgeBases()
    if (response.data.success) {
      knowledgeBases.value = response.data.data
      ElMessage.success('知识库列表已刷新')
    }
  } catch (error: any) {
    ElMessage.error(error.message || '加载知识库列表失败')
  } finally {
    loading.value = false
  }
}

// 选择知识库
const selectKB = async (kbName: string) => {
  selectedKB.value = kbName
  queryResults.value = null
  await loadDocuments()
}

// 加载文档列表
const loadDocuments = async () => {
  if (!selectedKB.value) return

  loadingDocs.value = true
  try {
    const response = await getDocuments(selectedKB.value)
    if (response.data.success) {
      documents.value = response.data.data
    }
  } catch (error: any) {
    ElMessage.error(error.message || '加载文档列表失败')
  } finally {
    loadingDocs.value = false
  }
}

// 显示创建知识库对话框
const showCreateKB = () => {
  createForm.kb_name = ''
  createKBVisible.value = true
}

// 创建知识库
const createKB = async () => {
  if (!createForm.kb_name.trim()) {
    ElMessage.warning('请输入知识库名称')
    return
  }

  try {
    const response = await createKnowledgeBase(createForm.kb_name)
    if (response.data.success) {
      ElMessage.success('知识库创建成功')
      createKBVisible.value = false
      await loadKnowledgeBases()
      selectedKB.value = createForm.kb_name
    }
  } catch (error: any) {
    ElMessage.error(error.message || '创建知识库失败')
  }
}

// 删除知识库
const deleteKB = async (kbName: string) => {
  try {
    await ElMessageBox.confirm(`确定要删除知识库 "${kbName}" 吗？`, '确认删除', {
      type: 'warning'
    })
    const response = await deleteKnowledgeBase(kbName)
    if (response.data.success) {
      ElMessage.success('知识库已删除')
      if (selectedKB.value === kbName) {
        selectedKB.value = ''
        documents.value = []
        queryResults.value = null
      }
      await loadKnowledgeBases()
    }
  } catch (error: any) {
    if (error !== 'cancel') {
      ElMessage.error(error.message || '删除知识库失败')
    }
  }
}

// 显示添加文档对话框
const showAddDoc = () => {
  documentsText.value = ''
  addDocVisible.value = true
}

// 添加文档
const addDocuments = async () => {
  const docs = documentsText.value.split('\n').filter(d => d.trim())
  if (docs.length === 0) {
    ElMessage.warning('请输入文档内容')
    return
  }

  addingDoc.value = true
  try {
    const response = await addDocsAPI({
      kb_name: selectedKB.value,
      documents: docs
    })
    if (response.data.success) {
      ElMessage.success(`成功添加 ${response.data.data.count} 个文档`)
      addDocVisible.value = false
      await loadDocuments()
      await loadKnowledgeBases()
    }
  } catch (error: any) {
    ElMessage.error(error.message || '添加文档失败')
  } finally {
    addingDoc.value = false
  }
}

// 删除文档
const deleteDoc = async (docId: string) => {
  try {
    await ElMessageBox.confirm('确定要删除此文档吗？', '确认删除', {
      type: 'warning'
    })
    const response = await deleteDocuments(selectedKB.value, [docId])
    if (response.data.success) {
      ElMessage.success('文档已删除')
      await loadDocuments()
      await loadKnowledgeBases()
    }
  } catch (error: any) {
    if (error !== 'cancel') {
      ElMessage.error(error.message || '删除文档失败')
    }
  }
}

// 查询知识库
const queryKnowledge = async () => {
  if (!queryForm.query.trim()) {
    ElMessage.warning('请输入查询内容')
    return
  }

  querying.value = true
  queryResults.value = null
  try {
    const response = await queryKnowledgeAPI({
      kb_name: selectedKB.value,
      query: queryForm.query,
      top_k: queryForm.top_k
    })
    if (response.data.success) {
      queryResults.value = response.data.data
      activeTab.value = 'results'
      ElMessage.success('检索完成')
    }
  } catch (error: any) {
    ElMessage.error(error.message || '检索失败')
  } finally {
    querying.value = false
  }
}

// 截断文本
const truncateText = (text: string, maxLength: number) => {
  if (text.length <= maxLength) return text
  return text.substring(0, maxLength) + '...'
}

// 初始化
onMounted(() => {
  loadKnowledgeBases()
})
</script>

<style scoped lang="scss">
.knowledge-base {
  padding: 20px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  min-height: calc(100vh - 60px);

  .page-header {
    margin-bottom: 24px;
    padding: 24px;
    background: rgba(255, 255, 255, 0.95);
    backdrop-filter: blur(10px);
    border-radius: 16px;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);

    .header-content {
      display: flex;
      justify-content: space-between;
      align-items: center;

      .title-section {
        .page-title {
          margin: 0 0 8px 0;
          font-size: 28px;
          font-weight: 600;
          color: #303133;
          display: flex;
          align-items: center;
          gap: 12px;

          .title-icon {
            font-size: 32px;
            color: #67c23a;
          }
        }

        .page-description {
          margin: 0;
          color: #606266;
          font-size: 14px;
        }
      }

      .header-actions {
        display: flex;
        gap: 12px;
      }
    }
  }

  .kb-container {
    .card-header {
      display: flex;
      justify-content: space-between;
      align-items: center;

      h3 {
        margin: 0;
        font-size: 18px;
        font-weight: 600;
      }
    }

    .kb-list-card,
    .query-card {
      .loading-placeholder,
      .empty-state {
        padding: 20px;
      }

      .kb-list {
        max-height: 400px;
        overflow-y: auto;

        .kb-item {
          padding: 12px;
          border: 1px solid #e4e7ed;
          border-radius: 8px;
          margin-bottom: 8px;
          cursor: pointer;
          transition: all 0.3s;
          display: flex;
          justify-content: space-between;
          align-items: center;

          &:hover {
            background: #f5f7fa;
            border-color: #409eff;
          }

          &.active {
            background: #ecf5ff;
            border-color: #409eff;
          }

          .kb-info {
            flex: 1;

            .kb-name {
              font-weight: 600;
              color: #303133;
              display: flex;
              align-items: center;
              gap: 8px;
              margin-bottom: 4px;
            }

            .kb-meta {
              display: flex;
              gap: 8px;
            }
          }

          .kb-actions {
            margin-left: 12px;
          }
        }
      }
    }

    .doc-list,
    .result-list {
      max-height: 600px;
      overflow-y: auto;

      .doc-item,
      .result-item {
        padding: 16px;
        border: 1px solid #e4e7ed;
        border-radius: 8px;
        margin-bottom: 12px;
        background: #fff;

        .doc-content,
        .result-content {
          margin-bottom: 12px;

          .doc-text {
            color: #303133;
            line-height: 1.6;
            margin-bottom: 8px;
          }
        }

        .doc-meta,
        .result-meta {
          display: flex;
          flex-wrap: wrap;
          gap: 8px;
        }

        .doc-actions {
          margin-top: 12px;
          display: flex;
          justify-content: flex-end;
        }

        .result-header {
          margin-bottom: 12px;
        }
      }
    }

    .input-hint {
      margin-top: 8px;
      color: #909399;
      font-size: 12px;
    }
  }
}
</style>
