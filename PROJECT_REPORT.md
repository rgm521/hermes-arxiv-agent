# 基于 Hermes Agent 的学术文献智能监控与推送系统

## 一、项目背景与意义

### 1.1 研究背景

随着大语言模型（LLM）领域的快速发展，arXiv 每天涌现大量相关论文。以 LLM 量化方向为例，日均新增论文可达数十篇。研究人员面临以下痛点：

- **信息过载**：arXiv 论文数量庞大，人工筛选耗时费力，容易遗漏重要工作
- **语言障碍**：英文摘要阅读门槛高，快速把握论文核心内容效率低
- **信息分散**：论文信息散落在 arXiv 网站、邮件通知、社交媒体等不同渠道，缺乏统一入口
- **重复劳动**：每天手动搜索、下载、整理论文，流程机械但不可或缺

### 1.2 项目意义

本系统旨在解决上述痛点，实现：

- **自动化闭环**：从论文检索到信息推送到本地归档，全流程无需人工干预
- **AI 增强理解**：利用大语言模型自动提取作者单位、生成中文摘要，降低阅读门槛
- **即时触达**：通过飞书群聊推送日报，研究人员第一时间获取最新进展
- **结构化沉淀**：所有论文元数据持久化存储，支持后续检索、分析和回溯

### 1.3 项目目标

| 目标 | 说明 |
|------|------|
| 全自动运行 | 每天定时执行，无需人工触发 |
| 信息补全 | LLM 自动提取单位、生成中文摘要 |
| 即时推送 | 飞书群聊日报，零延迟获取 |
| 本地归档 | Excel + PDF 双重存储，数据不丢失 |
| 可视浏览 | Web 阅读器支持筛选、搜索、收藏 |

---

## 二、创新点与特色

### 2.1 机械任务与 AI 任务的分离架构

本系统最核心的设计创新是**双角色分离架构**：

- **机械角色**（monitor.py）：负责搜索、查重、下载、数据维护等确定性操作，纯 Python 脚本实现，稳定可靠
- **AI 角色**（Hermes Cron Agent）：负责单位提取、中文摘要生成等需要理解能力的任务，通过 LLM 完成

这种分离带来了三个优势：

1. **可靠性**：机械部分不依赖 LLM，即使 AI 服务暂时不可用，论文检索和下载仍能正常完成
2. **灵活性**：AI 部分通过修改 cron prompt 即可调整行为（如摘要长度、提取规则），无需改代码
3. **可恢复性**：`pending_llm_ids.txt` 机制确保 LLM 处理失败后可重试，不会丢失待处理论文

### 2.2 基于 Agent 框架的定时任务编排

不同于传统的 crontab + shell 脚本方案，本系统利用 Hermes Agent 的 cron 能力实现任务编排：

- Agent 不仅能执行命令，还能**理解执行结果**并做出判断（如区分"有新论文"和"无新论文"两种分支）
- Agent 能**直接调用 LLM** 处理非结构化数据（PDF 文本提取、摘要生成），无需额外编写模型调用代码
- Agent 能**自动构建飞书消息**，根据当天数据动态生成格式化日报

### 2.3 完善的数据一致性保障

系统通过多层机制保障数据一致性：

- **Excel 作为唯一真相源**：所有数据操作以 `papers_record.xlsx` 为准，避免 JSON 缓存与实际数据脱节
- **upsert 语义**：写入 Excel 时按 arxiv_id 去重，重复运行不会产生重复行
- **pending 队列同步**：`--sync-pending-state` 命令根据 Excel 实际状态重建待处理队列，防止脏数据累积
- **发布安全门禁**：`publish_viewer.sh` 拒绝在 pending 队列非空时发布，防止不完整数据上线

### 2.4 与同类工具的对比

