#!/usr/bin/env node
/** GitHub Copilot CLI agentStop hook — shared MemoraNexus transcript retention lifecycle. */
import { runHarnessRetain } from "./harness/hook-lifecycle";

void runHarnessRetain("copilot-cli");
