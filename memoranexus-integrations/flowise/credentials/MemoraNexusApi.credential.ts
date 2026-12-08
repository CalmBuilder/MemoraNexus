import { INodeParams, INodeCredential } from "../src/Interface";

class MemoraNexusApi implements INodeCredential {
  label: string;
  name: string;
  version: number;
  description: string;
  inputs: INodeParams[];

  constructor() {
    this.label = "MemoraNexus API";
    this.name = "memoranexusApi";
    this.version = 1.0;
    this.description =
      "Connection settings for a MemoraNexus server you operate.";
    this.inputs = [
      {
        label: "API URL",
        name: "apiUrl",
        type: "string",
        default: "http://localhost:8888",
        description:
          "Server URL, defaulting to http://localhost:8888. Use an address reachable from Flowise; localhost refers to the Flowise host or container.",
      },
      {
        label: "API Key",
        name: "apiKey",
        type: "password",
        description:
          "API key if your server requires one. Leave blank only when your server does not require authentication.",
        optional: true,
      },
    ];
  }
}

module.exports = { credClass: MemoraNexusApi };
