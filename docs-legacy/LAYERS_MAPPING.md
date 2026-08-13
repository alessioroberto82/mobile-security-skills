# Mobile Security Skills — Layer Mapping & Integration Matrix

## How Everything Connects

### From Skills → Semgrep Rules → LLM Context

```
┌────────────────────────────────────────────────────────────────────┐
│ SKILL: secure-storage-audit/SKILL.md                              │
│ (Manual review checklist for MASVS-STORAGE-1/2)                  │
└────────────────────────────────────────────────────────────────────┘
                             ↓↓↓
                    EXTRACT PATTERNS
                             ↓↓↓
┌────────────────────────────────────────────────────────────────────┐
│ SEMGREP: semgrep-rules/android/storage-kotlin.yaml                │
│ - kotlin-hardcoded-secrets                                         │
│ - kotlin-shared-preferences-sensitive                             │
│ - kotlin-unencrypted-database                                      │
│ - kotlin-logging-sensitive                                         │
│ - kotlin-world-readable-file                                       │
│                                                                    │
│ Each rule has:                                                     │
│   - Pattern (Semgrep syntax)                                       │
│   - Message (finding description + MASVS mapping + MASTG ref)     │
│   - Severity (CRITICAL/HIGH/MEDIUM/LOW)                           │
│   - Languages (kotlin, java)                                       │
└────────────────────────────────────────────────────────────────────┘
                             ↓↓↓
                    FEED TO LLM CONTEXT
                             ↓↓↓
┌────────────────────────────────────────────────────────────────────┐
│ LLM REVIEWER: llm-reviewer/config/masvs-context.md                │
│ (System prompt includes all Semgrep rules + MASVS definitions)    │
│                                                                    │
│ When LLM sees code diff with storage vulnerability:               │
│   1. Recognizes the pattern (same as Semgrep)                     │
│   2. Maps to MASVS-STORAGE-1                                      │
│   3. Finds relevant MASTG test: MASTG-TEST-0001                   │
│   4. Explains risk + suggests fix with code example               │
│   5. Comments on PR with full context                             │
└────────────────────────────────────────────────────────────────────┘
```

---

## Complete MASVS → Skills → Rules → LLM Mapping

| MASVS Control | Skill | Semgrep Rules (Created) | Semgrep Rules (Needed) | MobSF | LLM | 
|---|---|---|---|---|---|
| **MASVS-STORAGE-1** | secure-storage-audit | ✅ android/storage-kotlin.yaml ✅ ios/storage-swift.yaml | auth-*, platform-* | ✅ | ✅ |
| **MASVS-STORAGE-2** | secure-storage-audit | ✅ Logging rules | Backup rules | ✅ | ✅ |
| **MASVS-CRYPTO-1** | crypto-review | ✅ android/crypto-kotlin.yaml | rng-*, keyderivation-* | ✅ | ✅ |
| **MASVS-CRYPTO-2** | crypto-review | ✅ hardcoded-secrets rules | key-rotation-*, pinning-* | — | ✅ |
| **MASVS-AUTH-1** | auth-assessment | — | oauth-*, pkce-*, deeplink-* | ✅ | ✅ |
| **MASVS-AUTH-2** | auth-assessment | — | biometric-*, keystore-auth-* | ✅ | ✅ |
| **MASVS-AUTH-3** | auth-assessment | — | step-up-auth-*, transactional-* | — | ✅ |
| **MASVS-NETWORK-1** | network-security-check | ✅ android/network-kotlin.yaml ✅ ios/network-swift.yaml | tls-*, cert-validation-* | ✅ | ✅ |
| **MASVS-NETWORK-2** | network-security-check | ✅ pinning-awareness rules | pinning-impl-*, backup-pins-* | ✅ | ✅ |
| **MASVS-PLATFORM-1** | platform-interaction-review | — | ipc-*, contentprovider-*, broadcast-* | ✅ | ✅ |
| **MASVS-PLATFORM-2** | platform-interaction-review | — | webview-*, deeplink-*, intent-* | ✅ | ✅ |
| **MASVS-PLATFORM-3** | platform-interaction-review | — | plugin-*, third-party-*, ipc-* | — | ✅ |
| **MASVS-CODE-1** | code-quality-scan | ✅ common/owasp-top10.yaml | injection-*, command-*, xpath-* | — | ✅ |
| **MASVS-CODE-2** | code-quality-scan | — | dependency-*, vulnerable-lib-* | ✅ | ✅ |
| **MASVS-CODE-3** | code-quality-scan | — | input-validation-*, sanitization-* | — | ✅ |
| **MASVS-CODE-4** | code-quality-scan | — | secure-api-*, unsafe-api-* | — | ✅ |
| **MASVS-RESILIENCE-1** | resilience-assessment | — | anti-debug-*, root-detection-* | ✅ | ✅ |
| **MASVS-RESILIENCE-2** | resilience-assessment | — | anti-tampering-*, runtime-hooking-* | ✅ | ✅ |
| **MASVS-RESILIENCE-3** | resilience-assessment | — | obfuscation-*, symbol-stripping-* | ✅ | — |
| **MASVS-RESILIENCE-4** | resilience-assessment | — | exception-handling-*, error-messages-* | — | ✅ |
| **MASVS-PRIVACY-1** | privacy-audit | — | permission-*, consent-tracking-* | ✅ | ✅ |
| **MASVS-PRIVACY-2** | privacy-audit | — | data-minimization-*, retention-* | — | ✅ |
| **MASVS-PRIVACY-3** | privacy-audit | — | third-party-sharing-*, pii-exposure-* | ✅ | ✅ |
| **MASVS-PRIVACY-4** | privacy-audit | — | user-control-*, data-deletion-* | — | ✅ |

