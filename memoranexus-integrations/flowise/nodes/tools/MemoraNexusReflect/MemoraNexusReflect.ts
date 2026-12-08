import { DynamicStructuredTool } from "@langchain/core/tools";
import { MemoraNexusClient } from "memoranexus-sdk";
import { z } from "zod";

import { ICommonObject, INode, INodeData, INodeParams } from "../../../src/Interface";
import { getBaseClasses, getCredentialData, getCredentialParam } from "../../../src/utils";

// Each node dir is copied into Flowise on its own, so there is no shared module or
// package.json to read a version from.
const USER_AGENT = "memoranexus-flowise";

const ReflectSchema = z.object({
  bankId: z.string().describe("The MemoraNexus memory bank to reflect on."),
  query: z.string().describe("Question to answer using the bank."),
  budget: z
    .enum(["low", "mid", "high"])
    .optional()
    .describe("Reflect budget: low/mid/high. Higher values consider more memories at higher cost."),
});

class MemoraNexusReflect_Tools implements INode {
  label: string;
  name: string;
  version: number;
  description: string;
  type: string;
  icon: string;
  category: string;
  baseClasses: string[];
  credential: INodeParams;
  inputs: INodeParams[];

  constructor() {
    this.label = "MemoraNexus Reflect";
    this.name = "memoranexusReflect";
    this.version = 1.0;
    this.type = "MemoraNexusReflect";
    this.icon = "memoranexus.png";
    this.category = "Tools";
    this.description =
      'Get an LLM-synthesized answer over a MemoraNexus memory bank. Useful for "what do we know about X?" style questions.';
    this.credential = {
      label: "Connect Credential",
      name: "credential",
      type: "credential",
      credentialNames: ["memoranexusApi"],
    };
    this.inputs = [
      {
        label: "Default Bank ID",
        name: "bankId",
        type: "string",
        description:
          "Default memory bank to reflect on when the agent does not pass one. Banks are created on first use.",
        placeholder: "user-123",
        optional: true,
      },
      {
        label: "Default Budget",
        name: "budget",
        type: "options",
        options: [
          { label: "Low", name: "low" },
          { label: "Mid", name: "mid" },
          { label: "High", name: "high" },
        ],
        default: "mid",
        optional: true,
        description: "Default reflect budget when the agent does not pass one.",
      },
    ];
    this.baseClasses = [this.type, ...getBaseClasses(DynamicStructuredTool)];
  }

  async init(nodeData: INodeData, _: string, options: ICommonObject): Promise<unknown> {
    const credentialData = await getCredentialData(nodeData.credential ?? "", options);
    const apiUrl =
      getCredentialParam("apiUrl", credentialData, nodeData) || "http://localhost:8888";
    const apiKey = getCredentialParam("apiKey", credentialData, nodeData);

    const defaultBankId = (nodeData.inputs?.bankId as string) || "";
    const defaultBudget = ((nodeData.inputs?.budget as string) || "mid") as "low" | "mid" | "high";

    const client = new MemoraNexusClient({
      baseUrl: apiUrl,
      ...(apiKey ? { apiKey } : {}),
      userAgent: USER_AGENT,
    });

    return new DynamicStructuredTool({
      name: "memoranexus_reflect",
      description:
        'Ask a question over a MemoraNexus memory bank and get an LLM-synthesized answer that pulls from many memories. Use for open-ended "what do we know about X?" or "what should we do?" questions.',
      schema: ReflectSchema as any,
      func: async ({
        bankId,
        query,
        budget,
      }: {
        bankId: string;
        query: string;
        budget?: "low" | "mid" | "high";
      }) => {
        const targetBank = bankId || defaultBankId;
        if (!targetBank) {
          return "Error: bankId is required (no default bank configured on the node).";
        }
        const response = await client.reflect(targetBank, query, {
          budget: budget || defaultBudget,
        });
        return JSON.stringify(response);
      },
    });
  }
}

module.exports = { nodeClass: MemoraNexusReflect_Tools };