| 特性 | 本系统 | arXiv 邮件订阅 | Google Scholar Alert | RSS 阅读器 |
|------|--------|---------------|---------------------|-----------|
| 自动检索 | ✅ | ✅ | ✅ | ✅ |
| PDF 自动下载 | ✅ | ❌ | ❌ | ❌ |
| 作者单位提取 | ✅ LLM | ❌ | ❌ | ❌ |
| 中文摘要生成 | ✅ LLM | ❌ | ❌ | ❌ |
| 即时消息推送 | ✅ 飞书 | ✅ 邮件 | ✅ 邮件 | ❌ |
| 本地结构化存储 | ✅ Excel | ❌ | ❌ | ❌ |
| Web 浏览器 | ✅ | ❌ | ❌ | ✅ |
| 自定义关键词 | ✅ | 有限 | ✅ | ✅ |

---

## 三、项目概述

### 3.1 项目简介

hermes-arxiv-agent 是一个基于 Hermes Agent 框架的 arXiv 论文自动监控系统。系统每天定时检索 arXiv 上与 LLM 量化相关的新论文，自动下载 PDF、提取作者单位、生成中文摘要，并将论文日报推送到飞书群聊，同时提供本地 Web 阅读器供浏览和检索。

### 3.2 核心功能

| 功能 | 说明 |
|------|------|
| 论文检索 | 每天按关键词自动搜索 arXiv 最新论文 |
| PDF 下载 | 自动下载新论文的 PDF 文件到本地 |
| 作者单位提取 | 由 LLM 从 PDF 前 2 页提取作者所属机构 |
| 中文摘要生成 | 由 LLM 基于 abstract 生成 90-150 字中文总结 |
| 飞书推送 | 每天自动将论文日报推送到飞书群聊 |
| 本地阅读器 | 提供 Web 界面浏览、筛选、收藏论文 |
| Excel 记录 | 所有论文元数据持久化存储在 Excel 中 |

### 3.3 技术栈

| 类别 | 技术 |
|------|------|
| Agent 框架 | Hermes Agent |
| LLM 提供商 | 智谱 AI（GLM-4-Plus） |
| 消息推送 | 飞书开放平台 API |
| 论文检索 | arXiv API |
| PDF 解析 | pdfplumber |
| 数据存储 | openpyxl（Excel） |
| Web 服务 | Python http.server |
| 运行环境 | WSL2（Ubuntu）+ Python 3.11 |

---

## 四、系统架构

### 4.1 整体架构图

```
┌──────────────────────────────────────────────────────────────────┐
│                        用户侧                                    │
│  ┌────────────┐    ┌──────────────┐    ┌──────────────────┐     │
│  │  飞书群聊   │    │  本地浏览器   │    │  Excel 文件      │     │
│  │  接收日报   │    │  Web 阅读器  │    │  papers_record   │     │
│  └─────▲──────┘    └──────▲───────┘    └──────▲───────────┘     │
│        │                  │                   │                  │
└────────┼──────────────────┼───────────────────┼──────────────────┘
         │                  │                   │
         │ 飞书API          │ HTTP :8765        │ openpyxl
         │                  │                   │
┌────────┼──────────────────┼───────────────────┼──────────────────┐
│        │         Hermes Agent 系统            │                  │
│  ┌─────┴──────┐   ┌──────┴───────┐   ┌──────┴───────────┐     │
│  │  Gateway    │   │  run_viewer  │   │   monitor.py     │     │
│  │  飞书通道   │   │  Web 服务    │   │   论文监控脚本    │     │
│  └─────▲──────┘   └──────────────┘   └──────▲───────────┘     │
│        │                                     │                  │
│  ┌─────┴──────┐                       ┌──────┴───────────┐     │
│  │  Cron 定时  │                       │  GLM-4-Plus      │     │
│  │  每日触发   │────── 触发 ──────────▶│  LLM 总结/提取   │     │
│  └────────────┘                       └──────────────────┘     │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
         │                                     │
         ▼                                     ▼
┌──────────────────┐              ┌──────────────────────┐
│  飞书开放平台     │              │  arXiv API            │
│  WebSocket 连接   │              │  export.arxiv.org     │
└──────────────────┘              └──────────────────────┘
```

