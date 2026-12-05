"use strict";

const { baseUrl, DEFAULT_API_URL } = require("./utils");

/**
 * Custom API-key authentication.
 *
 * Mirrors the n8n `memoranexusApi` credential: an API key plus an optional base
 * URL (a local example by default, overridable for your deployment). The key is
 * sent as a Bearer token by the shared `beforeRequest` middleware; the `test`
 * call below exercises the credential against a real authenticated endpoint.
 */

// `limit=1`: the call only has to prove the key authenticates, so don't pull a
// full page of banks on every credential test.
const test = (z, bundle) =>
  z.request({ url: `${baseUrl(bundle)}/v1/default/banks`, params: { limit: 1 } });

const connectionLabel = (z, bundle) => {
  const host = ((bundle.authData && bundle.authData.apiUrl) || DEFAULT_API_URL).replace(
    /^https?:\/\//,
    ""
  );
  return `MemoraNexus (${host})`;
};

module.exports = {
  type: "custom",
  test,
  connectionLabel,
  fields: [
    {
      key: "apiKey",
      label: "API Key",
      type: "password",
      // Optional so you can connect to a self-hosted instance running without
      // auth (leave blank); an operator-configured authenticated deployment may
      // instead require a key.
      required: false,
      helpText:
        "Your server API key, if authentication is enabled. Obtain it from your server operator; no managed cloud is configured.",
    },
    {
      key: "apiUrl",
      label: "API URL",
      type: "string",
      required: false,
      default: DEFAULT_API_URL,
      helpText:
        "API URL of a server you operate. Hosted Zapier must be able to reach it; localhost refers to the Zapier runtime.",
    },
  ],
};
