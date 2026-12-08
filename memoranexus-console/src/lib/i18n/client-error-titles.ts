import { defaultLocale, resolveSavedLocale, type Locale } from "@/i18n/config";

type ErrorKind = "client" | "server" | "api" | "network";

// Kept small so the shared API client does not bundle every full message file.
const titles: Record<Locale, Record<ErrorKind, string>> = {
  en: {
    client: "Client Error",
    server: "Server Error",
    api: "API Error",
    network: "Network Error",
  },
  "zh-CN": { client: "请求错误", server: "服务器错误", api: "接口错误", network: "网络错误" },
  "zh-TW": { client: "請求錯誤", server: "伺服器錯誤", api: "介面錯誤", network: "網路錯誤" },
  "yue-Hant": { client: "請求錯誤", server: "伺服器錯誤", api: "介面錯誤", network: "網絡錯誤" },
  es: {
    client: "Error de solicitud",
    server: "Error del servidor",
    api: "Error de API",
    network: "Error de red",
  },
  fr: {
    client: "Erreur de requête",
    server: "Erreur du serveur",
    api: "Erreur API",
    network: "Erreur réseau",
  },
  de: {
    client: "Anfragefehler",
    server: "Serverfehler",
    api: "API-Fehler",
    network: "Netzwerkfehler",
  },
  pt: {
    client: "Erro de solicitação",
    server: "Erro do servidor",
    api: "Erro de API",
    network: "Erro de rede",
  },
  ja: {
    client: "リクエストエラー",
    server: "サーバーエラー",
    api: "API エラー",
    network: "ネットワークエラー",
  },
  ko: { client: "요청 오류", server: "서버 오류", api: "API 오류", network: "네트워크 오류" },
};

export function clientErrorTitle(kind: ErrorKind): string {
  const htmlLocale = typeof document === "undefined" ? undefined : document.documentElement?.lang;
  const pathLocale =
    typeof window === "undefined" ? undefined : window.location?.pathname?.split("/")[1];
  const locale = resolveSavedLocale(htmlLocale || pathLocale || defaultLocale);
  return titles[locale][kind];
}
