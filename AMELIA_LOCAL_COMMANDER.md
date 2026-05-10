# Amelia Local Commander

本地版 Amelia OS：不额外花 API 钱，用 Ollama 本地模型做总控，Codex 负责代码执行，Claude 负责高质量外援。

## 前置条件

- macOS 或其他能运行 Python 3 的本地环境。
- 已安装并启动 Ollama：

```bash
ollama serve
```

- 已下载默认模型：

```bash
ollama pull qwen2.5:3b
```

- 需要自动执行 Codex 任务时，确保 Codex App 已安装，或 `codex` CLI 已加入 `PATH`。

## 命令总览

```bash
amelia today ["text"] [--copy]
amelia chat
amelia agent <agent> "<text>" [--copy]
amelia codex "<text>" [--cwd /path/to/project] [--run]
amelia claude "<text>" [--agent content]
amelia review "<text>"
```

参数说明：

- `<agent>`：可选 `pm`、`content`、`product`、`codetask`、`review`。
- `<text>`：要交给 agent 处理的自然语言任务。
- `--copy`：把单 agent 输出复制到剪贴板。
- `--cwd`：Codex 自动执行时的目标项目目录，默认是当前目录。
- `--run`：生成 Codex 任务包后立即调用 Codex CLI 执行。
- `--agent`：生成 Claude 任务时使用的 agent，默认是 `content`。

## 今日作战卡

每天开工时直接运行：

```bash
amelia today
```

然后把今天脑子里的事、卡住的点、想做但怕跑偏的事丢进去，输入空行结束。它会生成：

- 今日主线
- 今天只抓三件事
- 可以下放给 Codex 的任务
- 可以交给 Claude 的任务
- 今天不要碰的消耗
- 晚上复盘问题

也可以一行完成：

```bash
amelia today "上午修登录 bug，下午写小红书，晚上复盘 Amelia OS"
```

输出会保存到 `amelia_outbox/`。加 `--copy` 时会复制到剪贴板。

## 启动聊天框

```bash
amelia chat
```

可用指令：

- `@PM`：拆任务、PRD、优先级
- `@Content`：小红书、微信、情绪价值内容
- `@Product`：转化、定价、落地页、产品定位
- `@CodeTask`：生成给 Codex/Trae 的执行任务
- `@Review`：每日复盘
- `@All`：多 agent 简短协作

示例：

```text
@PM 帮我把下周要做的 Amelia OS 功能排优先级
@Content 写 5 个小红书标题，主题是女性创业者的精力管理
@Product 看一下这个 onboarding 流程怎么提升激活率
@CodeTask 把这个需求整理成 Codex 可以直接执行的任务
@Review 复盘今天做了什么，明天先做什么
```

输入 `/quit`、`/q` 或 `exit` 退出。

## 调用单个 agent

```bash
amelia agent pm "把这个想法拆成 MVP 和第二阶段"
amelia agent content "写一篇小红书笔记，主题是独立开发者的焦虑" --copy
amelia agent product "优化一个 AI 工具 landing page 的首屏文案"
```

输出会打印到终端，并保存到 `amelia_outbox/`。加 `--copy` 时会复制到剪贴板；如果当前系统没有 `pbcopy`，仍会正常保存文件。

## 直接生成 Codex 任务

```bash
amelia codex "帮我把这个项目的登录页改得更适合移动端"
```

任务包会保存到 `amelia_outbox/`，并复制到剪贴板。

自动交给 Codex 执行：

```bash
amelia codex "修复这个 repo 的启动错误" --cwd /path/to/project --run
```

建议在 `--run` 前先确认 `--cwd` 指向正确仓库，避免 Codex 在错误目录执行。

## 生成 Claude 任务

```bash
amelia claude "帮我写一篇小红书内容，主题是女性创业者的混乱感" --agent content
```

它会：

- 生成 Claude 任务包
- 保存到 `amelia_outbox/`
- 复制到剪贴板
- 打开 Claude App

Claude 网页/桌面版不适合被稳定自动操控，所以这里先做半自动，避免账号风控。

## 快速复盘

```bash
amelia review "今天修了登录 bug，写了两篇内容，但没推进发布"
```

适合每天收尾时生成：

- 今日有效产出
- 浪费时间的位置
- 明天优先级
- 应该继续或停止的项目

## 当前本地模型

默认使用：

```bash
qwen2.5:3b
```

换模型：

```bash
AMELIA_MODEL=qwen2.5:1.5b amelia chat
```

如果 Ollama 不在默认地址，可以改接口地址：

```bash
AMELIA_OLLAMA_URL=http://127.0.0.1:11434/api/generate amelia chat
```

## 常见问题

### Ollama 没有响应

先确认 Ollama 正在运行：

```bash
ollama serve
```

如果模型不存在，先下载：

```bash
ollama pull qwen2.5:3b
```

### 输出为空

通常是模型请求被中断、模型未下载或 Ollama 进程异常。重启 Ollama 后重试；如果仍然为空，换小一点的模型：

```bash
AMELIA_MODEL=qwen2.5:1.5b ./amelia chat
```

### 找不到 Codex CLI

`--run` 需要 Codex CLI。确认 Codex App 已安装，或终端里能执行：

```bash
codex --help
```

如果只想生成任务包，不要加 `--run`。

### `--cwd` 目录错误

`--cwd` 必须是已存在的目录：

```bash
amelia codex "修复测试失败" --cwd "$PWD" --run
```

### 剪贴板没有复制

脚本优先使用 macOS 的 `pbcopy`。没有 `pbcopy` 时，结果仍会保存到 `amelia_outbox/`，可以直接打开对应 `.md` 文件复制。
