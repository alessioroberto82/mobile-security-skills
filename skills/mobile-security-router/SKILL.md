---
name: mobile-security-router
description: Single entry point for mobile security reviews, run explicitly. Picks the right skills (this plugin's MASVS skills and OWASP's mobile-code-review when available) for a PR, a whole app, one MASVS category, a threat model or developer guidance, and returns one merged report in OWASP finding format.
disable-model-invocation: true
allowed-tools:
  - Read
  - Glob
  - Grep
  - Bash
  - Skill
---

# Mobile Security Router

Analyze the codebase at: `$ARGUMENTS`

Decide which skills to run for this request, run them, and return ONE merged report in the finding format below. Do not explain the routing beyond the "Reviewed with" line.

## Skill names

In Claude Code this plugin's skills are namespaced: `mobile-security-skills:crypto-review`. In Codex they are bare: `crypto-review`. OWASP's skill is always `mobile-code-review`. Use the form your host lists. "OWASP available" means a skill named `mobile-code-review` is in your skill list. If it is not, use the "OWASP absent" column and say nothing about it.

## Step 1: classify the request

Target: if the request gives no path, use the current directory. For a PR, use the diff the user pasted; otherwise run `git diff <default-branch>...HEAD`.

Check the rows in order; the first match wins. A narrowing wins over the broader row: "this PR, crypto only" is row 5 run on the diff. Rows 1-3 answer directly and skip Steps 2-4 (row 3 returns the guide's own answer unchanged).

| # | Request | OWASP available | OWASP absent |
|---|---|---|---|
| 1 | Not mobile code, or nothing to review | say so in one line, ask one question, run nothing | same |
| 2 | Threat model, pentest plan, compliance checklist | print the command and stop: `/mobile-security-skills:mobile-threat-model`, `/mobile-security-skills:mobile-pentest-plan` or `/mobile-security-skills:masvs-checklist` (Codex: `$mobile-threat-model`, `$mobile-pentest-plan`, `$masvs-checklist`). These three are explicit-only, so you cannot call them | same |
| 3 | "How do I implement X securely" (guidance, not a review) | `secure-mobile-dev-guide` | same |
| 4 | Review a PR or diff | `mobile-code-review` on the diff, then the own skill for each group the diff touches (signals below); if no group is touched, only `mobile-code-review` | the own skill for each group the diff touches; if none is touched, say there is nothing security-relevant in the diff |
| 5 | Review one MASVS category, named or obvious | that category's own skill only | same |
| 6 | Whole app or module audit | `mobile-code-review`, then the own skill for each group where it reported HIGH or CRITICAL (map each finding to its MASVS group first) | the eight audit skills in order: storage, crypto, auth, network, platform, code, resilience, privacy |

Own skill per MASVS group: `secure-storage-audit`, `crypto-review`, `auth-assessment`, `network-security-check`, `platform-interaction-review`, `code-quality-scan`, `resilience-assessment`, `privacy-audit`.

Group signals for a diff (any hit means run that group's skill):
- storage: SharedPreferences, UserDefaults, Keychain, SQLite/Room, file writes, logging, backups (allowBackup)
- crypto: Cipher, MessageDigest, KeyStore, SecureRandom, CommonCrypto, CryptoKit
- auth: login, token, session, BiometricPrompt, LAContext
- network: OkHttp, URLSession, TrustManager, network security config, ATS, pinning, usesCleartextTraffic
- platform: exported components, Intent, WebView, deep links, URL schemes, permissions, Info.plist permission or URL-scheme keys
- code: dependency files (Gradle, Podfile, Package.swift), input parsing, deserialization, minimum OS version
- resilience: obfuscation (R8/ProGuard), root/jailbreak detection, debuggable flags
- privacy: analytics, tracking SDKs, PII, consent

## Step 2: run

Invoke each chosen skill one after the other with the Skill tool, passing the same target (the diff text for a PR, otherwise the path; for new files, the path plus the file list). Each call loads that skill's instructions: follow them on the target to get its findings, in the order of the group list below. Move the findings into your merge list, then drop the prose. A skill that errors or is not found counts as failed (except `mobile-code-review`, see below): continue with the rest and list it under "Not covered". Never mention that `mobile-code-review` is missing, in any section.

## Step 3: merge

Rewrite every finding into the format below. Then merge:
- Key = MASVS control + same file + overlapping line range. When a finding has only a component name and no line, key = MASVS control + component.
- Same key from two sources: one finding. Severity = the higher. If they differ, add `- **Divergence**: <source> rated X, <source> rated Y`.
- `OWASP Ref` = every MASVS, MASWE and MASTG ID from every source, exactly as the sources gave them. Never drop MASWE IDs and never merge findings because their MASWE or MASTG IDs match.
- CWE, CVE and OpenCRE appear only if a source gave them. Never look them up and never invent them.
- Confidence: keep the source's value (the higher if two sources differ); if the source gave none, use MEDIUM for a matched code pattern with a file and line, LOW otherwise.
- Impact: use the source's description or risk text. If a source left out Impact, Evidence or Remediation entirely, write `Not provided by <skill>`; never write them yourself.
- Sort by severity (equal severity: source order); number `NDC-<current year>-001`, `002`, ... after sorting.

## Finding format

Adapted from OWASP secure-agent-playbook `templates/finding.md` (commit 65d4efd), licensed CC BY 4.0: https://creativecommons.org/licenses/by/4.0/ . Changes: OpenCRE lookup removed, Divergence line added.

```markdown
### [SEVERITY] Title

- **ID**: NDC-YYYY-NNN
- **CWE**: CWE-XXX (only if given)
- **CVE**: CVE-YYYY-NNNNN (only if given)
- **OpenCRE**: [CRE-ID](https://www.opencre.org/cre/CRE-ID) (only if given)
- **OWASP Ref**: MASVS-STORAGE-1, MASWE-XXXX, MASTG-TEST-XXXX (all IDs, as given)
- **Location**: file_path:line_number or component name
- **Impact**: what an attacker can achieve (1-2 sentences)
- **Evidence**: code snippet or command output
- **Remediation**: specific fix with code example
- **Confidence**: HIGH | MEDIUM | LOW
- **Divergence**: only when two sources disagree on severity
```

| Severity | Meaning |
|---|---|
| CRITICAL | remote code execution, full compromise, mass data breach |
| HIGH | privilege escalation, significant data exposure, auth bypass |
| MEDIUM | limited exposure, needs user interaction or specific conditions |
| LOW | information disclosure, minor misconfiguration |
| INFORMATIONAL | best practice, defense in depth |

Confidence: HIGH = confirmed by code path analysis or tool output; MEDIUM = strong indicators, needs manual check; LOW = pattern match, may be a false positive.

## Step 4: report

For a single-skill request keep only Scope, Findings and Severity counts. Otherwise skip any section that would be empty.

1. **Scope**: platform, languages, what was reviewed.
2. **Reviewed with**: the skills actually run, one line.
3. **Findings**: merged, in the format above.
4. **Positive observations**: from the sources.
5. **Severity counts**: a small table.
6. **Not covered**: skills that failed, groups that got no deep dive, and what static analysis cannot show. Resilience and privacy findings need runtime confirmation; list the dynamic tests that sources flagged as follow-up.

Static analysis finds indicators, not proof. Findings need verification.
