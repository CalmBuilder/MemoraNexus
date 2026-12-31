---
title: 更新日志
description: MemoraNexus 项目版本记录。
---

import ChangelogTimeline, {Released} from '@site/src/components/ChangelogTimeline';

# 更新日志

<ChangelogTimeline />

## [v1.5.1](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.5.1)

<Released date="2026-12-31" />

- 减少银行卡号脱敏误报。时间戳和业务编号即使通过校验，也需匹配支持的卡号前缀和长度才会被遮盖。
- 调整审计、图数据和模型通信的 JSON 编解码，保留二进制审计字段的占位符。
- 后台任务启动时可通过可选的 PostgreSQL 函数筛选需要恢复的租户。未安装函数或查询失败时，仍检查所有租户。

## [v1.5.0](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.5.0)

<Released date="2026-12-26" />

- 操作校验器可分别管理记忆库删除、整库读取和操作内容访问。后续写入按调用者的标签范围校验。
- Microsoft Agent Framework 集成升级至 0.2.0。每次运行可按会话选择记忆库。自动保存按会话和内容生成稳定的文档 ID，支持异步保存、会话标签和可选的写入、召回、反思工具。
- 更新文档解析、控制中心和编程助手的依赖。

## [v1.4.1](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.4.1)

<Released date="2026-12-23" />

- 修复会话保留期清理任务因读取默认配置失败而中断的问题。升级前请检查每个记忆库的保留天数。
- 超长内容未指定文档编号时，分批写入和重试仍归入同一文档。已通过配置校验的实体标签名可正常写入。
- 知识库重排跳过没有可读内容的结果，缺少 PyAV 时给出明确提示并停止无效重试。
- Hermes 改进会话隔离、嵌入服务端口选择和多库写入。默认不发送工具输出，跨主机重定向时保护认证信息。

## [v1.4.0](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.4.0)

<Released date="2026-12-22" />

- 会话页新增每日活动图，按时段查看提问和建议。可按记忆库设置会话保留天数，并通过扩展校验会话操作。
- 实验性 scan 模式追加对话时，只读取新增轮次及相关上文。
- 知识库导入扩展可只保留段落。修复旧数据库升级时缺表、Oracle 会话读写及 Windows 后台任务启动问题。
- 编码代理统一通过会话接口写回对话，修复 Hermes 恢复聊天时复用旧消息编号的问题。

## [v1.3.0](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.3.0)

<Released date="2026-12-21" />

- 支持批量让记忆失效，为已有 PostgreSQL 租户补齐归档记录的级联清理。
- 新增按任务切分对话的实验选项，文档重处理可从已提交的批次续跑。
- 改进会话检查、反馈隔离、请求追踪和保留期清理。
- 支持 Microsoft Entra ID 登录，改进编码代理和 Hermes 的会话写回。

## [v1.2.0](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.2.0)

<Released date="2026-12-18" />

- 实时会话支持自定义检查问题，并保留未发出提示的检查记录。
- 改进编码代理的会话保存、认证刷新和页面检索过滤。
- 限制 PostgreSQL 检索扩展的扫描开销，按字面搜索百分号和下划线。
- 扩展 OpenAI Responses 提示缓存亲和支持，更新集成开发依赖。

## [v1.1.0](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.1.0)

<Released date="2026-12-17" />

- 新增实时会话、轮次回读、搜索和可选的记忆提示。
- 改进追加顺序、重试去重和已有文档保留。
- 新增批量删除文档、按 ID 批量读取记忆和模型请求详情。
- 改进范围检索、页面刷新和对象存储导出。

## [v1.0.0](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0)

<Released date="2026-12-08" />

MemoraNexus 企业级统一智能记忆引擎的首个版本。

- 支持记忆写入、召回和认知反思。
- 使用 PostgreSQL 与 pgvector，提供 HTTP API、MCP 接入和 Web 管理界面。
- 通过 `./app.sh` 启动本地部署，管理界面使用生产模式。
- 默认使用简体中文，管理界面和文档支持切换语言。

[GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) 已提供 Python 和 CLI 工件；目前尚未提供托管云服务，也未配置可信的公共 PyPI、npm 或镜像仓库。更早的源码变更可参阅
[上游历史记录](/changelog/upstream-history)；那些记录不是 MemoraNexus 的历史版本。
