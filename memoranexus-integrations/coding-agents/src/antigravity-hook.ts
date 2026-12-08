#!/usr/bin/env node
/** Antigravity CLI PreInvocation hook. It obtains the current user task from the documented
 * transcriptPath payload and injects MemoraNexus context as a system message that stays in the conversation. */
import { runHarnessPrompt } from "./harness/hook-lifecycle";

void runHarnessPrompt("antigravity-cli");