### 4.2 双角色架构

本项目的核心设计理念是**机械任务与 AI 任务的分离**：

| 角色 | 负责组件 | 职责 |
|------|---------|------|
| 机械角色 | `monitor.py` | 搜索论文、查重、下载 PDF、维护 Excel、输出 JSON |
| AI 角色 | Hermes Cron Agent | 读取 JSON、调用 LLM 提取单位/生成摘要、回填 Excel、推送飞书 |

这种分离使得机械部分稳定可靠（纯 Python 脚本），AI 部分灵活可调（通过修改 cron prompt 调整 LLM 行为）。

### 4.3 系统时序图

以下时序图展示了系统每日自动运行的完整交互过程：

```
Cron定时器       Hermes Agent      monitor.py       arXiv API       GLM-4-Plus      飞书API       Excel/PDF
   │                 │                 │                │                │              │             │
   │  定时触发       │                 │                │                │              │             │
   │────────────────▶│                 │                │                │              │             │
   │                 │  python3 monitor.py              │                │              │             │
   │                 │────────────────▶│                │                │              │             │
   │                 │                 │  搜索论文       │                │              │             │
   │                 │                 │───────────────▶│                │              │             │
   │                 │                 │  返回论文列表   │                │              │             │
   │                 │                 │◀───────────────│                │              │             │
   │                 │                 │  查重+下载PDF   │                │              │             │
   │                 │                 │───────────────▶│                │              │             │
   │                 │                 │  写入Excel      │                │              │             │
   │                 │                 │─────────────────────────────────────────────────────────────▶│
   │                 │                 │  输出JSON       │                │              │             │
   │                 │  LLM_SUMMARIZATION_REQUIRED      │                │              │             │
   │                 │◀────────────────│                │                │              │             │
   │                 │                 │                │                │              │             │
   │                 │  读取new_papers.json             │                │              │             │
   │                 │  对每篇论文：    │                │                │              │             │
   │                 │  ①提取单位(读PDF)│                │                │              │             │
   │                 │──────────────────────────────────────────────────▶│              │             │
   │                 │  ②生成中文摘要  │                │                │              │             │
   │                 │──────────────────────────────────────────────────▶│              │             │
   │                 │  返回结果       │                │                │              │             │
   │                 │◀──────────────────────────────────────────────────│              │             │
   │                 │                 │                │                │              │             │
   │                 │  回填Excel      │                │                │              │             │
   │                 │─────────────────────────────────────────────────────────────────────────────▶│
   │                 │  构建飞书消息    │                │                │              │             │
   │                 │─────────────────────────────────────────────────────────────────▶│             │
   │                 │  推送成功       │                │                │              │             │
   │                 │◀─────────────────────────────────────────────────────────────────│             │
   │  任务完成       │                 │                │                │              │             │
   │◀────────────────│                 │                │                │              │             │
```

---

## 五、项目文件结构

```
hermes-arxiv-agent/
├── monitor.py                  # 核心监控脚本（机械角色）
├── start_gw.py                 # Gateway 启动脚本
├── search_keywords.txt         # arXiv 搜索关键词配置
├── cronjob_prompt.txt          # 本地模式 Cron 任务模板
├── cronjob_prompt.pages.txt    # GitHub Pages 模式 Cron 任务模板
├── cronjob_prompt.generated.txt# 部署后生成的实际 Cron Prompt
├── prepare_deploy.sh           # 部署准备脚本
├── papers_record.xlsx          # 论文元数据 Excel（数据核心）
├── new_papers.json             # 待处理论文中间文件
├── pending_llm_ids.txt         # 待 LLM 补全的论文 ID 列表
├── crawled_ids.txt             # 已爬取论文 ID 缓存
├── papers/                     # 下载的 PDF 文件目录
├── viewer/                     # Web 阅读器
│   ├── index.html              # 页面结构
│   ├── app.js                  # 前端逻辑
│   ├── styles.css              # 样式
│   ├── build_data.py           # 从 Excel 构建 JSON 数据
│   ├── run_viewer.py           # 本地 Web 服务器启动脚本
│   ├── papers_data.json        # 前端数据源
│   └── favicon.svg             # 网站图标
├── scripts/
│   └── publish_viewer.sh       # GitHub Pages 发布脚本
├── AGENT_SKILL.md              # Hermes 部署 Skill 定义
├── AGENTS.md                   # 项目架构说明
├── .venv/                      # Windows 虚拟环境
├── .venv_wsl/                  # WSL 虚拟环境
└── .deploy_mode                # 部署模式记录（local/pages）
```

