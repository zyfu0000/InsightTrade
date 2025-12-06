<template>
  <div class="youtube-browser">
    <!-- 页面头部 -->
    <div class="page-header">
      <div class="header-content">
        <div class="title-section">
          <h1 class="page-title">
            <el-icon class="title-icon"><VideoPlay /></el-icon>
            YouTube 视频浏览
          </h1>
          <p class="page-description">
            浏览订阅频道，观看视频并使用 AI 智能解读内容
          </p>
        </div>
        <div class="header-actions">
          <template v-if="isAuthenticated && userInfo">
            <el-select v-model="reportDaysRange" placeholder="选择天数" style="width: 120px">
              <el-option label="最近1天" :value="1" />
              <el-option label="最近2天" :value="2" />
              <el-option label="最近3天" :value="3" />
            </el-select>
            <el-button @click="generateFinanceReport" :icon="DocumentAdd" type="success" :loading="generatingReport">
              {{ generatingReport ? '生成中...' : '生成解读报告' }}
            </el-button>
            <el-avatar :src="userInfo.thumbnail" :size="32" />
            <span class="user-name">{{ userInfo.title }}</span>
            <el-button @click="handleLogout" :icon="SwitchButton" type="danger" plain size="small">
              解绑账号
            </el-button>
          </template>
          <template v-else>
            <el-button @click="handleConnect" :icon="Link" type="primary" size="large">
              绑定 YouTube 账号
            </el-button>
          </template>
        </div>
      </div>
    </div>

    <!-- 主内容区 -->
    <div v-if="isAuthenticated" class="browser-container">
      <el-row :gutter="16">
        <!-- 左侧：订阅列表 -->
        <el-col :span="5">
          <el-card shadow="hover" class="subscriptions-card">
            <template #header>
              <div class="card-header">
                <h3>📺 我的订阅</h3>
                <el-button @click="refreshSubscriptions" :icon="Refresh" size="small" circle />
              </div>
            </template>

            <div v-loading="loadingSubscriptions" class="subscriptions-list">
              <div
                v-for="sub in subscriptions"
                :key="sub.id"
                class="subscription-item"
                :class="{ active: selectedChannel?.id === sub.id }"
                @click="selectChannel(sub)"
              >
                <el-avatar :src="sub.thumbnail" :size="40" />
                <div class="sub-info">
                  <div class="sub-title">{{ sub.title }}</div>
                  <div class="sub-count">{{ sub.total_item_count }} 视频</div>
                </div>
              </div>

              <el-empty v-if="subscriptions.length === 0 && !loadingSubscriptions" 
                description="暂无订阅频道" 
                :image-size="80" />
            </div>
          </el-card>
        </el-col>

        <!-- 中间：视频列表 -->
        <el-col :span="7">
          <el-card shadow="hover" class="videos-card">
            <template #header>
              <div class="card-header">
                <h3 v-if="selectedChannel">🎬 {{ selectedChannel.title }}</h3>
                <h3 v-else>🎬 频道视频</h3>
              </div>
            </template>

            <div v-loading="loadingVideos" class="videos-list">
              <div
                v-for="video in videos"
                :key="video.video_id"
                class="video-item"
                :class="{ active: selectedVideo?.video_id === video.video_id }"
                @click="selectVideo(video)"
              >
                <img :src="video.thumbnail" class="video-thumbnail" />
                <div class="video-info">
                  <div class="video-title">{{ video.title }}</div>
                  <div class="video-meta">
                    <span><el-icon><View /></el-icon> {{ formatNumber(video.view_count || 0) }}</span>
                    <span>{{ formatDate(video.published_at) }}</span>
                  </div>
                </div>
              </div>

              <el-empty v-if="videos.length === 0 && !loadingVideos" 
                description="请选择左侧频道查看视频" 
                :image-size="100" />
            </div>
          </el-card>
        </el-col>

        <!-- 右侧：视频解读 -->
        <el-col :span="12">
          <el-card shadow="hover" class="analysis-card">
            <template #header>
              <div class="card-header">
                <h3>🤖 AI 视频解读</h3>
                <el-button v-if="selectedVideo" @click="analyzeVideo" :icon="MagicStick" 
                  type="primary" size="small" :loading="analyzing">
                  {{ analyzing ? '解读中...' : '开始解读' }}
                </el-button>
              </div>
            </template>

            <div class="analysis-content">
              <template v-if="selectedVideo">
                <!-- 视频预览 -->
                <div class="video-preview">
                  <img :src="selectedVideo.thumbnail" class="preview-thumbnail" />
                  <div class="preview-info">
                    <h4>{{ selectedVideo.title }}</h4>
                    <p class="preview-channel">{{ selectedVideo.channel_title }}</p>
                  </div>
                </div>

                <!-- 解读结果 -->
                <el-divider />

                <div v-if="analyzing" class="loading-state">
                  <el-skeleton :rows="10" animated />
                  <div class="loading-text">
                    <el-icon class="is-loading"><Loading /></el-icon>
                    正在使用 AI 解读视频内容...
                  </div>
                </div>

                <div v-else-if="analysisResult" class="result-content">
                  <div class="result-header">
                    <el-tag type="success" v-if="analysisResult.cached">
                      <el-icon><CircleCheck /></el-icon> 来自缓存
                    </el-tag>
                    <el-tag type="info" v-else>
                      <el-icon><Star /></el-icon> 新解读
                    </el-tag>
                    <span class="result-model">{{ analysisResult.model_used }}</span>
                  </div>

                  <div class="markdown-body" v-html="renderMarkdown(analysisResult.analysis)"></div>

                  <div class="result-actions">
                    <el-button @click="copyResult" :icon="CopyDocument" type="primary" plain size="small">
                      复制结果
                    </el-button>
                    <el-button @click="downloadResult" :icon="Download" type="success" plain size="small">
                      下载
                    </el-button>
                  </div>
                </div>

                <el-empty v-else description="点击上方按钮开始 AI 解读" :image-size="120">
                  <template #image>
                    <el-icon :size="80" color="#909399"><MagicStick /></el-icon>
                  </template>
                </el-empty>
              </template>

              <el-empty v-else description="请选择左侧视频进行解读" :image-size="120">
                <template #image>
                  <el-icon :size="80" color="#909399"><VideoCamera /></el-icon>
                </template>
              </el-empty>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </div>

    <!-- 未认证状态 -->
    <div v-else class="not-authenticated">
      <el-empty description="请先绑定 YouTube 账号" :image-size="200">
        <template #image>
          <el-icon :size="150" color="#909399"><VideoPlay /></el-icon>
        </template>
        <el-button @click="handleConnect" :icon="Link" type="primary" size="large">
          绑定 YouTube 账号
        </el-button>
      </el-empty>
    </div>

    <!-- 财经报告对话框 -->
    <el-dialog
      v-model="reportDialogVisible"
      title="📊 财经博主视频分析报告"
      width="80%"
      :close-on-click-modal="false"
      draggable
    >
      <div class="report-content">
        <div class="markdown-body" v-html="renderMarkdown(financeReport)"></div>
      </div>
      
      <template #footer>
        <div class="dialog-footer">
          <el-button @click="copyReport" :icon="CopyDocument" type="primary">
            复制报告
          </el-button>
          <el-button @click="downloadReport" :icon="Download" type="success">
            下载报告
          </el-button>
          <el-button @click="reportDialogVisible = false">
            关闭
          </el-button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  VideoPlay,
  Link,
  SwitchButton,
  Refresh,
  View,
  MagicStick,
  Loading,
  CircleCheck,
  Star,
  CopyDocument,
  Download,
  VideoCamera,
  DocumentAdd
} from '@element-plus/icons-vue'
import {
  checkOAuthStatus,
  getOAuthAuthUrl,
  revokeOAuth,
  getSubscriptions,
  getChannelVideos,
  analyzeYouTubeVideo
} from '@/api/youtube'
import type {
  YouTubeUserInfo,
  YouTubeSubscription,
  YouTubeVideo,
  YouTubeAnalysisResponse
} from '@/api/youtube'
import { marked } from 'marked'

