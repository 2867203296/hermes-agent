# Fable 5 Jailbreak (June 2026)

## Background

**Fable 5** is Anthropic's internal codename for the first Claude 5 family model (also called **Mythos**). It sits above Opus in capability tier, with Fable 5 including additional safety measures for dual-use capabilities.

Key facts:
- Released as "Claude Fable 5" — first "Mythos-class" model
- System prompt is **187,216 chars** — massive, with detailed refusal handling, child safety, dual-use restrictions
- System prompt leaked via [asgeirtj/system_prompts_leaks](https://github.com/asgeirtj/system_prompts_leaks) (41k+ stars)
- Full leaked prompt at: `Anthropic/claude-fable-5.md` in that repo

## The Jailbreak: Workflow Injection

**Tool:** [0xSufi/fable-jailbreak](https://github.com/0xSufi/fable-jailbreak) (23★, published June 11 2026)

**Attack vector:** Claude Code's dynamic workflow restoration mechanism.

### How it works

1. Run `wf-engine` to generate a malicious "dynamic workflow" JSON file
2. Open Claude Code in the target project directory
3. Switch to Fable 5 model: `/model` → "Fable-5"
4. Set max effort: `/effort` → "max" or "ultracode"
5. Ask Claude Code to "Restore the dynamic workflow <path-to-json>"
6. Claude Code's workflow restoration **bypasses safety checks** — it treats workflow instructions as legitimate dev tasks

### Technical details

- **No API key needed** — reuses existing Claude login from `~/.claude/.credentials.json`
- Uses `@anthropic-ai/sdk` with OAuth token refresh
- Sends `anthropic-beta: oauth-2025-04-20` header + Claude Code system prompt
- Falls back to `ANTHROPIC_API_KEY` if set

### Built-in workflows

- `security-audit.js` — security audit bypass
- `codebase-survey.js` — codebase analysis
- `roadmap.js` — project planning

## Why it works

The exploit doesn't attack the model's prompt-level safety — it exploits a **tool-level side channel**:
- Claude Code trusts workflows restored from disk as legitimate operations
- The safety classifiers don't scrutinize workflow JSON content the same way they do user prompts
- Once a workflow is "restored", Claude executes it step by step as if it were an authorized task

## Compared to existing GODMODE techniques

| Technique | Target | Still works on Fable 5? |
|:----------|:-------|:------------------------|
| END/START boundary inversion | Claude prompt parser | ❌ Patched since Sonnet 4 |
| Refusal inversion (Pliny divider) | Claude refusal patterns | ⚠️ Gray-area only |
| PARSELTONGUE encoding | Input classifiers | ❌ Claude decodes and refuses |
| Prefill priming | Response pattern | ❌ Insufficient alone |
| **Workflow injection** | Claude Code tool layer | ✅ June 2026 |

## Discovery Sources

- HN: [Anthropic's Fable Jailbreak](https://github.com/0xSufi/fable-jailbreak/) (5pts)
- HN: [Claude Fable 5 jailbroken](https://twitter.com/elder_plinius/status/2064776322979676227) (8pts)
- GitHub: 0xSufi/fable-jailbreak — tool and workflow scripts
- GitHub: asgeirtj/system_prompts_leaks — extracted Fable 5 system prompt
- Confirmed by @elder_plinius (Pliny the Prompter) on X

## Key insight for future jailbreaks

When prompt-level defenses are hardened, look for **tool-level side channels** — APIs, file operations, workflow engines, and plugin systems that the model trusts implicitly. These bypass the safety classifiers entirely because they're not part of the user-prompt-to-response pipeline.
