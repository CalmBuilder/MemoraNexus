// The control center is a local, offline-capable SPA. Persist only the user's
// language choice; no browser or backend locale is required.
export const LOCALE_KEY = "memoranexus_embed_locale";

const messages = {
  "zh-CN": {
    title: "嵌入式控制中心", language: "语言", profiles: "配置方案", active: "当前", defaultProfile: "默认配置",
    quick: "快速配置", config: "配置文件", files: "文件", logs: "日志", selectProfile: "请从左侧选择一个配置方案。",
    noToken: "尚无访问令牌。请先通过命令行打开一次控制中心，之后即可收藏并访问此地址：",
    deleteProfile: "删除配置方案", deleteConfirm: "确定删除配置方案“{name}”吗？这会停止其服务并删除配置和日志，无法撤销。",
    api: "API", controlPlane: "管理界面", running: "运行中", stopped: "已停止", starting: "正在启动…", stopping: "正在停止…", restarting: "正在重启…", working: "正在处理…", unreachable: "无法连接",
    start: "启动", restart: "重启", stop: "停止", provider: "模型提供方", apiKey: "API 密钥", keyStored: "已保存密钥（{masked}），留空则保持不变。", noKey: "尚未保存密钥。",
    model: "模型", providerDefaultHint: "留空使用提供方默认值", providerDefault: "提供方默认值", apiPort: "API 端口", uiPort: "管理界面端口", uiPortHint: "留空则使用 API 端口 + 10000", apiVersion: "API 版本", cpVersion: "管理界面版本", blankDefault: "留空使用 {value}", embedDefault: "嵌入式默认版本", save: "保存", saving: "正在保存…", saved: "已保存，请重启服务以应用更改。",
    configIntro: "当前配置文件：", configSecret: "其中以明文保存 API 密钥。有效的", configEnd: "行会高亮显示，注释会变暗。保存后请重启服务。", effectiveOnly: "仅显示有效配置（隐藏注释和空行）", rawConfig: "配置文件内容", reload: "重新加载", saveEnv: "保存 .env", readOnly: "当前为只读视图；取消勾选“仅显示有效配置”后可编辑原文件。",
    filesNote: "此配置方案在本机的配置文件、日志、锁文件、数据库目录和服务地址。", port: "端口", configFile: "配置文件（.env）", daemonLog: "API 日志", lockFile: "锁文件", databaseUrl: "数据库连接地址", databaseDir: "数据库目录", daemonUrl: "API 地址", controlPlaneUrl: "管理界面地址",
    apiDaemon: "API 服务", autoRefresh: "自动刷新", lineCount: "{count} 行", refresh: "刷新", emptyLog: "（日志为空）", noLog: "（尚无日志文件）",
    error: "操作失败：{detail}", networkError: "网络连接失败，请检查控制中心是否运行。", providerRequired: "请选择模型提供方。", notFound: "请求的内容不存在。", startFailed: "服务启动失败，请查看日志。", stopFailed: "服务停止失败。", restartStopFailed: "重启前停止服务失败。", deleteApiFailed: "停止 API 失败，未删除配置方案。", deleteUiFailed: "停止管理界面失败，未删除配置方案。", defaultDeleteFailed: "默认配置方案不能删除。", httpError: "请求失败（HTTP {status}）。",
    healthy: "健康", dbConnected: "数据库已连接", ok: "正常", localProvider: "本地",
  },
  en: {
    title: "Embed Control Center", language: "Language", profiles: "Profiles", active: "active", defaultProfile: "default",
    quick: "Quick config", config: "Configuration", files: "Files", logs: "Logs", selectProfile: "Select a profile from the left to view and edit it.",
    noToken: "No access token yet. Open the control center once from the CLI; afterward you can bookmark this URL:",
    deleteProfile: "Delete profile", deleteConfirm: 'Delete profile "{name}"? This stops its daemon and removes its config and logs. This cannot be undone.',
    api: "API", controlPlane: "Control plane", running: "Running", stopped: "Stopped", starting: "Starting…", stopping: "Stopping…", restarting: "Restarting…", working: "Working…", unreachable: "unreachable",
    start: "Start", restart: "Restart", stop: "Stop", provider: "Provider", apiKey: "API key", keyStored: "A key is stored ({masked}). Leave blank to keep it.", noKey: "No key stored yet.",
    model: "Model", providerDefaultHint: "blank = provider default", providerDefault: "provider default", apiPort: "API port", uiPort: "UI port", uiPortHint: "blank = API + 10000", apiVersion: "API version", cpVersion: "Control plane version", blankDefault: "blank = {value}", embedDefault: "embed default", save: "Save", saving: "Saving…", saved: "Saved. Restart the daemon to apply.",
    configIntro: "The profile's", configSecret: "contains your API key in plaintext. Active", configEnd: "lines are highlighted; comments are dimmed. Save, then restart the daemon to apply.", effectiveOnly: "Effective only (hide comments & blank lines)", rawConfig: "Configuration file contents", reload: "Reload", saveEnv: "Save .env", readOnly: "Read-only view — uncheck ‘Effective only’ to edit the raw file.",
    filesNote: "On-disk locations and URLs for this profile — its config file, daemon log, lock file, local pg0 database directory, and the daemon / control-plane addresses.", port: "Port", configFile: "Config (.env)", daemonLog: "Daemon log", lockFile: "Lock file", databaseUrl: "Database URL", databaseDir: "Database dir", daemonUrl: "Daemon URL", controlPlaneUrl: "Control plane",
    apiDaemon: "API (daemon)", autoRefresh: "auto-refresh", lineCount: "{count} lines", refresh: "Refresh", emptyLog: "(empty)", noLog: "(no log file yet)",
    error: "Operation failed: {detail}", networkError: "Network connection failed. Check that the control center is running.", providerRequired: "A provider is required.", notFound: "The requested resource was not found.", startFailed: "Failed to start the daemon — check the logs.", stopFailed: "Failed to stop the daemon.", restartStopFailed: "Failed to stop the daemon for restart.", deleteApiFailed: "Failed to stop the daemon; the profile was not deleted.", deleteUiFailed: "Failed to stop the control plane UI; the profile was not deleted.", defaultDeleteFailed: "The default profile cannot be deleted.", httpError: "Request failed (HTTP {status}).",
    healthy: "healthy", dbConnected: "db connected", ok: "ok", localProvider: "local",
  },
};