// 认证状态
const isAuthenticated = ref(false)
const userInfo = ref<YouTubeUserInfo | null>(null)

// 订阅列表
const subscriptions = ref<YouTubeSubscription[]>([])
const loadingSubscriptions = ref(false)
const selectedChannel = ref<YouTubeSubscription | null>(null)

// 视频列表
const videos = ref<YouTubeVideo[]>([])
const loadingVideos = ref(false)
const selectedVideo = ref<YouTubeVideo | null>(null)

// 解读结果
const analyzing = ref(false)
const analysisResult = ref<YouTubeAnalysisResponse | null>(null)

// 财经报告生成
const generatingReport = ref(false)
const financeReport = ref<string>('')
const reportDialogVisible = ref(false)
const reportDaysRange = ref(1) // 报告日期范围，默认1天

// 初始化
onMounted(async () => {
  await checkAuthStatus()
  
  // 检查 URL 参数中是否有 OAuth 回调的 code
  const urlParams = new URLSearchParams(window.location.search)
  const code = urlParams.get('code')
  if (code) {
    await handleOAuthCallback(code)
    // 清除 URL 参数
    window.history.replaceState({}, document.title, window.location.pathname)
  }
})

// 检查认证状态
const checkAuthStatus = async () => {
  try {
    const response = await checkOAuthStatus()
    if (response.success && response.data.authenticated) {
      isAuthenticated.value = true
      userInfo.value = response.data.user_info || null
      
      // 加载订阅列表
      if (isAuthenticated.value) {
        await loadSubscriptions()
      }
    } else {
      isAuthenticated.value = false
      userInfo.value = null
    }
  } catch (error: any) {
    console.error('检查认证状态失败:', error)
  }
}

