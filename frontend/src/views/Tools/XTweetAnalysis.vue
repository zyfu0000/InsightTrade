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
          <el-button @click="showAccountConfig" :icon="Setting" type="warning" plain>
            账号配置
          </el-button>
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
                <el-tag :type="accountStatus.configured ? 'success' : 'warning'" size="small">
                  {{ accountStatus.configured ? `@${accountStatus.username}` : '未配置账号' }}
                </el-tag>
              </div>
            </template>

            <el-form :model="analysisForm" class="analysis-form">
              <!-- 分析模式切换 -->
              <el-form-item>
                <template #label>
                  <span style="font-size: 14px; font-weight: 600;">分析模式</span>
                </template>
                <el-radio-group v-model="analysisMode" size="large" style="width: 100%">
                  <el-radio-button value="manual">
                    <el-icon><Edit /></el-icon>
                    手动输入
                  </el-radio-button>
                  <el-radio-button value="search">
                    <el-icon><Search /></el-icon>
                    搜索关键词
                  </el-radio-button>
                  <el-radio-button value="user">
                    <el-icon><User /></el-icon>
                    分析用户
                  </el-radio-button>
                </el-radio-group>
              </el-form-item>

              <!-- 手动输入模式 -->
              <template v-if="analysisMode === 'manual'">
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
                    每行一条推文，支持批量分析
                  </div>
                  <div class="tweet-count">
                    已输入 <el-tag size="small" type="primary">{{ tweetCount }}</el-tag> 条推文
                  </div>
                </el-form-item>
              </template>

              <!-- 搜索关键词模式 -->
              <template v-if="analysisMode === 'search'">
                <el-form-item required>
                  <template #label>
                    <span style="font-size: 14px; font-weight: 600;">搜索关键词</span>
                  </template>
                  <el-input
                    v-model="searchQuery"
                    placeholder="输入搜索关键词，如：AI, $BTC, #Crypto..."
                    size="large"
                    clearable
                  >
                    <template #prefix>
                      <el-icon><Search /></el-icon>
                    </template>
                  </el-input>
                  <div class="input-hint">
                    <el-icon><InfoFilled /></el-icon>
                    将从 X 平台搜索相关推文并进行分析
                  </div>
                </el-form-item>
              </template>

              <!-- 分析用户模式 -->
              <template v-if="analysisMode === 'user'">
                <el-form-item required>
                  <template #label>
                    <span style="font-size: 14px; font-weight: 600;">用户名</span>
                  </template>
                  <el-input
                    v-model="targetUsername"
                    placeholder="输入用户名（不含@符号），如：elonmusk"
                    size="large"
                    clearable
                  >
                    <template #prefix>
                      <span style="color: #909399;">@</span>
                    </template>
                  </el-input>
                  <div class="input-hint">
                    <el-icon><InfoFilled /></el-icon>
                    将获取该用户的最新推文并进行分析
                  </div>
                </el-form-item>
              </template>

              <!-- 推文数量（搜索/用户模式） -->
              <el-form-item v-if="analysisMode !== 'manual'">
                <template #label>
                  <span style="font-size: 14px; font-weight: 600;">推文数量</span>
                </template>
                <el-slider
                  v-model="tweetLimit"
                  :min="5"
                  :max="50"
                  :step="5"
                  show-stops
                  :marks="{ 5: '5', 20: '20', 35: '35', 50: '50' }"
                />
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
                  <el-option label="📈 趋势洞察" value="trends">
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
                  @click="startAnalysis"
                  :disabled="!canAnalyze"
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
                {{ getLoadingText() }}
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
                    <el-tag type="primary" size="small">{{ result.model_used || '系统默认' }}</el-tag>
                  </el-descriptions-item>
                  <el-descriptions-item label="分析时间">
                    {{ formatTime(result.timestamp) }}
                  </el-descriptions-item>
                  <el-descriptions-item v-if="result.query" label="搜索关键词">
                    <el-tag type="warning" size="small">{{ result.query }}</el-tag>
                  </el-descriptions-item>
                  <el-descriptions-item v-if="result.target_user" label="目标用户">
                    <el-tag type="success" size="small">@{{ result.target_user }}</el-tag>
                  </el-descriptions-item>
                </el-descriptions>
              </div>

              <!-- 抓取的推文列表（可折叠） -->
              <el-collapse v-if="result.tweets && result.tweets.length > 0" class="tweets-collapse">
                <el-collapse-item>
                  <template #title>
                    <span class="collapse-title">
                      <el-icon><ChatLineSquare /></el-icon>
                      查看抓取的推文 ({{ result.tweets.length }} 条)
                    </span>
                  </template>
                  <div class="tweets-list">
                    <div v-for="(tweet, index) in result.tweets" :key="tweet.id || index" class="tweet-item">
                      <div class="tweet-header">
                        <span class="tweet-user">@{{ tweet.user?.screen_name || 'unknown' }}</span>
                        <span class="tweet-time">{{ tweet.created_at }}</span>
                      </div>
                      <div class="tweet-text">{{ tweet.text }}</div>
                      <div class="tweet-stats">
                        <span>❤️ {{ tweet.favorite_count || 0 }}</span>
                        <span>🔁 {{ tweet.retweet_count || 0 }}</span>
                        <span>💬 {{ tweet.reply_count || 0 }}</span>
                      </div>
                    </div>
                  </div>
                </el-collapse-item>
              </el-collapse>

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
            <el-tag type="info" size="small">{{ row.model_used || '系统默认' }}</el-tag>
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

    <!-- 账号配置对话框 -->
    <el-dialog v-model="accountConfigVisible" title="X 账号配置" width="500px" draggable>
      <el-alert
        type="warning"
        :closable="false"
        show-icon
        style="margin-bottom: 20px"
      >
        <template #title>
          建议使用专用测试账号，避免使用主账号
        </template>
      </el-alert>
      
      <el-form :model="accountForm" label-width="100px">
        <el-form-item label="用户名">
          <el-input v-model="accountForm.username" placeholder="X 用户名" />
        </el-form-item>
        <el-form-item label="密码">
          <el-input v-model="accountForm.password" type="password" placeholder="X 密码" show-password />
        </el-form-item>
      </el-form>
      
      <div class="account-status" v-if="accountStatus.configured">
        <el-descriptions :column="1" border size="small">
          <el-descriptions-item label="当前账号">
            @{{ accountStatus.username }}
          </el-descriptions-item>
          <el-descriptions-item label="Cookies 状态">
            <el-tag :type="accountStatus.cookies_valid ? 'success' : 'warning'" size="small">
              {{ accountStatus.cookies_valid ? '有效' : '需要重新登录' }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="上次登录" v-if="accountStatus.last_login">
            {{ accountStatus.last_login }}
          </el-descriptions-item>
        </el-descriptions>
      </div>
      
      <template #footer>
        <el-button @click="accountConfigVisible = false">取消</el-button>
        <el-button type="primary" @click="saveAccountConfig" :loading="savingAccount">
          保存配置
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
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
  MagicStick,
  Setting,
  Edit,
  User
} from '@element-plus/icons-vue'
import {
  analyzeXTweets,
  searchXTweets,
  getUserTweets,
  getXAnalysisHistory,
  clearXTweetsCache,
  configureXAccount,
  getXAccountStatus
} from '@/api/xtweets'
import type { XTweetAnalysisResponse, AnalysisType } from '@/api/xtweets'
import { marked } from 'marked'

