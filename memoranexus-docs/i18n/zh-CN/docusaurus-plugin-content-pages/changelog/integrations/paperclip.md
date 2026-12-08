---
hide_table_of_contents: true
---

# Paperclip 集成变更日志

`@memoranexus/paperclip`（未配置）的变更日志。

源代码请参阅 [`memoranexus-integrations/paperclip`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/paperclip)。

← [返回主变更日志](/changelog)

## [0.4.2](https://github.com/CalmBuilder/MemoraNexus/tree/integrations/paperclip/v0.4.2)

[本次发布的提交记录 →](https://github.com/CalmBuilder/MemoraNexus/commits/integrations/paperclip/v0.4.2)

**改进**

- Paperclip 集成请求现在包含特定于集成的 User-Agent，以便更清晰地进行识别和诊断。<span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span><a href="https://github.com/nicoloboschi" target="_blank" rel="noopener noreferrer" style={{color: "var(--ifm-color-primary)", textDecoration: "none", display: "inline-flex", alignItems: "center", gap: "4px", verticalAlign: "middle"}}><img src="https://github.com/nicoloboschi.png?size=40" alt="@nicoloboschi" width="18" height="18" style={{borderRadius: "50%"}} />@nicoloboschi</a><span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span><a href="https://github.com/CalmBuilder/MemoraNexus/commit/5d4f5cfcd" target="_blank" rel="noopener noreferrer" style={{fontFamily: "var(--ifm-font-family-monospace, monospace)", fontSize: "0.85em", color: "var(--ifm-color-emphasis-600)"}}>5d4f5cfcd</a>

## [0.4.1](https://github.com/CalmBuilder/MemoraNexus/tree/integrations/paperclip/v0.4.1)

[本次发布的提交记录 →](https://github.com/CalmBuilder/MemoraNexus/commits/integrations/paperclip/v0.4.1)

**修复**

- enabledAgentIds 允许列表现在在 memoranexus_recall 和 memoranexus_retain 工具上强制执行，而不仅仅是针对自动化的 recall 和保留功能。未列入该列表的智能体将无法再通过直接调用工具来访问其记忆库。<span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span><a href="https://github.com/benfrank241" target="_blank" rel="noopener noreferrer" style={{color: "var(--ifm-color-primary)", textDecoration: "none", display: "inline-flex", alignItems: "center", gap: "4px", verticalAlign: "middle"}}><img src="https://github.com/benfrank241.png?size=40" alt="@benfrank241" width="18" height="18" style={{borderRadius: "50%"}} />@benfrank241</a><span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span><a href="https://github.com/CalmBuilder/MemoraNexus/commit/d4cabadb8" target="_blank" rel="noopener noreferrer" style={{fontFamily: "var(--ifm-font-family-monospace, monospace)", fontSize: "0.85em", color: "var(--ifm-color-emphasis-600)"}}>d4cabadb8</a>
- autoRetain 设置现在准确描述了其功能。它用于控制问题评论的保留；此前被描述为在运行完成时保留智能体运行输出，但该插件实际上并不执行此操作。<span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span><a href="https://github.com/benfrank241" target="_blank" rel="noopener noreferrer" style={{color: "var(--ifm-color-primary)", textDecoration: "none", display: "inline-flex", alignItems: "center", gap: "4px", verticalAlign: "middle"}}><img src="https://github.com/benfrank241.png?size=40" alt="@benfrank241" width="18" height="18" style={{borderRadius: "50%"}} />@benfrank241</a><span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span><a href="https://github.com/CalmBuilder/MemoraNexus/commit/d4cabadb8" target="_blank" rel="noopener noreferrer" style={{fontFamily: "var(--ifm-font-family-monospace, monospace)", fontSize: "0.85em", color: "var(--ifm-color-emphasis-600)"}}>d4cabadb8</a>

## [0.4.0](https://github.com/CalmBuilder/MemoraNexus/tree/integrations/paperclip/v0.4.0)

[本次发布的提交记录 →](https://github.com/CalmBuilder/MemoraNexus/commits/integrations/paperclip/v0.4.0)

**改进**

- MemoraNexus 请求超时时间现在可以为 Paperclip 集成进行配置。<span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span><a href="https://github.com/sdfantini-cs" target="_blank" rel="noopener noreferrer" style={{color: "var(--ifm-color-primary)", textDecoration: "none", display: "inline-flex", alignItems: "center", gap: "4px", verticalAlign: "middle"}}><img src="https://github.com/sdfantini-cs.png?size=40" alt="@sdfantini-cs" width="18" height="18" style={{borderRadius: "50%"}} />@sdfantini-cs</a><span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span><a href="https://github.com/CalmBuilder/MemoraNexus/commit/82dcec054" target="_blank" rel="noopener noreferrer" style={{fontFamily: "var(--ifm-font-family-monospace, monospace)", fontSize: "0.85em", color: "var(--ifm-color-emphasis-600)"}}>82dcec054</a>

**修复**

- Paperclip 现在能够正确地从配置的密钥引用中解析 MemoraNexus Cloud API 键。<span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span><a href="https://github.com/qveys" target="_blank" rel="noopener noreferrer" style={{color: "var(--ifm-color-primary)", textDecoration: "none", display: "inline-flex", alignItems: "center", gap: "4px", verticalAlign: "middle"}}><img src="https://github.com/qveys.png?size=40" alt="@qveys" width="18" height="18" style={{borderRadius: "50%"}} />@qveys</a><span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span><a href="https://github.com/CalmBuilder/MemoraNexus/commit/ac1962e6f" target="_blank" rel="noopener noreferrer" style={{fontFamily: "var(--ifm-font-family-monospace, monospace)", fontSize: "0.85em", color: "var(--ifm-color-emphasis-600)"}}>ac1962e6f</a>
- memoranexus_recall 工具现在使用由智能体提供的查询。<span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span><a href="https://github.com/sdfantini-cs" target="_blank" rel="noopener noreferrer" style={{color: "var(--ifm-color-primary)", textDecoration: "none", display: "inline-flex", alignItems: "center", gap: "4px", verticalAlign: "middle"}}><img src="https://github.com/sdfantini-cs.png?size=40" alt="@sdfantini-cs" width="18" height="18" style={{borderRadius: "50%"}} />@sdfantini-cs</a><span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span><a href="https://github.com/CalmBuilder/MemoraNexus/commit/82dcec054" target="_blank" rel="noopener noreferrer" style={{fontFamily: "var(--ifm-font-family-monospace, monospace)", fontSize: "0.85em", color: "var(--ifm-color-emphasis-600)"}}>82dcec054</a>

## [0.3.0](https://github.com/CalmBuilder/MemoraNexus/tree/integrations/paperclip/v0.3.0)

**新功能**

- 为 Paperclip 集成添加了按智能体的启用/禁用控制，以支持分阶段试点部署。<span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span><a href="https://github.com/parties" target="_blank" rel="noopener noreferrer" style={{color: "var(--ifm-color-primary)", textDecoration: "none", display: "inline-flex", alignItems: "center", gap: "4px", verticalAlign: "middle"}}><img src="https://github.com/parties.png?size=40" alt="@parties" width="18" height="18" style={{borderRadius: "50%"}} />@parties</a><span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span><a href="https://github.com/CalmBuilder/MemoraNexus/commit/0c6d54dc8" target="_blank" rel="noopener noreferrer" style={{fontFamily: "var(--ifm-font-family-monospace, monospace)", fontSize: "0.85em", color: "var(--ifm-color-emphasis-600)"}}>0c6d54dc8</a>

**改进**

- 添加了操作指标，以仪表盘形式展示异步操作队列深度和合并积压情况。<span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span><a href="https://github.com/MattJackson" target="_blank" rel="noopener noreferrer" style={{color: "var(--ifm-color-primary)", textDecoration: "none", display: "inline-flex", alignItems: "center", gap: "4px", verticalAlign: "middle"}}><img src="https://github.com/MattJackson.png?size=40" alt="@MattJackson" width="18" height="18" style={{borderRadius: "50%"}} />@MattJackson</a><span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span><a href="https://github.com/CalmBuilder/MemoraNexus/commit/b1fe23fbe" target="_blank" rel="noopener noreferrer" style={{fontFamily: "var(--ifm-font-family-monospace, monospace)", fontSize: "0.85em", color: "var(--ifm-color-emphasis-600)"}}>b1fe23fbe</a>

## [0.2.3](https://github.com/CalmBuilder/MemoraNexus/tree/integrations/paperclip/v0.2.3)

**新功能**

- 通过支持可配置的记忆库粒度，为 Paperclip 添加了按用户隔离的记忆功能。<span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span><a href="https://github.com/benfrank241" target="_blank" rel="noopener noreferrer" style={{color: "var(--ifm-color-primary)", textDecoration: "none", display: "inline-flex", alignItems: "center", gap: "4px", verticalAlign: "middle"}}><img src="https://github.com/benfrank241.png?size=40" alt="@benfrank241" width="18" height="18" style={{borderRadius: "50%"}} />@benfrank241</a><span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span><a href="https://github.com/CalmBuilder/MemoraNexus/commit/beca4b42" target="_blank" rel="noopener noreferrer" style={{fontFamily: "var(--ifm-font-family-monospace, monospace)", fontSize: "0.85em", color: "var(--ifm-color-emphasis-600)"}}>beca4b42</a>

## [0.2.2](https://github.com/CalmBuilder/MemoraNexus/tree/integrations/paperclip/v0.2.2)

**改进**

- 更新依赖项以解决已知的安全漏洞（npm 和 pip）。<span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span><a href="https://github.com/dcbouius" target="_blank" rel="noopener noreferrer" style={{color: "var(--ifm-color-primary)", textDecoration: "none", display: "inline-flex", alignItems: "center", gap: "4px", verticalAlign: "middle"}}><img src="https://github.com/dcbouius.png?size=40" alt="@dcbouius" width="18" height="18" style={{borderRadius: "50%"}} />@dcbouius</a><span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span><a href="https://github.com/CalmBuilder/MemoraNexus/commit/26c5028c" target="_blank" rel="noopener noreferrer" style={{fontFamily: "var(--ifm-font-family-monospace, monospace)", fontSize: "0.85em", color: "var(--ifm-color-emphasis-600)"}}>26c5028c</a>

**修复**

- 修复了 Paperclip 集成以正确处理真实的 Paperclip 事件负载，提高了事件处理的可靠性。<span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span><a href="https://github.com/amirhmoradi" target="_blank" rel="noopener noreferrer" style={{color: "var(--ifm-color-primary)", textDecoration: "none", display: "inline-flex", alignItems: "center", gap: "4px", verticalAlign: "middle"}}><img src="https://github.com/amirhmoradi.png?size=40" alt="@amirhmoradi" width="18" height="18" style={{borderRadius: "50%"}} />@amirhmoradi</a><span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span><a href="https://github.com/CalmBuilder/MemoraNexus/commit/be908d5b" target="_blank" rel="noopener noreferrer" style={{fontFamily: "var(--ifm-font-family-monospace, monospace)", fontSize: "0.85em", color: "var(--ifm-color-emphasis-600)"}}>be908d5b</a>

## [0.2.1](https://github.com/CalmBuilder/MemoraNexus/tree/integrations/paperclip/v0.2.1)

**破坏性变更**

- 用新的 Paperclip 插件（v0.2.0）替换了 Paperclip 集成，改变了集成的打包和使用方式。<span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span><a href="https://github.com/benfrank241" target="_blank" rel="noopener noreferrer" style={{color: "var(--ifm-color-primary)", textDecoration: "none", display: "inline-flex", alignItems: "center", gap: "4px", verticalAlign: "middle"}}><img src="https://github.com/benfrank241.png?size=40" alt="@benfrank241" width="18" height="18" style={{borderRadius: "50%"}} />@benfrank241</a><span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span><a href="https://github.com/CalmBuilder/MemoraNexus/commit/c571fac7" target="_blank" rel="noopener noreferrer" style={{fontFamily: "var(--ifm-font-family-monospace, monospace)", fontSize: "0.85em", color: "var(--ifm-color-emphasis-600)"}}>c571fac7</a>

## [0.2.0](https://github.com/CalmBuilder/MemoraNexus/tree/integrations/paperclip/v0.2.0)

**破坏性变更**

- 重写为正式的 Paperclip 插件（通过 `pnpm paperclipai plugin install` 安装）。无需更改代码——记忆钩子通过事件系统自动运行。
- 适用于所有适配器类型（Claude、Codex、Cursor、HTTP、Process）。此前需要手动调用 `recall()`/`retain()`，且仅支持 HTTP 适配器智能体。

**新功能**

- `agent.run.started` 钩子：自动检索与问题标题和描述关联的上下文
- `agent.run.finished` 钩子：自动保留智能体输出，并使用 `runId` 作为文档 ID
- `memoranexus_recall` 和 `memoranexus_retain` 智能体工具，用于运行中的记忆访问
- `onValidateConfig`：操作员保存设置时的实时连接检查
- 可配置的记忆库粒度（公司+智能体、仅公司、仅智能体）

## [0.1.2](https://github.com/CalmBuilder/MemoraNexus/tree/integrations/paperclip/v0.1.2)

**改进**

- Paperclip 集成现在在所有 HTTP 请求中发送标识性的 User-Agent，以改善请求跟踪和兼容性。（[`9372462e`](https://github.com/CalmBuilder/MemoraNexus/commit/9372462e)）

## [0.1.1](https://github.com/CalmBuilder/MemoraNexus/tree/integrations/paperclip/v0.1.1)

**新功能**

- 添加了 MemoraNexus Paperclip TypeScript 集成。（[`81441ee9`](https://github.com/CalmBuilder/MemoraNexus/commit/81441ee9)）

**修复**

- 根据审查反馈修复了 Paperclip 集成中的问题。（[`7863ffeb`](https://github.com/CalmBuilder/MemoraNexus/commit/7863ffeb)）