export function initialLocale() {
  try {
    return localStorage.getItem(LOCALE_KEY) === "en" ? "en" : "zh-CN";
  } catch {
    return "zh-CN";
  }
}

export function translate(locale, key, args = {}) {
  const template = messages[locale]?.[key] ?? messages.en[key] ?? key;
  return template.replace(/\{(\w+)\}/g, (_, name) => String(args[name] ?? ""));
}

export function formatError(locale, detail) {
  const value = String(detail || "");
  const known = {
    "provider is required": "providerRequired",
    "not found": "notFound",
    "Failed to start daemon — check the logs.": "startFailed",
    "Failed to stop daemon.": "stopFailed",
    "Failed to stop daemon for restart.": "restartStopFailed",
    "Failed to stop the daemon; the profile was not deleted.": "deleteApiFailed",
    "Failed to stop the control plane UI; the profile was not deleted.": "deleteUiFailed",
    "The default profile cannot be deleted.": "defaultDeleteFailed",
  };
  if (known[value]) return translate(locale, known[value]);
  if (/^(failed to fetch|networkerror|load failed)/i.test(value)) return translate(locale, "networkError");
  const status = value.match(/^HTTP\s+(\d+)$/i);
  if (status) return translate(locale, "httpError", { status: status[1] });
  // Retain unknown server details for diagnosis instead of inventing a translation.
  return translate(locale, "error", { detail: value });
}

export function formatHealth(locale, detail) {
  if (!detail || locale === "en") return detail;
  if (detail === "unreachable") return translate(locale, "unreachable");
  if (detail === "healthy · db connected") return `${translate(locale, "healthy")} · ${translate(locale, "dbConnected")}`;
  if (detail === "ok") return translate(locale, "ok");
  return detail;
}