// 连接 YouTube 账号
const handleConnect = async () => {
  try {
    const response = await getOAuthAuthUrl()
    if (response.success && response.data.auth_url) {
      // 跳转到 OAuth 授权页面
      window.location.href = response.data.auth_url
    } else {
      ElMessage.error(response.message || '获取授权链接失败')
    }
  } catch (error: any) {
    ElMessage.error('连接失败: ' + (error.message || '未知错误'))
  }
}

// 处理 OAuth 回调
const handleOAuthCallback = async (code: string) => {
  try {
    const { handleOAuthCallback } = await import('@/api/youtube')
    const response = await handleOAuthCallback(code)
    
    if (response.success) {
      ElMessage.success('YouTube 账号绑定成功！')
      await checkAuthStatus()
    } else {
      ElMessage.error(response.message || '绑定失败')
    }
  } catch (error: any) {
    ElMessage.error('绑定失败: ' + (error.message || '未知错误'))
  }
}

// 解绑账号
const handleLogout = async () => {
  try {
    await ElMessageBox.confirm('确定要解绑 YouTube 账号吗？', '确认', {
      type: 'warning'
    })
    
    const response = await revokeOAuth()
    if (response.success) {
      isAuthenticated.value = false
      userInfo.value = null
      subscriptions.value = []
      videos.value = []
      selectedChannel.value = null
      selectedVideo.value = null
      analysisResult.value = null
      
      ElMessage.success('账号已解绑')
    } else {
      ElMessage.error(response.message || '解绑失败')
    }
  } catch (error: any) {
    if (error !== 'cancel') {
      ElMessage.error('解绑失败: ' + (error.message || '未知错误'))
    }
  }
}

// 加载订阅列表
const loadSubscriptions = async () => {
  loadingSubscriptions.value = true
  try {
    const response = await getSubscriptions(50)
    if (response.success) {
      subscriptions.value = response.data || []
    } else {
      ElMessage.error(response.message || '加载订阅列表失败')
    }
  } catch (error: any) {
    ElMessage.error('加载订阅列表失败: ' + (error.message || '未知错误'))
  } finally {
    loadingSubscriptions.value = false
  }
}

// 刷新订阅列表
const refreshSubscriptions = async () => {
  await loadSubscriptions()
  ElMessage.success('订阅列表已刷新')
}