---

## Phase Progression: What's Built, What's Next

### ✅ Phase 1: Foundation (Complete)

**What's built:**
- ✅ ARCHITECTURE.md (complete stack design)
- ✅ GETTING_STARTED.md (layer-by-layer guide)
- ✅ IMPLEMENTATION_SUMMARY.md (executive view)
- ✅ 9 Semgrep rule files (storage, crypto, network, OWASP)
- ✅ Directory structure (ci/, semgrep-rules/, mobsf-integration/, llm-reviewer/)

**Deliverables**: Design docs + rule foundation

---

### 🟡 Phase 2: Implementation Kickoff (2 hours)

**Quick wins — do this first:**

```bash
# 1. Copy Semgrep rules
cp -r mobile-security-skills/semgrep-rules .semgrep/

# 2. Test locally
semgrep --config .semgrep/ app/src/

# 3. Add GitHub Actions workflow
# (sample provided in ARCHITECTURE.md)
```

**Outcome**: PR automated SAST scanning (Semgrep) live

---

### 🟠 Phase 3: Binary Scanning (4 hours)

**Add MobSF integration:**

```bash
# 1. Copy MobSF client
cp -r mobile-security-skills/mobsf-integration ./ci/mobsf

# 2. Setup API key (MobSF UI → Settings)

# 3. Add GitHub Actions workflow
```

**Outcome**: Binary security score + CVE detection in CI

---

### 🔴 Phase 4: Intelligent Review (6 hours)

**Deploy LLM assistant:**

```bash
# 1. Setup Ollama locally
brew install ollama
ollama pull qwen2.5-coder:7b

# 2. Copy LLM reviewer scripts
cp -r mobile-security-skills/llm-reviewer ./ci/

# 3. Add GitHub Actions workflow
```

**Outcome**: MASVS/MASTG-aware PR comments with explanations

---

### ⚪ Phase 5: Expansion (Ongoing)

**Add more rules + customization:**
- [ ] +20 Semgrep rules (auth, platform, resilience)
- [ ] Custom system prompt for LLM (org-specific)
- [ ] Sample vulnerable apps (Kotlin, Swift) for testing
- [ ] CONTRIBUTING guide for rule submission

---

## Example: End-to-End Flow

### Scenario: Developer commits hardcoded API key in Kotlin

#### **PR Push**
```kotlin
// app/src/main/java/Auth.kt
const val API_KEY = "sk-1234567890abcdef"
```

#### **GitHub Actions Triggered** (3 jobs run in parallel)

**Job 1: Semgrep SAST**
```
Rule: kotlin-hardcoded-secrets
Message: ❌ MASVS-STORAGE-1: Hardcoded secrets in source code
File: app/src/main/java/Auth.kt:1
Severity: CRITICAL
MASTG: MASTG-TEST-0001
```

**Job 2: MobSF Binary Scan**
```
(After build)
Security Score: 45/100 (< 60 threshold)
Finding: Hardcoded string in binary
CVE: N/A (but hardcoded secret exposure)
```

