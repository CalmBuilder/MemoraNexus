import { Fragment } from "preact";
import { useEffect, useRef, useState } from "preact/hooks";
import { api, forgetToken, pn, profileParam, syncProfileUrl, tabParam } from "./api.js";
import { ServicePanel } from "./service-panel.jsx";
import { LOCALE_KEY, formatError, formatHealth, initialLocale, translate } from "./i18n.js";

const TABS = [
  { id: "quick" },
  { id: "config" },
  { id: "files" },
  { id: "logs" },
];

const escHtml = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");

// Highlight active KEY=value lines; dim comments/blanks.
function envHighlight(text) {
  return text
    .split("\n")
    .map((line) => {
      const t = line.trim();
      if (t === "") return "<span></span>";
      if (t.startsWith("#")) return `<span class="l-off">${escHtml(line)}</span>`;
      const eq = line.indexOf("=");
      if (eq > 0)
        return (
          `<span class="l-on"><span class="k">${escHtml(line.slice(0, eq))}</span>` +
          `<span class="eq">=</span>${escHtml(line.slice(eq + 1))}</span>`
        );
      return `<span class="l-on">${escHtml(line)}</span>`;
    })
    .join("\n");
}

export function App() {
  const [locale, setLocale] = useState(initialLocale);
  const t = (key, args) => translate(locale, key, args);
  const changeLocale = (nextLocale) => {
    // Persist during the change event so an immediate refresh cannot lose it.
    document.documentElement.lang = nextLocale;
    document.title = `MemoraNexus — ${translate(nextLocale, "title")}`;
    try { localStorage.setItem(LOCALE_KEY, nextLocale); } catch { /* Storage may be disabled. */ }
    setLocale(nextLocale);
  };
  const [version, setVersion] = useState("");
  const [noAuth, setNoAuth] = useState(false);
  const [providers, setProviders] = useState([]);
  const [profiles, setProfiles] = useState([]);
  const [current, setCurrent] = useState(null); // "" = default, null = none
  const [tab, setTab] = useState("quick");
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState({ text: "", kind: "" });

  // Quick-config form
  const [cfg, setCfg] = useState(null);
  const [form, setForm] = useState({ provider: "", apiKey: "", model: "", apiPort: "", uiPort: "", apiVersion: "", cpVersion: "" });

  // status / health
  const [daemonRunning, setDaemonRunning] = useState(false);
  const [uiRunning, setUiRunning] = useState(false);
  const [daemonText, setDaemonText] = useState(null);
  const [uiText, setUiText] = useState(null);
  const [health, setHealth] = useState({ api_ok: false, api_detail: "", ui_ok: false });
  const [paths, setPaths] = useState(null);

  // env editor + logs
  const [envText, setEnvText] = useState("");
  const [envPath, setEnvPath] = useState("");
  const [envMsg, setEnvMsg] = useState({ text: "", kind: "" });
  const [envEffective, setEnvEffective] = useState(true); // show only active KEY=value lines
  const [logText, setLogText] = useState("");
  const [logPlaceholder, setLogPlaceholder] = useState("");
  const [logPath, setLogPath] = useState("");
  const [logLines, setLogLines] = useState(200);
  const [logAuto, setLogAuto] = useState(true);
  const [logSource, setLogSource] = useState("daemon"); // "daemon" (API) or "ui" (control plane)

  const busyRef = useRef(false);
  busyRef.current = busy;
  const envPre = useRef(null);
  const envArea = useRef(null);

  const onUnauthorized = (e) => {
    if (e && e.unauthorized) {
      forgetToken();
      setNoAuth(true);
      return true;
    }
    return false;
  };

  // ----- data loads ----------------------------------------------------
  async function loadProfiles() {
    const { profiles } = await api("GET", "/api/profiles");
    setProfiles(profiles);
    return profiles;
  }

  async function selectProfile(name) {
    setCurrent(name);
    syncProfileUrl(name);
    setMsg({ text: "", kind: "" });
    setCfg(null);
    setPaths(null);
    setEnvText("");
    try {
      const [cfgv, pathsv, env] = await Promise.all([
        api("GET", `/api/profiles/${pn(name)}/config`),
        api("GET", `/api/profiles/${pn(name)}/paths`),
        api("GET", `/api/profiles/${pn(name)}/env`),
      ]);
      setCfg(cfgv);
      setForm({
        provider: cfgv.provider || (providers[0] && providers[0].id) || "openai",
        apiKey: "",
        model: cfgv.model || "",
        apiPort: String(cfgv.api_port),
        uiPort: cfgv.ui_port_is_default ? "" : String(cfgv.ui_port),
        apiVersion: cfgv.api_version || "",
        cpVersion: cfgv.cp_version || "",
      });
      setPaths(pathsv);
      setEnvText(env.content);
      setEnvPath(env.path);
      setEnvMsg({ text: "", kind: "" });
      return true;
    } catch (e) {
      if (!onUnauthorized(e)) setMsg({ text: e.message, kind: "err" });
      return false;
    }
  }

  async function loadLogs(name = current) {
    if (name === null) return;
    try {
      const r = await api("GET", `/api/profiles/${pn(name)}/logs?lines=${logLines}&source=${logSource}`);
      setLogPath(r.path);
      setLogText(r.exists ? r.content || "" : "");
      setLogPlaceholder(r.exists ? "emptyLog" : "noLog");
    } catch (e) {
      if (!onUnauthorized(e)) { setLogText(e.message); setLogPlaceholder("error"); }
    }
  }

  async function refreshHealth(name = current) {
    if (name === null || busyRef.current) return;
    try {
      const h = await api("GET", `/api/profiles/${pn(name)}/health`);
      setHealth(h);
      setDaemonRunning(h.api_ok);
      setUiRunning(h.ui_ok);
      setDaemonText(h.api_ok ? "running" : "stopped");
      setUiText(h.ui_ok ? "running" : "stopped");
    } catch (e) {
      onUnauthorized(e);
    }
  }

  // ----- actions -------------------------------------------------------
  function keyPayload() {
    if (form.apiKey) return form.apiKey;
    return cfg && cfg.has_api_key ? "__unchanged__" : "";
  }

  async function save() {
    setMsg({ text: "saving", kind: "" });
    try {
      await api("POST", `/api/profiles/${pn(current)}/config`, {
        provider: form.provider,
        api_key: keyPayload(),
        model: form.model.trim(),
        api_port: form.apiPort.trim(),
        ui_port: form.uiPort.trim(),
        api_version: form.apiVersion.trim(),
        cp_version: form.cpVersion.trim(),
      });
      if (await selectProfile(current)) setMsg({ text: "saved", kind: "ok" });
      loadProfiles();
    } catch (e) {
      if (!onUnauthorized(e)) setMsg({ text: e.message, kind: "err" });
    }
  }

  async function saveEnv() {
    setEnvMsg({ text: "saving", kind: "" });
    try {
      await api("POST", `/api/profiles/${pn(current)}/env`, { content: envText });
      setEnvMsg({ text: "saved", kind: "ok" });
      loadProfiles();
    } catch (e) {
      if (!onUnauthorized(e)) setEnvMsg({ text: e.message, kind: "err" });
    }
  }

  async function daemonAction(action) {
    setBusy(true);
    setLogSource("daemon");
    setTab("logs"); // jump to the daemon log so the user can watch it
    setDaemonText({ start: "starting", stop: "stopping", restart: "restarting" }[action] || "working");
    try {
      const r = await api("POST", `/api/profiles/${pn(current)}/daemon/${action}`);
      setDaemonRunning(r.running);
      setDaemonText(r.running ? "running" : "stopped");
      if (!r.ok) setMsg({ text: r.message, kind: "err" });
    } catch (e) {
      if (!onUnauthorized(e)) setMsg({ text: e.message, kind: "err" });
    } finally {
      setBusy(false);
      loadProfiles();
      loadLogs();
    }
  }

  async function cpAction(action) {
    setBusy(true);
    setLogSource("ui");
    setTab("logs"); // jump to the control-plane log so the user can see why it starts/fails
    setUiText({ start: "starting", stop: "stopping", restart: "restarting" }[action] || "working");
    try {
      const u = await api("POST", `/api/profiles/${pn(current)}/ui/${action}`);
      setUiRunning(u.running);
      setUiText(u.running ? "running" : "stopped");
    } catch (e) {
      if (!onUnauthorized(e)) setMsg({ text: e.message, kind: "err" });
    } finally {
      setBusy(false);
      loadProfiles();
      refreshHealth();
    }
  }

  async function deleteProfile() {
    if (!current) return; // default profile isn't deletable
    if (!confirm(t("deleteConfirm", { name: current })))
      return;
    setBusy(true);
    try {
      const r = await api("POST", `/api/profiles/${pn(current)}/delete`);
      if (!r.ok) {
        setMsg({ text: r.message, kind: "err" });
        return;
      }
      setCurrent(null);
      history.replaceState(null, "", location.pathname);
      loadProfiles();
    } catch (e) {
      if (!onUnauthorized(e)) setMsg({ text: e.message, kind: "err" });
    } finally {
      setBusy(false);
    }
  }

  // ----- effects -------------------------------------------------------
  useEffect(() => {
    document.documentElement.lang = locale;
    document.title = `MemoraNexus — ${t("title")}`;
    try { localStorage.setItem(LOCALE_KEY, locale); } catch { /* Storage may be disabled. */ }
  }, [locale]);

  // Boot: health (version), providers, profiles, optional deep-link.
  useEffect(() => {
    (async () => {
      try {
        const h = await fetch("/api/health").then((r) => r.json());
        setVersion("v" + h.version);
        const { providers } = await api("GET", "/api/providers");
        setProviders(providers);
        const list = await loadProfiles();
        if (profileParam !== null) {
          const internal = profileParam === "default" ? "" : profileParam;
          if (list.some((p) => p.name === internal)) {
            await selectProfile(internal);
            if (tabParam && TABS.some((t) => t.id === tabParam)) setTab(tabParam);
          }
        }
      } catch (e) {
        if (!onUnauthorized(e)) setMsg({ text: e.message, kind: "err" });
      }
    })();
  }, []);

  // Health poll for the selected profile (every 4s).
  useEffect(() => {
    if (current === null) return;
    refreshHealth(current);
    const id = setInterval(() => refreshHealth(current), 4000);
    return () => clearInterval(id);
  }, [current]);

  // Log tail poll while the Logs tab is open.
  useEffect(() => {
    if (current === null || tab !== "logs") return;
    loadLogs(current);
    if (!logAuto) return;
    const id = setInterval(() => loadLogs(current), 2000);
    return () => clearInterval(id);
  }, [current, tab, logAuto, logLines, logSource]);

  // Keep the highlight layer scroll-synced with the textarea.
  const syncEnvScroll = () => {
    if (envPre.current && envArea.current) {
      envPre.current.scrollTop = envArea.current.scrollTop;
      envPre.current.scrollLeft = envArea.current.scrollLeft;
    }
  };

  // ----- render --------------------------------------------------------
  const defaultVer = version.replace(/^v/, "") || t("embedDefault");
  const displayMessage = (value) => !value.text ? "" : value.kind === "err" ? formatError(locale, value.text) : t(value.text);
  // "Effective only" shows just active KEY=value lines (read-only); the full
  // envText is preserved for editing/saving when the toggle is off.
  const envDisplay = envEffective
    ? envText.split("\n").filter((l) => l.trim() && !l.trim().startsWith("#")).join("\n")
    : envText;

  if (noAuth) {
    return (
      <Fragment>
        <AppBar version={version} locale={locale} setLocale={changeLocale} t={t} />
        <div class="banner">
          {t("noToken")} <code>memoranexus-embed control start</code>
        </div>
      </Fragment>
    );
  }

  return (
    <Fragment>
      <AppBar version={version} locale={locale} setLocale={changeLocale} t={t} />
      <div class="shell">
        <aside class="sidebar">
          <div class="sect">{t("profiles")}</div>
          <ul class="profiles">
            {profiles.map((p) => (
              <li
                key={p.name}
                class={p.name === current ? "sel" : ""}
                onClick={() => selectProfile(p.name)}
                ref={(el) => p.name === current && el && el.scrollIntoView({ block: "nearest" })}
              >
                <span class={"dot " + (p.daemon_running ? "on" : "off")} />
                <span class="nm">{p.name ? p.display_name : t("defaultProfile")}</span>
                {p.is_active && <span class="badge">{t("active")}</span>}
              </li>
            ))}
          </ul>
        </aside>

        <main class="content">
          {current === null ? (
            <div class="empty" role={msg.text ? "status" : undefined}>{msg.text ? displayMessage(msg) : t("selectProfile")}</div>
          ) : (
            <Fragment>
              <div class="chead">
                <div class="chead-row">
                  <span class="ptitle grad-text">{cfg ? (current ? cfg.display_name : t("defaultProfile")) : ""}</span>
                  <span style="margin-left:auto" />
                  {current !== "" && (
                    <button class="ghost danger" disabled={busy} onClick={deleteProfile}>
                      {t("deleteProfile")}
                    </button>
                  )}
                </div>
                <div class="services">
                  <ServicePanel
                    title={t("api")}
                    running={daemonRunning}
                    statusText={daemonText ? t(daemonText) : "—"}
                    healthOk={health.api_ok}
                    url={paths && paths.daemon_url}
                    detail={health.api_ok ? formatHealth(locale, health.api_detail) : t("unreachable")}
                    busy={busy}
                    onStart={() => daemonAction("start")}
                    onRestart={() => daemonAction("restart")}
                    onStop={() => daemonAction("stop")}
                    t={t}
                  />
                  <ServicePanel
                    title={t("controlPlane")}
                    running={uiRunning}
                    statusText={uiText ? t(uiText) : "—"}
                    healthOk={health.ui_ok}
                    url={paths && paths.ui_url}
                    detail=""
                    busy={busy}
                    onStart={() => cpAction("start")}
                    onRestart={() => cpAction("restart")}
                    onStop={() => cpAction("stop")}
                    t={t}
                  />
                </div>
              </div>

              <div class="tabs">
                {TABS.map((item) => (
                  <div key={item.id} class={"tab " + (tab === item.id ? "active " : "") + (tab === item.id ? "grad-text" : "")} onClick={() => setTab(item.id)}>
                    {t(item.id)}
                  </div>
                ))}
              </div>

              {msg.text && <div class={"msg " + msg.kind} role="status" style="padding: 0 30px">{displayMessage(msg)}</div>}

              {tab === "quick" && cfg && (
                <div class="panel narrow">
                  <label>
                    {t("provider")}
                    <select value={form.provider} onChange={(e) => setForm({ ...form, provider: e.target.value })}>
                      {providers.map((p) => (
                        <option key={p.id} value={p.id}>
                          {locale === "zh-CN" ? p.label.replace("(local)", `（${t("localProvider")}）`) : p.label}
                        </option>
                      ))}
                    </select>
                  </label>
                  <label>
                    {t("apiKey")}
                    <input
                      type="password"
                      autocomplete="off"
                      value={form.apiKey}
                      onInput={(e) => setForm({ ...form, apiKey: e.target.value })}
                    />
                    <span class="hint">
                      {cfg.has_api_key ? t("keyStored", { masked: cfg.api_key_masked }) : t("noKey")}
                    </span>
                  </label>
                  <label>
                    {t("model")} <span class="hint">({t("providerDefaultHint")})</span>
                    <input type="text" autocomplete="off" placeholder={t("providerDefault")} value={form.model} onInput={(e) => setForm({ ...form, model: e.target.value })} />
                  </label>
                  <div class="ports">
                    <label>
                      {t("apiPort")}
                      <input type="number" value={form.apiPort} onInput={(e) => setForm({ ...form, apiPort: e.target.value })} />
                    </label>
                    <label>
                      {t("uiPort")} <span class="hint">({t("uiPortHint")})</span>
                      <input type="number" placeholder={String(cfg.ui_port)} value={form.uiPort} onInput={(e) => setForm({ ...form, uiPort: e.target.value })} />
                    </label>
                  </div>
                  <div class="ports">
                    <label>
                      {t("apiVersion")} <span class="hint">({t("blankDefault", { value: defaultVer })})</span>
                      <input type="text" autocomplete="off" placeholder={defaultVer} value={form.apiVersion} onInput={(e) => setForm({ ...form, apiVersion: e.target.value })} />
                    </label>
                    <label>
                      {t("cpVersion")} <span class="hint">({t("blankDefault", { value: defaultVer })})</span>
                      <input type="text" autocomplete="off" placeholder={defaultVer} value={form.cpVersion} onInput={(e) => setForm({ ...form, cpVersion: e.target.value })} />
                    </label>
                  </div>
                  <div class="row">
                    <button onClick={save} disabled={busy}>
                      {t("save")}
                    </button>
                  </div>
                </div>
              )}

              {tab === "config" && (
                <div class="panel">
                  <div class="note">
                    {t("configIntro")} <code>{envPath}</code> {t("configSecret")} <code>KEY=value</code> {t("configEnd")}
                  </div>
                  <label class="row" style="margin-bottom:12px; color:var(--color-muted); font-size:12px">
                    <input type="checkbox" style="width:auto" checked={envEffective} onChange={(e) => setEnvEffective(e.target.checked)} /> {t("effectiveOnly")}
                  </label>
                  <div class="env-editor">
                    <pre class="env-hl" ref={envPre} aria-hidden="true" dangerouslySetInnerHTML={{ __html: envHighlight(envDisplay) }} />
                    <textarea
                      ref={envArea}
                      spellcheck={false}
                      aria-label={t("rawConfig")}
                      readOnly={envEffective}
                      value={envDisplay}
                      onInput={(e) => setEnvText(e.target.value)}
                      onScroll={syncEnvScroll}
                    />
                  </div>
                  <div class="row" style="margin-top:12px">
                    <button class="ghost" onClick={() => selectProfile(current)}>
                      {t("reload")}
                    </button>
                    {!envEffective && (
                      <button onClick={saveEnv} disabled={busy}>
                        {t("saveEnv")}
                      </button>
                    )}
                  </div>
                  {envEffective && <div class="hint" style="margin-top:8px">{t("readOnly")}</div>}
                  <div class={"msg " + envMsg.kind}>{displayMessage(envMsg)}</div>
                </div>
              )}

              {tab === "files" && paths && (
                <div class="panel">
                  <div class="note">
                    {t("filesNote")}
                  </div>
                  <dl class="files">
                    {[
                      [t("port"), String(paths.port)],
                      [t("configFile"), paths.config_path],
                      [t("daemonLog"), paths.log_path],
                      [t("lockFile"), paths.lock_path],
                      [t("databaseUrl"), paths.database_url],
                      [t("databaseDir"), paths.database_path || "—"],
                      [t("daemonUrl"), paths.daemon_url],
                      [t("controlPlaneUrl"), paths.ui_url],
                    ].map(([k, v]) => (
                      <Fragment key={k}>
                        <dt>{k}</dt>
                        <dd>{v}</dd>
                      </Fragment>
                    ))}
                  </dl>
                </div>
              )}

              {tab === "logs" && (
                <div class="panel">
                  <div class="row" style="margin-bottom:12px">
                    <select style="width:auto" value={logSource} onChange={(e) => setLogSource(e.target.value)}>
                      <option value="daemon">{t("apiDaemon")}</option>
                      <option value="ui">{t("controlPlane")}</option>
                    </select>
                    <label class="row" style="margin:0; color:var(--color-muted); font-size:12px">
                      <input type="checkbox" style="width:auto" checked={logAuto} onChange={(e) => setLogAuto(e.target.checked)} /> {t("autoRefresh")}
                    </label>
                    <select style="width:auto" value={logLines} onChange={(e) => setLogLines(Number(e.target.value))}>
                      <option value={100}>{t("lineCount", { count: 100 })}</option>
                      <option value={200}>{t("lineCount", { count: 200 })}</option>
                      <option value={500}>{t("lineCount", { count: 500 })}</option>
                    </select>
                    <button class="ghost" onClick={() => loadLogs()}>
                      {t("refresh")}
                    </button>
                    <span class="hint">{logPath}</span>
                  </div>
                  <pre class="logs">{logPlaceholder === "error" ? formatError(locale, logText) : logText || (logPlaceholder ? t(logPlaceholder) : "—")}</pre>
                </div>
              )}
            </Fragment>
          )}
        </main>
      </div>
    </Fragment>
  );
}

function AppBar({ version, locale, setLocale, t }) {
  return (
    <div class="appbar">
      <img src="./memoranexus-logo.svg" alt="MemoraNexus" />
      <span class="title grad-text">{t("title")}</span>
      <span class="ver">{version}</span>
      <label class="language-selector">
        <span class="sr-only">{t("language")}</span>
        <select aria-label={t("language")} value={locale} onChange={(e) => setLocale(e.target.value)}>
          <option value="zh-CN" lang="zh-CN">简体中文</option>
          <option value="en" lang="en">English</option>
        </select>
      </label>
    </div>
  );
}