---

## 六、核心模块详解

### 6.1 monitor.py —— 论文监控脚本

`monitor.py` 是整个系统的机械引擎，负责与 arXiv 交互的所有确定性操作。

#### 主要函数

| 函数 | 功能 |
|------|------|
| `search_arxiv_papers()` | 调用 arXiv API 搜索论文，解析 Atom XML 返回结构化数据 |
| `download_pdf()` | 下载论文 PDF 到本地 `papers/` 目录 |
| `load_or_create_excel()` | 加载或创建 `papers_record.xlsx` |
| `upsert_to_excel()` | 按 arxiv_id 更新或插入论文记录，避免重复 |
| `export_viewer_json_from_excel()` | 从 Excel 导出 `viewer/papers_data.json` |
| `load_incomplete_papers_from_excel()` | 查找 Excel 中尚未完成 LLM 补全的论文 |
| `sync_pending_state_from_excel()` | 根据 Excel 状态重建待处理队列 |
| `write_llm_output_json()` | 输出 `new_papers.json` 供 Hermes Agent 读取 |

#### 主流程

```
main()
  │
  ├─ 加载已爬取 ID（crawled_ids.txt + Excel）
  ├─ 加载待处理 ID（pending_llm_ids.txt + Excel 未完成项）
  │
  ├─ search_arxiv_papers() ──▶ 搜索 arXiv
  ├─ 查重过滤 ──────────────▶ 排除已爬取论文
  ├─ download_pdf() ────────▶ 下载新论文 PDF
  │
  ├─ upsert_to_excel() ─────▶ 写入 Excel
  ├─ save_crawled_ids_batch()▶ 更新已爬取缓存
  │
  ├─ write_llm_output_json()─▶ 输出 new_papers.json
  │
  └─ 输出 LLM_SUMMARIZATION_REQUIRED 标记
```

![monitor.py 运行时的终端输出](images/monitor_terminal.png)

### 6.2 Cron 工作流 —— 七步自动化

Hermes Cron 每天定时触发，按照 `cronjob_prompt.txt` 中定义的七步流程执行：

```
┌─────────────────────────────────────────────────────────┐
│  Cron 七步工作流                                         │
│                                                         │
│  ① python3 monitor.py                                   │
│     → 搜索 arXiv → 查重 → 下载 PDF → 写 Excel           │
│                                                         │
│  ② 判断输出                                             │
│     → "No new papers" → 直接发飞书"今日无新论文"          │
│     → "LLM_SUMMARIZATION_REQUIRED" → 进入③              │
│                                                         │
│  ③ 读取 new_papers.json，对每篇论文：                     │
│     a) 提取作者单位 affiliations（读 PDF 前2页）          │
│     b) 生成中文总结 summary_cn（90-150字）               │
│                                                         │
│  ④ 回填 Excel（affiliations + summary_cn）               │
│                                                         │
│  ⑤ python3 viewer/build_data.py                         │
│     → 重建 viewer/papers_data.json                      │
│                                                         │
│  ⑥ python3 monitor.py --sync-pending-state              │
│     → 同步 pending_llm_ids.txt                          │
│                                                         │
│  ⑦ 构建飞书 Markdown 消息并推送                          │
└─────────────────────────────────────────────────────────┘
```