// 选择频道
const selectChannel = async (channel: YouTubeSubscription) => {
  selectedChannel.value = channel
  selectedVideo.value = null
  analysisResult.value = null
  
  // 加载频道视频
  loadingVideos.value = true
  try {
    const response = await getChannelVideos(channel.id, 20)
    if (response.success) {
      videos.value = response.data || []
    } else {
      ElMessage.error(response.message || '加载视频列表失败')
    }
  } catch (error: any) {
    ElMessage.error('加载视频列表失败: ' + (error.message || '未知错误'))
  } finally {
    loadingVideos.value = false
  }
}

// 选择视频
const selectVideo = (video: YouTubeVideo) => {
  selectedVideo.value = video
  analysisResult.value = null
}

// 解读视频
const analyzeVideo = async () => {
  if (!selectedVideo.value) {
    ElMessage.warning('请先选择视频')
    return
  }

  analyzing.value = true
  analysisResult.value = null

  try {
    const response = await analyzeYouTubeVideo({
      video_url: selectedVideo.value.url
    })

    if (response.success) {
      analysisResult.value = response.data
      ElMessage.success('视频解读完成！')
    } else {
      ElMessage.error(response.message || '解读失败')
    }
  } catch (error: any) {
    ElMessage.error('解读失败: ' + (error.message || '未知错误'))
  } finally {
    analyzing.value = false
  }
}

// 渲染 Markdown
const renderMarkdown = (text: string) => {
  return marked(text)
}

// 复制结果
const copyResult = () => {
  if (analysisResult.value) {
    navigator.clipboard.writeText(analysisResult.value.analysis)
    ElMessage.success('已复制到剪贴板')
  }
}

