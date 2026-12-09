import type {
  IAuthenticateGeneric,
  ICredentialTestRequest,
  ICredentialType,
  INodeProperties,
} from "n8n-workflow";

/**
 * Credentials for the MemoraNexus memory API.
 *
 * The default is a local example. Set the URL to a server reachable from n8n;
 * no managed MemoraNexus cloud is currently configured.
 */
export class MemoraNexusApi implements ICredentialType {
  name = "memoranexusApi";
  displayName = "MemoraNexus API";
  documentationUrl =
    "https://github.com/CalmBuilder/MemoraNexus/blob/main/memoranexus-docs/docs/developer/api/quickstart.mdx";
  properties: INodeProperties[] = [
    {
      displayName: "API URL",
      name: "apiUrl",
      type: "string",
      default: "http://localhost:8888",
      description:
        "API URL of a server you operate, reachable from n8n. localhost refers to the n8n host or container.",
      required: true,
    },
    {
      displayName: "API Key",
      name: "apiKey",
      type: "string",
      typeOptions: { password: true },
      default: "",
      description:
        "Optional bearer token if your deployment requires one. The default server has no account authentication.",
    },
  ];

  authenticate: IAuthenticateGeneric = {
    type: "generic",
    properties: {
      headers: {
        Authorization: '={{ $credentials.apiKey ? "Bearer " + $credentials.apiKey : "" }}',
        // Applied to every request made with this credential, so the node needs no header of
        // its own. No version: the source and compiled files sit at different depths from
        // package.json, so there is no single relative path to read it from.
        "User-Agent": "memoranexus-n8n",
      },
    },
  };

  // Test connectivity to the configured server.
  test: ICredentialTestRequest = {
    request: {
      baseURL: "={{ $credentials.apiUrl }}",
      url: "/health",
      method: "GET",
    },
  };
}