// 分析模式
const analysisMode = ref<'manual' | 'search' | 'user'>('manual')

// 表单数据
const analysisForm = reactive({
  tweets: [] as string[],
  analysis_type: 'summary' as AnalysisType,
  custom_prompt: ''
})

// 推文文本（手动输入模式）
const tweetsText = ref('')

// 搜索关键词（搜索模式）
const searchQuery = ref('')

// 目标用户名（用户模式）
const targetUsername = ref('')

// 推文数量限制
const tweetLimit = ref(20)

// 计算推文数量
const tweetCount = computed(() => {
  const tweets = tweetsText.value.split('\n').filter(t => t.trim())
  return tweets.length
})

// 是否可以分析
const canAnalyze = computed(() => {
  if (analysisMode.value === 'manual') {
    return tweetCount.value > 0
  } else if (analysisMode.value === 'search') {
    return searchQuery.value.trim().length > 0
  } else if (analysisMode.value === 'user') {
    return targetUsername.value.trim().length > 0
  }
  return false
})

// 状态
const analyzing = ref(false)
const result = ref<XTweetAnalysisResponse | null>(null)
const historyVisible = ref(false)
const historyList = ref<XTweetAnalysisResponse[]>([])

// 账号配置
const accountConfigVisible = ref(false)
const accountForm = reactive({
  username: '',
  password: ''
})
const accountStatus = ref({
  configured: false,
  username: '',
  cookies_valid: false,
  last_login: null as string | null
})
const savingAccount = ref(false)

// 获取加载文本
const getLoadingText = () => {
  if (analysisMode.value === 'search') {
    return `正在搜索 "${searchQuery.value}" 相关推文并分析...`
  } else if (analysisMode.value === 'user') {
    return `正在获取 @${targetUsername.value} 的推文并分析...`
  }
  return '正在分析推文内容，请稍候...'
}