### 6.3 start_gw.py —— Gateway 启动脚本

`start_gw.py` 负责 Hermes Gateway 的启动和验证，是日常使用中最常手动执行的脚本。

```python
# 核心逻辑：
1. pgrep 查找已有的 gateway 进程 → 杀掉
2. nohup 启动新的 hermes gateway run
3. 等待 5 秒后检查日志，验证飞书连接
4. 最多重试 10 次，每次间隔 2 秒
5. 输出连接状态
```

![start_gw.py 运行成功后的终端输出](images/start_gw_success.png)

### 6.4 viewer/ —— Web 阅读器

Web 阅读器提供论文的在线浏览功能，支持日期筛选、关键词搜索和收藏。

#### 文件说明

| 文件 | 功能 |
|------|------|
| `index.html` | 页面结构，包含筛选栏、论文卡片模板 |
| `app.js` | 前端逻辑：数据加载、筛选、收藏、渲染 |
| `styles.css` | 响应式样式，支持移动端 |
| `build_data.py` | 从 Excel 构建 `papers_data.json` |
| `run_viewer.py` | 启动本地 HTTP 服务器（端口 8765） |

#### 功能特性

- **日期维度切换**：支持按"抓取日期"或"发表日期"筛选
- **快捷时间**：今天 / 过去3天 / 过去1周 / 全部
- **关键词搜索**：标题、作者、单位、摘要全文检索
- **收藏功能**：浏览器 localStorage 存储
- **Abstract 展开**：点击查看完整英文摘要

![Web 阅读器主界面](images/viewer_main.png)

![Web 阅读器筛选功能](images/viewer_filter.png)

---

## 七、部署与配置

### 7.1 环境准备

#### WSL2 安装

项目运行在 WSL2（Ubuntu）环境中，因为 Hermes Agent 需要 Linux 环境。

```powershell
# Windows PowerShell 中安装 WSL2
wsl --install -d Ubuntu
```

![WSL2 Ubuntu 终端界面](images/wsl_terminal.png)

#### Hermes Agent 安装

```bash
curl -fsSL https://raw.githubusercontent.com/NousResearch/hermes-agent/main/scripts/install.sh | bash
source ~/.bashrc
hermes
```

![Hermes Agent 安装成功后的界面](images/hermes_installed.png)

### 7.2 LLM 配置

项目使用智谱 AI（GLM-4-Plus）作为 LLM 提供商。

#### 配置文件

Hermes 配置文件位于 `/root/.hermes/config.yaml`：

```yaml
llm:
  provider: zai
  model: glm-4-plus
```

环境变量位于 `/root/.hermes/.env`：

```bash
ZAI_API_KEY=<GLM_API_KEY>
ZAI_BASE_URL=https://open.bigmodel.cn/api/paas/v4
```

#### Provider 说明

Hermes 内部有 provider 别名机制，需要注意：

| 写法 | 实际映射 | 是否可用 |
|------|---------|---------|
| `provider: openai` | 映射到 openrouter | ❌ 不可用 |
| `provider: zai` | 直接使用 ZAI_API_KEY | ✅ 可用 |

必须使用 `zai` 作为 provider 名称，配合 `ZAI_API_KEY` 和 `ZAI_BASE_URL` 环境变量。

![Hermes 配置文件内容](images/hermes_config.png)

### 7.3 飞书机器人配置

#### 创建飞书应用

