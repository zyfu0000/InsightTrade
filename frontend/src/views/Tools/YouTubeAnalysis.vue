<template>
  <div class="youtube-analysis">
    <!-- 页面头部 -->
    <div class="page-header">
      <div class="header-content">
        <div class="title-section">
          <h1 class="page-title">
            <el-icon class="title-icon"><VideoPlay /></el-icon>
            YouTube 视频分析
          </h1>
          <p class="page-description">
            使用 AI 智能解读 YouTube 视频内容，提取关键信息和投资洞察
          </p>
        </div>
        <div class="header-actions">
          <el-button @click="showHistory" :icon="Clock" type="primary" plain>
            查看历史
          </el-button>
          <el-button @click="clearCache" :icon="Delete" type="danger" plain>
            清除缓存
          </el-button>
        </div>
      </div>
    </div>

    <!-- 主要内容区 -->
    <div class="analysis-container">
      <el-row :gutter="24">
        <!-- 左侧：输入表单 -->
        <el-col :span="10">
          <el-card class="input-card" shadow="hover">
            <template #header>
              <div class="card-header">
                <h3>📹 视频分析</h3>
                <el-tag type="info" size="small">输入视频链接</el-tag>
              </div>
            </template>

            <el-form :model="analysisForm" class="analysis-form">
              <el-form-item required>
                <template #label>
                  <span style="font-size: 14px; font-weight: 600;">视频链接</span>
                </template>
                <el-input
                  v-model="analysisForm.video_url"
                  type="textarea"
                  :rows="4"
                  placeholder="粘贴 YouTube 视频链接&#10;&#10;支持格式：&#10;• https://www.youtube.com/watch?v=xxxxx&#10;• https://youtu.be/xxxxx"
                  clearable
                />
                <div class="input-hint">
                  <el-icon><InfoFilled /></el-icon>
                  AI 将自动选择最佳模型分析视频，输出中文结果
                </div>
              </el-form-item>

              <el-form-item>
                <el-button
                  type="primary"
                  size="large"
                  style="width: 100%"
                  :loading="analyzing"
                  @click="analyzeVideo"
                  :disabled="!analysisForm.video_url"
                >
                  <el-icon v-if="!analyzing"><Search /></el-icon>
                  {{ analyzing ? '分析中...' : '开始分析' }}
                </el-button>
              </el-form-item>
            </el-form>
          </el-card>
        </el-col>

        <!-- 右侧：分析结果 -->
        <el-col :span="14">
          <el-card class="result-card" shadow="hover">
            <template #header>
              <div class="card-header">
                <h3>📊 分析结果</h3>
                <el-tag v-if="result && result.cached" type="success" size="small">
                  <el-icon><CircleCheck /></el-icon>
                  来自缓存
                </el-tag>
              </div>
            </template>

            <div v-if="analyzing" class="loading-state">
              <el-skeleton :rows="10" animated />
              <div class="loading-text">
                <el-icon class="is-loading"><Loading /></el-icon>
                正在分析视频内容，请稍候...
              </div>
            </div>

            <div v-else-if="result" class="result-content">
              <div class="result-meta">
                <el-descriptions :column="2" border size="small">
                  <el-descriptions-item label="视频 ID">
                    {{ result.video_id }}
                  </el-descriptions-item>
                  <el-descriptions-item label="使用模型">
                    <el-tag type="primary" size="small">{{ result.model_used }}</el-tag>
                  </el-descriptions-item>
                  <el-descriptions-item label="分析时间">
                    {{ formatTime(result.timestamp) }}
                  </el-descriptions-item>
                  <el-descriptions-item label="缓存状态">
                    <el-tag :type="result.cached ? 'success' : 'info'" size="small">
                      {{ result.cached ? '已缓存' : '新分析' }}
                    </el-tag>
                  </el-descriptions-item>
                </el-descriptions>
              </div>

              <el-divider />

              <div class="analysis-text">
                <div class="markdown-body" v-html="renderMarkdown(result.analysis)"></div>
              </div>

              <div class="result-actions">
                <el-button @click="copyResult" :icon="CopyDocument" type="primary" plain>
                  复制结果
                </el-button>
                <el-button @click="downloadResult" :icon="Download" type="success" plain>
                  下载为 Markdown
                </el-button>
              </div>
            </div>

            <el-empty v-else description="请输入视频链接并开始分析" :image-size="160">
              <template #image>
                <el-icon :size="120" color="#909399"><VideoCamera /></el-icon>
              </template>
            </el-empty>
          </el-card>
        </el-col>
      </el-row>
    </div>

    <!-- 历史记录对话框 -->
    <el-dialog v-model="historyVisible" title="分析历史" width="70%" draggable>
      <el-table :data="historyList" stripe style="width: 100%">
        <el-table-column prop="video_id" label="视频 ID" width="150" />
        <el-table-column prop="model_used" label="模型" width="180">
          <template #default="{ row }">
            <el-tag type="primary" size="small">{{ row.model_used }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="timestamp" label="分析时间" width="180">
          <template #default="{ row }">
            {{ formatTime(row.timestamp) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="120">
          <template #default="{ row }">
            <el-button size="small" @click="loadHistory(row)" type="primary" link>
              查看
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  VideoPlay,
  Clock,
  Delete,
  Search,
  InfoFilled,
  CircleCheck,
  Loading,
  CopyDocument,
  Download,
  VideoCamera
} from '@element-plus/icons-vue'
import { analyzeYouTubeVideo, getAnalysisHistory, clearYouTubeCache } from '@/api/youtube'
import type { YouTubeAnalysisResponse } from '@/api/youtube'
import { marked } from 'marked'

// 表单数据
const analysisForm = reactive({
  video_url: ''
})

// 状态
const analyzing = ref(false)
const result = ref<YouTubeAnalysisResponse | null>(null)
const historyVisible = ref(false)
const historyList = ref<YouTubeAnalysisResponse[]>([])

// 分析视频
const analyzeVideo = async () => {
  if (!analysisForm.video_url.trim()) {
    ElMessage.warning('请输入视频链接')
    return
  }

  analyzing.value = true
  result.value = null

  try {
    const response = await analyzeYouTubeVideo(analysisForm)
    if (response.success) {
      result.value = response.data
      ElMessage.success('视频分析完成！')
    } else {
      ElMessage.error(response.message || '分析失败')
    }
  } catch (error: any) {
    ElMessage.error(error.message || '分析失败，请检查视频链接')
  } finally {
    analyzing.value = false
  }
}

// 查看历史
const showHistory = async () => {
  try {
    const response = await getAnalysisHistory()
    if (response.success) {
      historyList.value = response.data
      historyVisible.value = true
    }
  } catch (error: any) {
    ElMessage.error(error.message || '获取历史记录失败')
  }
}

// 加载历史记录
const loadHistory = (item: YouTubeAnalysisResponse) => {
  result.value = item
  analysisForm.video_url = item.video_url
  historyVisible.value = false
  ElMessage.success('已加载历史记录')
}

// 清除缓存
const clearCache = async () => {
  try {
    await ElMessageBox.confirm('确定要清除所有 YouTube 分析缓存吗？', '确认', {
      type: 'warning'
    })
    await clearYouTubeCache()
    ElMessage.success('缓存已清除')
  } catch (error) {
    // 用户取消
  }
}

// 复制结果
const copyResult = () => {
  if (result.value) {
    navigator.clipboard.writeText(result.value.analysis)
    ElMessage.success('已复制到剪贴板')
  }
}

// 下载结果
const downloadResult = () => {
  if (result.value) {
    const blob = new Blob([result.value.analysis], { type: 'text/markdown' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `youtube_analysis_${result.value.video_id}.md`
    a.click()
    URL.revokeObjectURL(url)
    ElMessage.success('下载完成')
  }
}

// 渲染 Markdown
const renderMarkdown = (text: string) => {
  return marked(text)
}

// 格式化时间
const formatTime = (timestamp: string) => {
  return new Date(timestamp).toLocaleString('zh-CN')
}
</script>

<style scoped lang="scss">
.youtube-analysis {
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
            color: #667eea;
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

  .analysis-container {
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

    .input-card,
    .result-card {
      height: calc(100vh - 240px);
      overflow-y: auto;

      .input-hint {
        margin-top: 8px;
        color: #909399;
        font-size: 12px;
        display: flex;
        align-items: center;
        gap: 4px;
      }

      .loading-state {
        .loading-text {
          margin-top: 20px;
          text-align: center;
          color: #909399;
          display: flex;
          align-items: center;
          justify-content: center;
          gap: 8px;
        }
      }

      .result-content {
        .result-meta {
          margin-bottom: 16px;
        }

        .analysis-text {
          padding: 16px;
          background: #f5f7fa;
          border-radius: 8px;
          min-height: 300px;

          .markdown-body {
            line-height: 1.8;
            color: #303133;

            :deep(h1),
            :deep(h2),
            :deep(h3) {
              margin-top: 16px;
              margin-bottom: 12px;
              font-weight: 600;
            }

            :deep(p) {
              margin-bottom: 12px;
            }

            :deep(ul),
            :deep(ol) {
              margin-left: 20px;
              margin-bottom: 12px;
            }

            :deep(code) {
              padding: 2px 6px;
              background: #e7e9ed;
              border-radius: 4px;
              font-family: 'Consolas', monospace;
            }
          }
        }

        .result-actions {
          margin-top: 16px;
          display: flex;
          gap: 12px;
        }
      }
    }
  }
}
</style>