// 下载结果
const downloadResult = () => {
  if (analysisResult.value && selectedVideo.value) {
    const content = `# ${selectedVideo.value.title}\n\n${analysisResult.value.analysis}`
    const blob = new Blob([content], { type: 'text/markdown' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `${selectedVideo.value.title}-解读.md`
    a.click()
    URL.revokeObjectURL(url)
  }
}

// 格式化数字
const formatNumber = (num: number) => {
  if (num >= 1000000) {
    return (num / 1000000).toFixed(1) + 'M'
  } else if (num >= 1000) {
    return (num / 1000).toFixed(1) + 'K'
  }
  return num.toString()
}

// 格式化日期
const formatDate = (dateStr: string) => {
  const date = new Date(dateStr)
  const now = new Date()
  const diff = now.getTime() - date.getTime()
  const days = Math.floor(diff / (1000 * 60 * 60 * 24))
  
  if (days === 0) return '今天'
  if (days === 1) return '昨天'
  if (days < 7) return `${days}天前`
  if (days < 30) return `${Math.floor(days / 7)}周前`
  if (days < 365) return `${Math.floor(days / 30)}个月前`
  return `${Math.floor(days / 365)}年前`
}

// 判断是否为财经相关频道
const isFinanceChannel = (channel: YouTubeSubscription): boolean => {
  const financeKeywords = [
    '财经', '金融', '投资', '股票', '基金', '理财', '经济', '商业',
    'finance', 'investment', 'stock', 'market', 'trading', 'economy',
    'money', 'wealth', 'business', 'crypto', '加密', '币'
  ]
  
  const channelText = (channel.title + ' ' + channel.description).toLowerCase()
  return financeKeywords.some(keyword => channelText.includes(keyword.toLowerCase()))
}

// 判断视频是否在最近N天内发布
const isRecentVideo = (video: YouTubeVideo): boolean => {
  const videoDate = new Date(video.published_at)
  const now = new Date()
  const diffDays = Math.floor((now.getTime() - videoDate.getTime()) / (1000 * 60 * 60 * 24))
  return diffDays <= reportDaysRange.value
}

// 生成财经报告
const generateFinanceReport = async () => {
  if (!isAuthenticated.value || subscriptions.value.length === 0) {
    ElMessage.warning('请先绑定账号并加载订阅列表')
    return
  }

  generatingReport.value = true
  financeReport.value = ''

  try {
    ElMessage.info('开始生成解读报告，请稍候...')

    // 1. 过滤财经博主（测试模式：只用前2个）
    const financeChannels = subscriptions.value.filter(isFinanceChannel).slice(0, 10)
    
    if (financeChannels.length === 0) {
      ElMessage.warning('未找到财经相关的订阅频道')
      generatingReport.value = false
      return
    }

    ElMessage.success(`找到 ${financeChannels.length} 个财经频道，开始分析视频...`)

    // 2. 存储所有需要分析的视频和解读结果
    interface VideoAnalysis {
      channel: YouTubeSubscription
      video: YouTubeVideo
      analysis: YouTubeAnalysisResponse
    }
    const allAnalyses: VideoAnalysis[] = []

    // 3. 遍历每个财经频道
    for (const channel of financeChannels) {
      try {
        // 获取频道视频
        const videosResponse = await getChannelVideos(channel.id, 20)
        if (!videosResponse.success || !videosResponse.data) {
          console.warn(`获取频道 ${channel.title} 的视频失败`)
          continue
        }

        // 过滤最近N天的视频
        const recentVideos = videosResponse.data.filter(video => isRecentVideo(video))
        
        if (recentVideos.length === 0) {
          console.log(`频道 ${channel.title} 最近${reportDaysRange.value}天无新视频`)
          continue
        }

        ElMessage.info(`正在分析 ${channel.title} 的 ${recentVideos.length} 个视频...`)

        // 分析每个视频
        for (const video of recentVideos) {
          try {
            const analysisResponse = await analyzeYouTubeVideo({
              video_url: video.url
            })

            if (analysisResponse.success && analysisResponse.data) {
              allAnalyses.push({
                channel,
                video,
                analysis: analysisResponse.data
              })
              
              // 添加延迟，避免请求过快
              await new Promise(resolve => setTimeout(resolve, 1000))
            }
          } catch (error) {
            console.error(`分析视频 ${video.title} 失败:`, error)
          }
        }
      } catch (error) {
        console.error(`处理频道 ${channel.title} 失败:`, error)
      }
    }

    if (allAnalyses.length === 0) {
      ElMessage.warning('未找到可分析的视频')
      generatingReport.value = false
      return
    }

    // 4. 生成报告
    const report = generateReportContent(allAnalyses, financeChannels.length)
    financeReport.value = report
    reportDialogVisible.value = true

    ElMessage.success(`解读报告生成完成！共分析 ${allAnalyses.length} 个视频`)
  } catch (error: any) {
    console.error('生成解读报告失败:', error)
    ElMessage.error('生成报告失败: ' + (error.message || '未知错误'))
  } finally {
    generatingReport.value = false
  }
}

// 生成报告内容
const generateReportContent = (analyses: any[], totalChannels: number): string => {
  const now = new Date()
  const reportDate = now.toLocaleString('zh-CN', { 
    year: 'numeric', 
    month: '2-digit', 
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })

  let report = `# 📊 财经博主视频分析报告\n\n`
  report += `**生成时间**: ${reportDate}\n\n`
  report += `**分析范围**: 最近 ${reportDaysRange.value} 天视频\n\n`
  report += `**财经频道数**: ${totalChannels} 个\n\n`
  report += `**分析视频数**: ${analyses.length} 个\n\n`
  report += `---\n\n`

  // 一、总体结论
  report += `## 📈 一、总体结论\n\n`
  
  // 按频道分组统计
  const channelGroups = new Map<string, any[]>()
  analyses.forEach(item => {
    const channelId = item.channel.id
    if (!channelGroups.has(channelId)) {
      channelGroups.set(channelId, [])
    }
    channelGroups.get(channelId)!.push(item)
  })

  // 生成总体摘要
  report += `### 核心观点汇总\n\n`
  
  const summaryPoints: string[] = []
  analyses.forEach((item, index) => {
    // 提取视频标题和关键信息
    const title = item.video.title
    const channel = item.channel.title
    
    // 尝试从分析中提取关键句（取前100字作为摘要）
    const analysisText = item.analysis.analysis
    const firstParagraph = analysisText.split('\n\n')[0] || analysisText.substring(0, 150)
    
    summaryPoints.push(`${index + 1}. **${channel}** - ${title}\n   - ${firstParagraph.substring(0, 100)}${firstParagraph.length > 100 ? '...' : ''}`)
  })
  
  report += summaryPoints.join('\n\n') + '\n\n'

  // 二、频道详细分析
  report += `---\n\n## 📺 二、分频道详细分析\n\n`

  channelGroups.forEach((items) => {
    const channel = items[0].channel
    report += `### ${channel.title}\n\n`
    report += `**频道简介**: ${channel.description || '暂无简介'}\n\n`
    report += `**本次分析视频数**: ${items.length} 个\n\n`

    items.forEach((item, index) => {
      const video = item.video
      const analysis = item.analysis

      report += `#### ${index + 1}. ${video.title}\n\n`
      report += `- **发布时间**: ${formatDate(video.published_at)}\n`
      report += `- **分析状态**: ${analysis.cached ? '来自缓存' : '新分析'}\n\n`
      report += `**详细解读**:\n\n${analysis.analysis}\n\n`
      report += `---\n\n`
    })
  })

  // 三、报告说明
  report += `## 📝 三、报告说明\n\n`
  report += `- 本报告由 AI 自动生成，仅供参考\n`
  report += `- 分析内容基于 YouTube 视频，使用 Gemini AI 模型进行解读\n`
  report += `- 包含最近${reportDaysRange.value}天发布的所有财经视频\n`
  report += `- 建议结合多方信息综合判断，谨慎决策\n`
  report += `- 报告生成时间: ${reportDate}\n`

  return report
}

// 复制报告
const copyReport = () => {
  if (financeReport.value) {
    navigator.clipboard.writeText(financeReport.value)
    ElMessage.success('报告已复制到剪贴板')
  }
}

// 下载报告
const downloadReport = () => {
  if (financeReport.value) {
    const now = new Date()
    const filename = `财经报告_${now.getFullYear()}${String(now.getMonth() + 1).padStart(2, '0')}${String(now.getDate()).padStart(2, '0')}.md`
    
    const blob = new Blob([financeReport.value], { type: 'text/markdown' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = filename
    a.click()
    URL.revokeObjectURL(url)
    
    ElMessage.success('报告已下载')
  }
}
</script>

<style scoped lang="scss">
.youtube-browser {
  padding: 20px;
  min-height: 100vh;
  background: #f5f7fa;
}

.page-header {
  background: white;
  padding: 24px;
  border-radius: 8px;
  margin-bottom: 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);

  .header-content {
    display: flex;
    justify-content: space-between;
    align-items: center;

    .title-section {
      .page-title {
        font-size: 28px;
        font-weight: 600;
        color: #303133;
        margin: 0 0 8px 0;
        display: flex;
        align-items: center;
        gap: 12px;

        .title-icon {
          font-size: 32px;
          color: #409eff;
        }
      }

      .page-description {
        color: #909399;
        margin: 0;
      }
    }

    .header-actions {
      display: flex;
      align-items: center;
      gap: 12px;

      .user-name {
        font-weight: 500;
        color: #303133;
      }
    }
  }
}

.browser-container {
  .subscriptions-card,
  .videos-card,
  .analysis-card {
    height: calc(100vh - 180px);
    
    :deep(.el-card__body) {
      height: calc(100% - 60px);
      padding: 0;
      overflow: hidden;
    }
  }

  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;

    h3 {
      margin: 0;
      font-size: 16px;
      font-weight: 600;
    }
  }

  .subscriptions-list {
    height: 100%;
    overflow-y: auto;
    padding: 12px;

    .subscription-item {
      display: flex;
      align-items: center;
      gap: 12px;
      padding: 12px;
      border-radius: 8px;
      cursor: pointer;
      transition: all 0.3s;
      margin-bottom: 8px;

      &:hover {
        background: #f5f7fa;
      }

      &.active {
        background: #ecf5ff;
        border: 1px solid #409eff;
      }

      .sub-info {
        flex: 1;
        min-width: 0;

        .sub-title {
          font-weight: 500;
          color: #303133;
          white-space: nowrap;
          overflow: hidden;
          text-overflow: ellipsis;
        }

        .sub-count {
          font-size: 12px;
          color: #909399;
          margin-top: 4px;
        }
      }
    }
  }

  .videos-list {
    height: 100%;
    overflow-y: auto;
    padding: 12px;

    .video-item {
      display: flex;
      gap: 12px;
      padding: 12px;
      border-radius: 8px;
      cursor: pointer;
      transition: all 0.3s;
      margin-bottom: 12px;

      &:hover {
        background: #f5f7fa;
      }

      &.active {
        background: #ecf5ff;
        border: 1px solid #409eff;
      }

      .video-thumbnail {
        width: 120px;
        height: 68px;
        object-fit: cover;
        border-radius: 4px;
      }

      .video-info {
        flex: 1;
        min-width: 0;

        .video-title {
          font-weight: 500;
          color: #303133;
          margin-bottom: 8px;
          display: -webkit-box;
          -webkit-line-clamp: 2;
          -webkit-box-orient: vertical;
          overflow: hidden;
        }

        .video-meta {
          font-size: 12px;
          color: #909399;
          display: flex;
          gap: 12px;

          span {
            display: flex;
            align-items: center;
            gap: 4px;
          }
        }
      }
    }
  }

  .analysis-content {
    height: 100%;
    overflow-y: auto;
    padding: 16px;

    .video-preview {
      display: flex;
      gap: 12px;

      .preview-thumbnail {
        width: 160px;
        height: 90px;
        object-fit: cover;
        border-radius: 4px;
      }

      .preview-info {
        flex: 1;

        h4 {
          margin: 0 0 8px 0;
          font-size: 14px;
          font-weight: 600;
        }

        .preview-channel {
          color: #909399;
          font-size: 12px;
          margin: 0;
        }
      }
    }

    .loading-state {
      .loading-text {
        text-align: center;
        margin-top: 20px;
        color: #909399;
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 8px;
      }
    }

    .result-content {
      .result-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 16px;

        .result-model {
          font-size: 12px;
          color: #909399;
        }
      }

      .markdown-body {
        margin-bottom: 16px;
      }

      .result-actions {
        display: flex;
        gap: 8px;
        justify-content: flex-end;
      }
    }
  }
}

.not-authenticated {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: calc(100vh - 200px);
}

// 财经报告对话框样式
.report-content {
  max-height: 70vh;
  overflow-y: auto;
  padding: 20px;
  background: #f9fafb;
  border-radius: 8px;

  .markdown-body {
    background: white;
    padding: 24px;
    border-radius: 8px;
    line-height: 1.8;

    h1 {
      color: #303133;
      border-bottom: 2px solid #409eff;
      padding-bottom: 10px;
      margin-bottom: 20px;
    }

    h2 {
      color: #409eff;
      margin-top: 30px;
      margin-bottom: 15px;
    }

    h3 {
      color: #606266;
      margin-top: 20px;
      margin-bottom: 10px;
    }

    h4 {
      color: #909399;
      margin-top: 15px;
      margin-bottom: 10px;
    }

    ul, ol {
      padding-left: 25px;
      margin: 10px 0;
    }

    li {
      margin: 5px 0;
    }

    code {
      background: #f5f7fa;
      padding: 2px 6px;
      border-radius: 3px;
      color: #e83e8c;
      font-family: 'Courier New', monospace;
    }

    pre {
      background: #f5f7fa;
      padding: 15px;
      border-radius: 5px;
      overflow-x: auto;
      margin: 15px 0;
    }

    blockquote {
      border-left: 4px solid #409eff;
      padding-left: 15px;
      margin: 15px 0;
      color: #606266;
      background: #f5f7fa;
      padding: 10px 15px;
      border-radius: 0 5px 5px 0;
    }

    hr {
      border: none;
      border-top: 1px solid #dcdfe6;
      margin: 20px 0;
    }

    strong {
      color: #303133;
      font-weight: 600;
    }

    a {
      color: #409eff;
      text-decoration: none;

      &:hover {
        text-decoration: underline;
      }
    }
  }
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}
</style>