1. 访问 [飞书开放平台](https://open.feishu.cn/) 创建企业自建应用
2. 获取 `App ID` 和 `App Secret`
3. 配置机器人能力

![飞书开放平台应用创建页面](images/feishu_app_create.png)

#### 权限配置

飞书应用需要开启以下权限：

| 权限 | 权限标识 | 用途 |
|------|---------|------|
| 获取与发送单聊、群组消息 | `im:message` | 发送消息到群聊 |
| 读取群组信息 | `im:chat:read` | 获取群组 chat_id |
| 获取群组信息 | `im:chat` | 群组相关操作 |

![飞书应用权限管理页面](images/feishu_permissions.png)

#### Gateway 飞书连接

```bash
hermes gateway setup
# 选择 Feishu/Lark，输入 App ID 和 App Secret
```

![Gateway 飞书配置过程](images/gateway_setup.png)

### 7.4 Cron 定时任务配置

#### 创建 Cron 任务

在飞书中与 Hermes 机器人对话，使用 `/cron add` 命令创建定时任务：

```
/cron add <cronjob_prompt.generated.txt 的内容>
```

![在飞书中创建 Cron 任务](images/cron_add.png)

#### 验证 Cron 任务

```
/cron list
```

![Cron 任务列表](images/cron_list.png)

### 7.5 搜索关键词配置

默认监控 LLM 量化相关论文，配置文件为 `search_keywords.txt`：

```
all:quantization+AND+all:large+AND+all:language+AND+all:model
```

修改此文件即可切换监控方向，例如监控大模型推理：

```
all:reasoning+AND+all:large+AND+all:language+AND+all:model
```

---

## 八、数据流详解

### 8.1 核心数据文件关系

```
arXiv API
    │
    ▼
monitor.py
    │
    ├─▶ papers/*.pdf              # 下载的 PDF 文件
    ├─▶ papers_record.xlsx        # 论文元数据（数据核心/唯一真相源）
    ├─▶ crawled_ids.txt           # 已爬取 ID 缓存
    ├─▶ pending_llm_ids.txt       # 待 LLM 处理的 ID 列表
    └─▶ new_papers.json           # 中间文件，供 Hermes Agent 读取
         │
         ▼
    Hermes Agent（LLM 处理）
         │
         ├─▶ papers_record.xlsx   # 回填 affiliations + summary_cn
         └─▶ viewer/papers_data.json  # 从 Excel 重建的前端数据
              │
              ▼
         Web 阅读器 / 飞书推送
```

### 8.2 papers_record.xlsx 字段说明

| 字段 | 类型 | 说明 |
|------|------|------|
| arxiv_id | 文本 | 论文唯一标识（如 2504.12345） |
| title | 文本 | 论文标题 |
| authors | 文本 | 作者列表，逗号分隔 |
| affiliations | 文本 | 作者单位，分号分隔（LLM 提取） |
| published_date | 日期 | arXiv 发表日期 |
| categories | 文本 | arXiv 分类标签 |
| abstract | 文本 | 英文摘要原文 |
| summary_cn | 文本 | 中文总结 90-150 字（LLM 生成） |
| pdf_filename | 文本 | 本地 PDF 文件名 |
| crawled_date | 日期 | 最近一次处理/写入日期 |
| notes | 文本 | 备注 |

![papers_record.xlsx 数据](images/excel_data.png)

### 8.3 new_papers.json 结构

```json
{
  "date": "2026-05-01",
  "new_count": 3,
  "pending_count": 5,
  "excel_file": "/mnt/d/桌面/FinalWork-Trae/hermes-arxiv-agent/papers_record.xlsx",
  "papers_dir": "/mnt/d/桌面/FinalWork-Trae/hermes-arxiv-agent/papers",
  "new_papers": [...],
  "papers_to_process": [
    {
      "arxiv_id": "2504.12345",
      "title": "...",
      "authors": "...",
      "summary": "...",
      "pdf_local_path": "/mnt/d/.../papers/2504.12345.pdf",
      "affiliations": "",
      "summary_cn": ""
    }
  ],
  "feishu_msg": ""
}
```

---

## 九、日常运维

### 9.1 每日启动流程

每次电脑重启或 WSL 关闭后，需要执行以下步骤：

```bash
# 1. 打开 WSL
wsl

# 2. 启动 Gateway
cd /mnt/d/桌面/FinalWork-Trae/hermes-arxiv-agent
python3 start_gw.py

# 3. 确认输出
# Gateway PID: xxxxx
# Gateway started, Feishu connected!
```

之后 Cron 定时任务会自动执行，无需其他操作。

### 9.2 可选：启动 Web 阅读器

```bash
cd /mnt/d/桌面/FinalWork-Trae/hermes-arxiv-agent/viewer
source ../.venv_wsl/bin/activate
python3 run_viewer.py
# 浏览器访问 http://127.0.0.1:8765
```

![Web 阅读器启动和浏览器访问效果](images/viewer_running.png)

### 9.3 常见问题排查

| 问题 | 原因 | 解决方案 |
|------|------|---------|
| 飞书收不到消息 | Gateway 未运行 | 重新运行 `start_gw.py` |
| Gateway 启动失败 | 旧进程未清理 | `start_gw.py` 会自动杀旧进程 |
| LLM 报错 "model cannot be empty" | provider 配置错误 | 确认 config.yaml 中 provider 为 `zai` |
| 论文总结被截断 | 模型 token 不足 | 使用 `glm-4-plus` 替代 `glm-4-flash` |
| 飞书消息发送失败 | 使用了 open_id | 改用 chat_id 发送 |
| pending_llm_ids.txt 不清空 | Excel 回填未完成 | 先完成 LLM 补全再执行 `--sync-pending-state` |

### 9.4 手动触发 Cron 任务

在飞书中与 Hermes 机器人对话：

```
/cron run <任务名>
```

### 9.5 更新搜索关键词

编辑 `search_keywords.txt`，使用 arXiv API 查询语法：

```
all:quantization+AND+all:large+AND+all:language+AND+all:model
```

常用关键词组合示例：

| 方向 | 关键词 |
|------|--------|
| LLM 量化 | `all:quantization+AND+all:large+AND+all:language+AND+all:model` |
| LLM 推理 | `all:reasoning+AND+all:large+AND+all:language+AND+all:model` |
| LLM 对齐 | `all:alignment+AND+all:large+AND+all:language+AND+all:model` |
| RAG | `all:retrieval+AND+all:augmented+AND+all:generation` |

---

## 十、飞书推送效果

### 10.1 消息格式

飞书推送的消息为 Markdown 格式，结构如下：

```
📚 **论文日报** | 2026-05-01
共发现 **3** 篇新论文

---

**1. 论文标题**
🆔 arXiv: 2504.12345 | 📅 2026-04-30
👤 作者1, 作者2, 作者3
🏫 单位A; 单位B
🔗 [PDF](https://arxiv.org/pdf/2504.12345)
📝 本文提出了一种新的量化方法...（90-150字中文总结）

---

PDF 已下载至 papers/，记录已更新至 papers_record.xlsx，网站数据已更新至 viewer/papers_data.json。
```

![飞书群聊中收到的论文日报消息](images/feishu_message.png)

### 10.2 无新论文时的消息

```
✅ 今日（2026-05-01）未发现新的 LLM 量化论文。
```

---

## 十一、部署模式对比

### 11.1 本地模式 vs GitHub Pages 模式

| 特性 | 本地模式 | GitHub Pages 模式 |
|------|---------|------------------|
| 飞书推送 | ✅ | ✅ |
| 本地 Excel | ✅ | ✅ |
| 本地 Web 阅读器 | ✅ | ✅ |
| 在线网站 | ❌ | ✅ |
| 需要 Fork | ❌ | ✅ |
| 需要 SSH | ❌ | 推荐 |
| Cron 模板 | `cronjob_prompt.txt` | `cronjob_prompt.pages.txt` |
| 自动发布 | ❌ | ✅（`publish_viewer.sh`） |
| 额外步骤 | 无 | 第七步发布 + GitHub Actions |

### 11.2 当前部署模式

本项目当前使用**本地模式**部署，配置记录在 `.deploy_mode` 文件中。

---

## 十二、安全与注意事项

### 12.1 敏感信息

| 信息 | 存储位置 | 说明 |
|------|---------|------|
| GLM API Key | `/root/.hermes/.env` | 智谱 AI API 密钥 |
| 飞书 App Secret | `/root/.hermes/.env` | 飞书应用密钥 |
| 飞书 App ID | `/root/.hermes/.env` | 飞书应用 ID |

以上敏感信息不应提交到 Git 仓库。

### 12.2 发布安全

`publish_viewer.sh` 内置了安全检查：

- 拒绝在 `pending_llm_ids.txt` 非空时发布（防止发布不完整数据）
- 仅提交站点相关文件（不提交 Excel、PDF、favorites.json）
- 推送目标应为用户自己的 fork，而非上游仓库

---

## 十三、截图清单

以下是你需要准备并放入 `images/` 目录的所有截图：

| 编号 | 文件名 | 截图内容 | 截取方式 |
|------|--------|---------|---------|
| 1 | `monitor_terminal.png` | `monitor.py` 运行时的终端输出 | WSL 终端运行 `python3 monitor.py` 后截屏 |
| 2 | `start_gw_success.png` | `start_gw.py` 运行成功的输出 | WSL 终端运行 `python3 start_gw.py` 后截屏 |
| 3 | `viewer_main.png` | Web 阅读器主界面 | 浏览器打开 `http://127.0.0.1:8765` 后截屏 |
| 4 | `viewer_filter.png` | Web 阅读器筛选效果 | 在阅读器中使用筛选功能后截屏 |
| 5 | `wsl_terminal.png` | WSL2 Ubuntu 终端界面 | 打开 WSL 终端后截屏 |
| 6 | `hermes_installed.png` | Hermes 安装成功界面 | 运行 `hermes` 命令后的界面截屏 |
| 7 | `hermes_config.png` | Hermes 配置文件内容 | 打开 `/root/.hermes/config.yaml` 截屏 |
| 8 | `feishu_app_create.png` | 飞书开放平台应用创建页面 | 飞书开放平台后台截屏 |
| 9 | `feishu_permissions.png` | 飞书应用权限列表 | 飞书应用权限管理页面截屏 |
| 10 | `gateway_setup.png` | Gateway 飞书配置过程 | 运行 `hermes gateway setup` 时截屏 |
| 11 | `cron_add.png` | 飞书中创建 Cron 任务 | 飞书聊天中 `/cron add` 的对话截屏 |
| 12 | `cron_list.png` | Cron 任务列表 | 飞书中 `/cron list` 的结果截屏 |
| 13 | `excel_data.png` | Excel 论文数据 | 用 Excel 打开 `papers_record.xlsx` 截屏 |
| 14 | `viewer_running.png` | Web 阅读器启动终端+浏览器 | 终端输出 + 浏览器页面的组合截屏 |
| 15 | `feishu_message.png` | 飞书群聊中的论文日报 | 飞书群聊中收到的推送消息截屏 |

### 截图放置方法

1. 在项目根目录下创建 `images/` 文件夹
2. 将截图按上表文件名保存到 `images/` 目录
3. 报告中的占位标记会自动引用对应路径

```
hermes-arxiv-agent/
├── images/
│   ├── monitor_terminal.png
│   ├── start_gw_success.png
│   ├── viewer_main.png
│   ├── viewer_filter.png
│   ├── wsl_terminal.png
│   ├── hermes_installed.png
│   ├── hermes_config.png
│   ├── feishu_app_create.png
│   ├── feishu_permissions.png
│   ├── gateway_setup.png
│   ├── cron_add.png
│   ├── cron_list.png
│   ├── excel_data.png
│   ├── viewer_running.png
│   └── feishu_message.png
└── ...
```