// 加载示例
const loadExample = () => {
  if (analysisMode.value === 'manual') {
    tweetsText.value = `Just announced: Major breakthrough in AI technology! 🚀
The market is responding positively to the latest earnings report.
Investors should watch closely for the next quarter's performance.
Breaking: New regulations may impact tech sector growth.
Analysts predict a bullish trend for semiconductor stocks.`
  } else if (analysisMode.value === 'search') {
    searchQuery.value = '$BTC crypto'
  } else if (analysisMode.value === 'user') {
    targetUsername.value = 'elonmusk'
  }
  ElMessage.success('已加载示例')
}

// 清空输入
const clearInput = () => {
  tweetsText.value = ''
  searchQuery.value = ''
  targetUsername.value = ''
  analysisForm.custom_prompt = ''
}

// 开始分析
const startAnalysis = async () => {
  analyzing.value = true
  result.value = null

  try {
    let response: any

    if (analysisMode.value === 'manual') {
      // 手动输入模式
      const tweets = tweetsText.value.split('\n').filter(t => t.trim())
      if (tweets.length === 0) {
        ElMessage.warning('请输入至少一条推文')
        return
      }
      
      // 转换为推文数据格式
      const tweetsData = tweets.map((text, index) => ({
        id: `manual_${index}`,
        text: text.trim(),
        user: { screen_name: 'manual', name: 'Manual Input' },
        created_at: new Date().toISOString()
      }))
      
      response = await analyzeXTweets({
        tweets_data: tweetsData,
        analysis_type: analysisForm.analysis_type,
        custom_prompt: analysisForm.custom_prompt || undefined
      })
    } else if (analysisMode.value === 'search') {
      // 搜索模式
      if (!searchQuery.value.trim()) {
        ElMessage.warning('请输入搜索关键词')
        return
      }
      
      response = await searchXTweets({
        query: searchQuery.value.trim(),
        limit: tweetLimit.value,
        analysis_type: analysisForm.analysis_type
      })
    } else if (analysisMode.value === 'user') {
      // 用户模式
      if (!targetUsername.value.trim()) {
        ElMessage.warning('请输入用户名')
        return
      }
      
      response = await getUserTweets(targetUsername.value.trim(), {
        limit: tweetLimit.value,
        analysis_type: analysisForm.analysis_type
      })
    }

    if (response?.success) {
      result.value = response.data
      ElMessage.success('推文分析完成！')
    } else {
      ElMessage.error(response?.message || '分析失败')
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
    if (response.success) {
      historyList.value = response.data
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

// 显示账号配置
const showAccountConfig = async () => {
  await fetchAccountStatus()
  accountConfigVisible.value = true
}

// 获取账号状态
const fetchAccountStatus = async () => {
  try {
    const response = await getXAccountStatus()
    if (response.success) {
      accountStatus.value = response.data
      if (response.data.username) {
        accountForm.username = response.data.username
      }
    }
  } catch (error) {
    console.error('获取账号状态失败:', error)
  }
}

// 保存账号配置
const saveAccountConfig = async () => {
  if (!accountForm.username || !accountForm.password) {
    ElMessage.warning('请填写完整的账号信息')
    return
  }
  
  savingAccount.value = true
  try {
    const response = await configureXAccount({
      username: accountForm.username,
      password: accountForm.password
    })
    
    if (response.success) {
      ElMessage.success('账号配置已保存')
      accountConfigVisible.value = false
      await fetchAccountStatus()
    } else {
      ElMessage.error(response.message || '保存失败')
    }
  } catch (error: any) {
    ElMessage.error(error.message || '保存失败')
  } finally {
    savingAccount.value = false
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
  const labels: Record<string, string> = {
    summary: '内容摘要',
    sentiment: '情感分析',
    trends: '趋势洞察',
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

// 组件挂载时获取账号状态
onMounted(() => {
  fetchAccountStatus()
})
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

        .tweets-collapse {
          margin: 16px 0;

          .collapse-title {
            display: flex;
            align-items: center;
            gap: 8px;
            font-weight: 500;
          }

          .tweets-list {
            max-height: 300px;
            overflow-y: auto;

            .tweet-item {
              padding: 12px;
              margin-bottom: 8px;
              background: #f5f7fa;
              border-radius: 8px;
              border-left: 3px solid #1DA1F2;

              .tweet-header {
                display: flex;
                justify-content: space-between;
                margin-bottom: 8px;

                .tweet-user {
                  font-weight: 600;
                  color: #1DA1F2;
                }

                .tweet-time {
                  font-size: 12px;
                  color: #909399;
                }
              }

              .tweet-text {
                color: #303133;
                line-height: 1.6;
                margin-bottom: 8px;
              }

              .tweet-stats {
                display: flex;
                gap: 16px;
                font-size: 12px;
                color: #909399;
              }
            }
          }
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

  .account-status {
    margin-top: 20px;
    padding-top: 20px;
    border-top: 1px solid #e4e7ed;
  }
}
</style>
