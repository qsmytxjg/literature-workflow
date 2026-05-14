# Skills 配置指南

本目录包含文献工作流 v9 所依赖的所有 Skill 定义文档，按来源分为两部分。

## 目录结构

```
skills/
├── community/          # 社区 Skills（OpenClaw 内置）
│   ├── actionbook.md
│   ├── agentscale.md
│   ├── code-share.md
│   ├── feishu-bot-manager.md
│   ├── invoice-reimbursement.md
│   ├── self-improving-agent.md
│   └── sequencing-folder-organizer.md
└── lark/               # 飞书插件 Skills（openclaw-lark 扩展）
    ├── feishu-bitable.md
    ├── feishu-calendar.md
    ├── feishu-channel-rules.md
    ├── feishu-create-doc.md
    ├── feishu-fetch-doc.md
    ├── feishu-im-read.md
    ├── feishu-task.md
    ├── feishu-troubleshoot.md
    └── feishu-update-doc.md
```

## 如何安装

### 方式一：OpenClaw 自动加载（推荐）
将对应 `.md` 文件放入你的 `~/.openclaw/skills/` 目录（社区）或 `~/.openclaw/extensions/openclaw-lark/skills/` 目录（飞书），OpenClaw 启动时会自动识别。

### 方式二：参考文档手动配置
每个 `.md` 文件内含完整的 Skill 定义（描述、触发词、工具列表），可对照配置到 OpenClaw 配置文件中。

## 核心依赖（文献工作流 v9 必需）

| Skill | 用途 |
|-------|------|
| `feishu-im-read` | 读取飞书聊天记录、搜索消息 |
| `feishu-fetch-doc` | 读取飞书云文档内容 |
| `feishu-create-doc` | 创建飞书云文档 |
| `feishu-update-doc` | 更新飞书云文档 |
| `code-share` | 通过 GitHub Gist 分享代码片段 |

## 飞书插件额外依赖

飞书相关 Skills 需要配合 `openclaw-lark` 扩展使用，安装方式：

```bash
npm install -g openclaw-lark
```

扩展包含完整的飞书 API 集成（消息、日历、文档、任务、多维表格等）。