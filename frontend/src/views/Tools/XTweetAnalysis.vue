<template>
  <div class="xtweet-analysis">
    <!-- 页面头部 -->
    <div class="page-header">
      <div class="header-content">
        <div class="title-section">
          <h1 class="page-title">
            <el-icon class="title-icon"><ChatDotSquare /></el-icon>
            X/Twitter 推文分析
          </h1>
          <p class="page-description">
            AI 驱动的推文智能分析，洞察市场情绪与趋势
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
                <h3>🐦 推文分析</h3>
                <el-tag type="info" size="small">批量分析</el-tag>
              </div>
            </template>

            <el-form :model="analysisForm" class="analysis-form">
              <el-form-item required>
                <template #label>
                  <span style="font-size: 14px; font-weight: 600;">推文内容</span>
                </template>
                <el-input
                  v-model="tweetsText"
                  type="textarea"
                  :rows="8"
                  placeholder="输入多条推文，每行一条：&#10;&#10;推文1的内容...&#10;推文2的内容...&#10;推文3的内容..."
                  clearable
                />
                <div class="input-hint">
                  <el-icon><InfoFilled /></el-icon>
                  每行一条推文，支持批量分析。AI 将自动选择最佳模型
                </div>
                <div class="tweet-count">
                  已输入 <el-tag size="small" type="primary">{{ tweetCount }}</el-tag> 条推文
                </div>
              </el-form-item>

              <el-form-item>
                <template #label>
                  <span style="font-size: 14px; font-weight: 600;">分析类型</span>
                </template>
                <el-select
                  v-model="analysisForm.analysis_type"
                  placeholder="选择分析类型"
                  style="width: 100%"
                  size="large"
                >
                  <el-option label="📝 内容摘要" value="summary">
                    <div class="option-item">
                      <span>📝 内容摘要</span>
                      <span class="option-desc">提取关键信息</span>
                    </div>
                  </el-option>
                  <el-option label="😊 情感分析" value="sentiment">
                    <div class="option-item">
                      <span>😊 情感分析</span>
                      <span class="option-desc">分析市场情绪</span>
                    </div>
                  </el-option>
                  <el-option label="📈 趋势洞察" value="trend">
                    <div class="option-item">
                      <span>📈 趋势洞察</span>
                      <span class="option-desc">发现热点趋势</span>
                    </div>
                  </el-option>
                </el-select>
              </el-form-item>

              <el-form-item>
                <template #label>
                  <span style="font-size: 14px; font-weight: 600;">自定义提示 <span style="font-weight: normal; color: #909399;">(可选)</span></span>
                </template>
                <el-input
                  v-model="analysisForm.custom_prompt"
                  type="textarea"
                  :rows="3"
                  placeholder="可选：输入自定义分析提示词"
                  clearable
                />
              </el-form-item>

              <el-form-item>
                <el-button
                  type="primary"
                  size="large"
                  style="width: 100%"
                  :loading="analyzing"
                  @click="analyzeTweets"
                  :disabled="tweetCount === 0"
                >
                  <el-icon v-if="!analyzing"><Search /></el-icon>
                  {{ analyzing ? '分析中...' : '开始分析' }}
                </el-button>
              </el-form-item>
            </el-form>

            <!-- 快速操作 -->
            <div class="quick-actions">
              <el-button size="small" @click="loadExample" :icon="MagicStick">
                加载示例
              </el-button>
              <el-button size="small" @click="clearInput" :icon="Delete">
                清空输入
              </el-button>
            </div>
          </el-card>
        </el-col>

        <!-- 右侧：分析结果 -->
        <el-col :span="14">
          <el-card class="result-card" shadow="hover">
            <template #header>
              <div class="card-header">
                <h3>📊 分析结果</h3>
                <div class="header-tags">
                  <el-tag v-if="result && result.cached" type="success" size="small">
                    <el-icon><CircleCheck /></el-icon>
                    来自缓存
                  </el-tag>
                  <el-tag v-if="result" type="info" size="small">
                    {{ getAnalysisTypeLabel(result.analysis_type) }}
                  </el-tag>
                </div>
              </div>
            </template>

            <div v-if="analyzing" class="loading-state">
              <el-skeleton :rows="10" animated />
              <div class="loading-text">
                <el-icon class="is-loading"><Loading /></el-icon>
                正在分析推文内容，请稍候...
              </div>
            </div>

            <div v-else-if="result" class="result-content">
              <div class="result-meta">
                <el-descriptions :column="2" border size="small">
                  <el-descriptions-item label="分析类型">
                    <el-tag type="primary" size="small">
                      {{ getAnalysisTypeLabel(result.analysis_type) }}
                    </el-tag>
                  </el-descriptions-item>
                  <el-descriptions-item label="推文数量">
                    <el-tag size="small">{{ result.tweet_count }} 条</el-tag>
                  </el-descriptions-item>
                  <el-descriptions-item label="使用模型">
                    <el-tag type="primary" size="small">{{ result.model_used }}</el-tag>
                  </el-descriptions-item>
                  <el-descriptions-item label="分析时间">
                    {{ formatTime(result.timestamp) }}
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
                  下载报告
                </el-button>
                <el-button @click="shareResult" :icon="Share" type="info" plain>
                  分享
                </el-button>
              </div>
            </div>

            <el-empty v-else description="请输入推文内容并开始分析" :image-size="160">
              <template #image>
                <el-icon :size="120" color="#909399"><ChatLineSquare /></el-icon>
              </template>
            </el-empty>
          </el-card>
        </el-col>
      </el-row>
    </div>

    <!-- 历史记录对话框 -->
    <el-dialog v-model="historyVisible" title="分析历史" width="70%" draggable>
      <el-table :data="historyList" stripe style="width: 100%">
        <el-table-column prop="analysis_type" label="分析类型" width="120">
          <template #default="{ row }">
            <el-tag type="primary" size="small">
              {{ getAnalysisTypeLabel(row.analysis_type) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="tweet_count" label="推文数" width="100">
          <template #default="{ row }">
            <el-tag size="small">{{ row.tweet_count }} 条</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="model_used" label="模型" width="180">
          <template #default="{ row }">
            <el-tag type="info" size="small">{{ row.model_used }}</el-tag>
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
import { ref, reactive, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  ChatDotSquare,
  Clock,
  Delete,
  Search,
  InfoFilled,
  CircleCheck,
  Loading,
  CopyDocument,
  Download,
  Share,
  ChatLineSquare,
  MagicStick
} from '@element-plus/icons-vue'
import { analyzeXTweets, getXAnalysisHistory, clearXTweetsCache } from '@/api/xtweets'
import type { XTweetAnalysisResponse, AnalysisType } from '@/api/xtweets'
import { marked } from 'marked'

// 表单数据
const analysisForm = reactive({
  tweets: [] as string[],
  analysis_type: 'summary' as AnalysisType,
  custom_prompt: ''
})

// 推文文本
const tweetsText = ref('')

// 计算推文数量
const tweetCount = computed(() => {
  const tweets = tweetsText.value.split('\n').filter(t => t.trim())
  return tweets.length
})

// 状态
const analyzing = ref(false)
const result = ref<XTweetAnalysisResponse | null>(null)
const historyVisible = ref(false)
const historyList = ref<XTweetAnalysisResponse[]>([])

// 加载示例
const loadExample = () => {
  tweetsText.value = `Just announced: Major breakthrough in AI technology! 🚀
The market is responding positively to the latest earnings report.
Investors should watch closely for the next quarter's performance.
Breaking: New regulations may impact tech sector growth.
Analysts predict a bullish trend for semiconductor stocks.`
  ElMessage.success('已加载示例推文')
}

// 清空输入
const clearInput = () => {
  tweetsText.value = ''
  analysisForm.custom_prompt = ''
}

// 分析推文
const analyzeTweets = async () => {
  const tweets = tweetsText.value.split('\n').filter(t => t.trim())
  if (tweets.length === 0) {
    ElMessage.warning('请输入至少一条推文')
    return
  }

  analyzing.value = true
  result.value = null
  analysisForm.tweets = tweets

  try {
    const response = await analyzeXTweets(analysisForm)
    if (response.data.success) {
      result.value = response.data.data
      ElMessage.success('推文分析完成！')
    } else {
      ElMessage.error(response.data.message || '分析失败')
    }
  } catch (error: any) {
    ElMessage.error(error.message || '分析失败，请重试')
  } finally {
    analyzing.value = false
  }
}

// 查看历史
const showHistory = async () => {
  try {
    const response = await getXAnalysisHistory()
    if (response.data.success) {
      historyList.value = response.data.data
      historyVisible.value = true
    }
  } catch (error: any) {
    ElMessage.error(error.message || '获取历史记录失败')
  }
}

// 加载历史记录
const loadHistory = (item: XTweetAnalysisResponse) => {
  result.value = item
  analysisForm.analysis_type = item.analysis_type
  historyVisible.value = false
  ElMessage.success('已加载历史记录')
}

// 清除缓存
const clearCache = async () => {
  try {
    await ElMessageBox.confirm('确定要清除所有 X 推文分析缓存吗？', '确认', {
      type: 'warning'
    })
    await clearXTweetsCache()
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
    const content = `# X/Twitter 推文分析报告\n\n**分析类型**: ${getAnalysisTypeLabel(
      result.value.analysis_type
    )}\n**推文数量**: ${result.value.tweet_count}\n**分析时间**: ${formatTime(
      result.value.timestamp
    )}\n\n---\n\n${result.value.analysis}`

    const blob = new Blob([content], { type: 'text/markdown' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `x_tweet_analysis_${Date.now()}.md`
    a.click()
    URL.revokeObjectURL(url)
    ElMessage.success('下载完成')
  }
}

// 分享结果
const shareResult = () => {
  ElMessage.info('分享功能开发中...')
}

// 获取分析类型标签
const getAnalysisTypeLabel = (type: AnalysisType) => {
  const labels: Record<AnalysisType, string> = {
    summary: '内容摘要',
    sentiment: '情感分析',
    trend: '趋势洞察'
  }
  return labels[type] || type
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
.xtweet-analysis {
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
            color: #1DA1F2;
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

      .header-tags {
        display: flex;
        gap: 8px;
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

      .tweet-count {
        margin-top: 8px;
        color: #606266;
        font-size: 13px;
      }

      .option-item {
        display: flex;
        justify-content: space-between;
        width: 100%;

        .option-desc {
          color: #909399;
          font-size: 12px;
        }
      }

      .quick-actions {
        margin-top: 16px;
        padding-top: 16px;
        border-top: 1px solid #e4e7ed;
        display: flex;
        gap: 8px;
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

            :deep(strong) {
              color: #409eff;
              font-weight: 600;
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