**Job 3: LLM Reviewer**
```
### Risk: [MASVS-STORAGE-1] — Hardcoded API Key

**Finding**: API key hardcoded in Auth.kt line 1

**Risk**: Secret in version control is compromised forever.
- Visible in git history
- Exposed in APK reverse engineering
- Possible leaked in crash reports or logs

**MASTG Reference**: MASTG-TEST-0001 (Testing Local Storage)
MASTG-TEST-0002 (Testing App Permissions) — use secrets manager

**Fix Example**:
❌ const val API_KEY = "sk-1234..."
✅ API_KEY = System.getenv("API_KEY") // load at runtime

or

✅ API_KEY = BuildConfig.API_KEY // inject via gradle

**Verification**: 
1. Verify secret is NOT in APK binary
2. Verify secret is loaded dynamically at runtime
3. Verify secret is stored in secure config server, not version control

**Next Steps**:
1. Remove secret from git: git filter-branch --tree-filter
2. Rotate the compromised API key on server
3. Implement secure key injection (see MASTG-TEST-0050)
```

#### **PR Status**
```
✗ Blocked — Semgrep (CRITICAL) + MobSF (score < 60)
```

#### **Developer Fixes & Pushes Update**
```kotlin
// app/src/main/java/Auth.kt
val API_KEY = BuildConfig.API_KEY // injected at build time
```

#### **Re-run Passes**
```
✓ Semgrep: No findings
✓ MobSF: Score 75/100 ✓
✓ LLM: "Looks good\! API key properly externalized."
✓ PR Approved & Merged
```

---

## Integration Points Summary

```
┌─────────────────────────────────────────────────────────────┐
│ SOURCE CODE (Kotlin/Swift)                                  │
└─────────────────────────────────────────────────────────────┘
              ↙ Diff extracted  ↘ Full source scanned
         LLM Reviewer            Semgrep SAST
              ↓                      ↓
    ┌─────────────────┐      ┌──────────────────┐
    │ PR Comment      │      │ GitHub Code      │
    │ - MASVS/MASTG   │      │ Scanning SARIF   │
    │ - Explanation   │      │ - Findings list  │
    │ - Fix example   │      │ - Severity tags  │
    └─────────────────┘      └──────────────────┘
              ↓                      ↓
         ┌────────────────────────────┐
         │ Developer Decision:        │
         │ MERGE (✓) or FIX (✗)       │
         └────────────────────────────┘

  BINARY BUILD (APK/IPA)
              ↓
         MobSF Scanner
              ↓
    ┌──────────────────────┐
    │ Security Score       │
    │ CVE List             │
    │ Crypto Misconfig     │
    │ Permission Analysis  │
    └──────────────────────┘
              ↓
         ┌────────────────┐
         │ Threshold Check│
         │ Score >= 60?   │
         └────────────────┘
              ↓
         Merge or Block
```

---

## Metrics & Reporting

### What Each Layer Produces

| Layer | Output Format | Audience |
|-------|---------------|----------|
| Layer 0 (Skill) | Interactive Claude + exported report | Security reviewer |
| Layer 1 (Semgrep) | GitHub PR comment + SARIF | Developer |
| Layer 2 (MobSF) | JSON report + CI pass/fail | DevOps/Security lead |
| Layer 3 (LLM) | PR comment with explanations | Developer |

### Dashboard Aggregation (Optional)

```bash
# Could aggregate into a security dashboard:
mobsf-report.json (score over time)
+ semgrep-findings.sarif (trend)
+ llm-review-feedback (compliance velocity)
= Security scoreboard
```

---

## Customization Points

| Layer | How to Customize |
|-------|------------------|
| Layer 0 (Skills) | Fork SKILL.md files, add org-specific checks |
| Layer 1 (Semgrep) | Add new .yaml rules in semgrep-rules/ |
| Layer 2 (MobSF) | Change threshold (--min-score 75) |
| Layer 3 (LLM) | Edit llm-reviewer/prompts/system.md |

---

## Success Metrics

After implementing all 4 layers:

- **Velocity**: ~80% of PRs auto-reviewed (Semgrep + LLM)
- **Coverage**: ~90% of MASVS controls checked
- **False Positives**: Minimal (rules tuned to org)
- **Developer Acceptance**: High (clear explanations + fixes)
- **Time to Security Review**: < 5 minutes per PR (vs. 30+ manual)

---

## References & Tools

| Tool | Layer | Docs |
|------|-------|------|
| Claude Code Skills | Layer 0 | https://code.claude.com/docs/en/skills |
| Semgrep | Layer 1 | https://semgrep.dev/ |
| MobSF | Layer 2 | https://mobsf.github.io/ |
| Ollama | Layer 3 | https://ollama.ai/ |
| OWASP MASVS | All | https://mas.owasp.org/MASVS/ |
| OWASP MASTG | All | https://mas.owasp.org/MASTG/ |

