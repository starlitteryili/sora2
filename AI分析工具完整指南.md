# 🚀 AI多模态分析工具完整指南

> 支持视频、图片、文档（PDF、Word、Excel、PPT）的智能分析

---

## 📋 目录

1. [功能特性](#功能特性)
2. [环境配置](#环境配置)
3. [工具列表](#工具列表)
4. [使用方法](#使用方法)
5. [在线视频分析说明](#在线视频分析说明)
6. [常见问题](#常见问题)

---

## 🎯 功能特性

### ✅ 已实现功能

- **本地文件分析**（推荐）
  - ✅ 视频分析（.mp4, .avi, .mov, .mkv）
  - ✅ 图片分析（.jpg, .png, .webp, .gif）
  - ✅ PDF文档（完整文本提取 + 图片转换）
  - ✅ Word文档（.docx）
  - ✅ Excel表格（.xlsx, .xls）
  - ✅ PowerPoint演示文稿（.pptx，含图表、表格、备注）
  - ✅ 智能上传策略（自动选择Base64或文件托管）
  - ✅ GUI界面（支持多文件批量上传）

- **在线视频分析**（部分支持）
  - ⚠️ Bilibili（需要绕过反爬虫）
  - ⚠️ 抖音/Douyin（需要登录cookies）
  - ✅ 其他平台（YouTube、Twitter等）

---

## 🔧 环境配置

### 1. 安装依赖

运行以下命令一键安装所有依赖：

```bash
pip install requests openai pillow opencv-python pdfplumber python-pptx python-docx openpyxl pdf2image pywin32 yt-dlp
```

或运行批处理脚本：

```bash
.\安装依赖.bat
```

### 2. 额外依赖

- **Poppler**（PDF转图片）：
  - Windows: 下载 [poppler-windows](https://github.com/oschwartz10612/poppler-windows/releases/)
  - 解压后将 `bin` 目录添加到系统PATH

- **Microsoft Office**（可选，用于.ppt转.pptx）：
  - 如果需要处理旧版.ppt文件，需要安装PowerPoint

---

## 🛠️ 工具列表

### 1. **multimodal_analyzer.py**（主工具，推荐）

**最强大的本地文件分析工具，带GUI界面**

#### 功能：
- 支持所有文件格式
- GUI界面（可视化操作）
- 批量上传分析
- 智能上传策略
- 完整文档内容提取

#### 使用方法：

**方法A：GUI模式（推荐）**
```bash
python multimodal_analyzer.py --gui
```
- 点击"选择文件"按钮
- 选择一个或多个文件
- 输入分析提示词（可选）
- 点击"开始分析"

**方法B：命令行模式**
```bash
# 视频分析
python multimodal_analyzer.py "C:\path\to\video.mp4"

# 图片分析
python multimodal_analyzer.py "C:\path\to\image.jpg" --prompt "描述这张图片"

# PDF分析
python multimodal_analyzer.py "C:\path\to\document.pdf"

# PPT分析
python multimodal_analyzer.py "C:\path\to\presentation.pptx"
```

#### 智能策略：

| 文件类型 | 处理方式 |
|---------|---------|
| 小视频 (<8MB) | Base64直传 |
| 大视频 (>8MB) | 上传到文件托管服务 |
| 图片 (<15MB) | Base64直传 |
| PDF | 文本提取优先，失败则转图片批量分析 |
| Word/Excel | 完整文本提取 |
| PPTX | 提取文本、表格、图表、备注 |
| PPT | 自动转换为PPTX处理 |

---

### 2. **analyze_url_video.py**（在线视频分析）

**分析Bilibili、抖音等平台的在线视频**

#### 功能：
- 流式上传到uguu.se（不占用本地空间）
- 自动获取直接视频链接
- 失败时自动降级为本地下载

#### 使用方法：

```bash
# YouTube视频（推荐）
python analyze_url_video.py https://www.youtube.com/watch?v=xxxxx

# Twitter视频
python analyze_url_video.py https://twitter.com/user/status/xxxxx

# Bilibili（可能被反爬虫拦截）
python analyze_url_video.py https://www.bilibili.com/video/BVxxxxx/

# 抖音（需要登录cookies）
python analyze_url_video.py https://v.douyin.com/xxxxx/
```

#### ⚠️ 限制说明：

| 平台 | 状态 | 说明 |
|-----|------|------|
| YouTube | ✅ 完全支持 | 无需登录 |
| Twitter | ✅ 完全支持 | 无需登录 |
| **Bilibili** | ⚠️ 部分支持 | 反爬虫机制，可能失败 |
| **抖音/Douyin** | ❌ 需要登录 | 需要有效的登录cookies |

---

### 3. **video_downloader.py**（视频下载器）

**单独下载在线视频到本地**

#### 使用方法：

```bash
python video_downloader.py https://www.youtube.com/watch?v=xxxxx
```

下载完成后，可以使用 `multimodal_analyzer.py` 分析本地文件。

---

## 📖 使用方法

### 场景1：分析本地视频

**推荐方式（GUI）：**
```bash
python multimodal_analyzer.py --gui
```

**命令行方式：**
```bash
python multimodal_analyzer.py "D:\videos\my_video.mp4" --prompt "总结视频内容"
```

---

### 场景2：分析本地文档

**PPT完整分析：**
```bash
python multimodal_analyzer.py "C:\docs\presentation.pptx"
```
- 自动提取所有文本、表格、图表、备注
- 一次性完整分析，无需逐页处理

**PDF完整分析：**
```bash
python multimodal_analyzer.py "C:\docs\report.pdf"
```
- 优先提取所有文本
- 文本不足时自动转图片批量分析

**Excel分析：**
```bash
python multimodal_analyzer.py "C:\data\spreadsheet.xlsx"
```
- 提取所有工作表内容
- 保留表格结构

---

### 场景3：分析在线视频

**YouTube视频：**
```bash
python analyze_url_video.py "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
```

**Bilibili视频（可能失败）：**
```bash
python analyze_url_video.py "https://www.bilibili.com/video/BV1xx411c7mD/"
```

**抖音视频（需要cookies）：**
```bash
# 方法1：先下载到本地
python video_downloader.py "https://v.douyin.com/xxxxx/"
# 然后分析本地文件
python multimodal_analyzer.py "下载的文件路径.mp4"

# 方法2：使用浏览器插件下载
# 推荐插件：Video DownloadHelper、IDM等
```

---

### 场景4：批量分析多个文件

**使用GUI（最方便）：**
```bash
python multimodal_analyzer.py --gui
```
- 按住Ctrl/Shift选择多个文件
- 一次性上传分析

---

## ⚠️ 在线视频分析说明

### Bilibili视频

**问题：** 反爬虫机制（HTTP 412错误）

**解决方案：**
1. **使用浏览器插件下载**（推荐）
   - [Bilibili Evolved](https://github.com/the1812/Bilibili-Evolved)
   - [哔哩下载助手](https://github.com/lzghzr/BiliBiliTool)
   
2. **手动提取视频URL**
   - F12打开开发者工具
   - 播放视频，在Network中找到.m4s文件
   - 复制URL，使用下载器下载
   
3. **使用IDM等专业下载工具**

### 抖音/Douyin视频

**问题：** 需要登录cookies

**解决方案：**
1. **使用浏览器插件下载**（推荐）
   - [DownloadHelper](https://www.downloadhelper.net/)
   - [Save From Net](https://en.savefrom.net/)

2. **使用手机APP下载**
   - 点击"保存到相册"
   - 传输到电脑分析

3. **使用第三方工具**
   - [DouYin_TikTok_Download](https://github.com/Johnserf-Seed/TikTokDownload)

### 推荐工作流程

```
在线视频 → 浏览器插件/工具下载 → 本地文件 → multimodal_analyzer.py 分析
```

**优点：**
- ✅ 100%成功率
- ✅ 无需处理cookies/反爬虫
- ✅ 可重复分析
- ✅ 支持离线使用

---

## 🎨 GUI界面功能

运行 `python multimodal_analyzer.py --gui` 后：

### 主界面功能：
- **文件选择区域**：显示已选择的文件列表
- **选择文件按钮**：支持多选（Ctrl/Shift）
- **分析提示词输入框**：自定义分析要求（可选）
- **开始分析按钮**：启动分析流程
- **进度显示区域**：实时显示分析进度和结果

### 支持的操作：
- 拖拽文件到窗口（某些系统）
- 多文件批量选择
- 自定义分析提示
- 实时查看分析结果

---

## 📝 自定义分析提示词示例

### 视频分析：
```
总结视频的核心内容，包括：
1. 视频主题
2. 关键场景
3. 重要人物或对象
4. 核心观点
```

### 文档分析：
```
详细分析这份文档，提取：
1. 文档结构和章节
2. 核心观点和数据
3. 重要图表的含义
4. 总体结论
```

### PPT分析：
```
分析这个演示文稿：
1. 整体主题和目的
2. 每页的核心内容
3. 图表和数据分析
4. 演讲逻辑和结构
5. 关键结论
```

---

## ❓ 常见问题

### Q1: 视频上传失败怎么办？

**A:** 工具会自动尝试以下策略：
1. 小文件(<8MB)：Base64直传
2. 大文件：依次尝试多个文件托管服务
   - catbox.moe
   - uguu.se
   - pixeldrain
   - gofile.io
   - 0x0.st

如果全部失败，请检查网络连接。

---

### Q2: PPT分析不完整？

**A:** 确保：
1. 文件格式为`.pptx`（旧版`.ppt`需要Office转换）
2. 文件未损坏
3. 已安装 `python-pptx`：`pip install python-pptx`

当前工具会提取：
- 所有文本内容
- 表格数据
- 图表标题
- 备注页内容

---

### Q3: PDF只分析了部分内容？

**A:** 工具使用双重策略：
1. 先尝试提取所有文本（超快）
2. 文本不足时转换为图片批量分析（较慢但完整）

如果图片过多，会自动分批处理以提高成功率。

---

### Q4: 在线视频下载失败？

**A:** 根据平台选择：

| 平台 | 推荐方案 |
|-----|---------|
| YouTube | 直接使用工具 ✅ |
| Bilibili | 浏览器插件下载 |
| 抖音 | 手机APP下载 |
| Twitter | 直接使用工具 ✅ |

---

### Q5: Base64上传出现大小限制错误？

**A:** 工具已自动处理：
- 视频 >8MB：自动切换到文件托管
- 图片 >15MB：自动切换到文件托管

无需手动干预。

---

### Q6: 如何处理.ppt旧格式文件？

**A:** 工具会自动尝试转换：
- Windows系统：使用Office COM自动转换为.pptx
- 无Office：建议手动用PowerPoint打开并另存为.pptx

或者：
```bash
# 手动转换
# 1. 打开PowerPoint
# 2. 文件 → 打开 → 选择.ppt文件
# 3. 文件 → 另存为 → 选择.pptx格式
```

---

### Q7: 如何分析超大文件（>100MB）？

**A:** 
- **视频**：工具会自动上传到文件托管服务
- **文档**：
  - PDF：自动批量处理
  - PPT：提取纯文本（极快）
  - 如果超过500MB，建议先压缩或拆分

---

## 🎯 最佳实践

### 1. 本地文件分析（推荐）

```bash
# 使用GUI进行批量分析
python multimodal_analyzer.py --gui
```

**优点：**
- 直观易用
- 支持批量处理
- 100%成功率
- 可重复分析

---

### 2. 在线视频分析

```bash
# 对于YouTube、Twitter
python analyze_url_video.py "视频URL"

# 对于Bilibili、抖音
# 1. 使用浏览器插件下载到本地
# 2. 然后使用本地分析
python multimodal_analyzer.py "本地视频路径.mp4"
```

---

### 3. 大批量文档分析

```bash
# 准备文件列表
# 使用GUI批量选择和分析
python multimodal_analyzer.py --gui
```

---

## 📦 文件说明

| 文件 | 用途 |
|-----|------|
| `multimodal_analyzer.py` | 主工具（本地文件分析，带GUI） |
| `analyze_url_video.py` | 在线视频分析 |
| `video_downloader.py` | 视频下载器 |
| `安装依赖.bat` | 一键安装依赖 |
| `AI分析工具完整指南.md` | 本文档 |

---

## 🔄 更新日志

### v3.0 (当前版本)
- ✅ 完整的PPT/PPTX文本提取
- ✅ PDF批量图片分析
- ✅ 智能上传策略优化
- ✅ GUI界面优化
- ✅ 在线视频流式上传
- ⚠️ Bilibili/抖音需要额外处理

### v2.0
- ✅ GUI界面
- ✅ 多文件格式支持
- ✅ Base64 + 文件托管双模式

### v1.0
- ✅ 基础视频分析功能

---

## 🆘 技术支持

如遇问题，请检查：
1. 是否安装了所有依赖
2. API_KEY是否配置正确
3. 网络连接是否正常
4. 文件格式是否支持

---

## 📌 总结

### 推荐使用方案：

```
┌─────────────────────────────────────────────────┐
│  所有本地文件（视频、图片、文档）               │
│  → multimodal_analyzer.py --gui                │
│  → 最稳定、最强大、最易用 ✅                    │
└─────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────┐
│  YouTube、Twitter在线视频                       │
│  → analyze_url_video.py                        │
│  → 直接流式分析 ✅                              │
└─────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────┐
│  Bilibili、抖音视频                             │
│  → 浏览器插件下载                               │
│  → multimodal_analyzer.py分析                  │
│  → 最稳定可靠 ✅                                │
└─────────────────────────────────────────────────┘
```

---

**🎉 祝使用愉快！**

