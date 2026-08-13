# Mobile Security Skills — MASVS/MASTG Framework + CI/CD Automation

A **complete framework** for mobile application security testing and automation, combining:
- **Layer 0**: Claude Code Skills for manual security audits (MASVS/MASTG-based)
- **Layer 1**: Semgrep SAST rules (20+ for Kotlin/Swift/common patterns)
- **Layer 2**: MobSF binary scanning (APK/IPA automated analysis)
- **Layer 3**: LLM-based code review (MASVS/MASTG-aware assistant)

**Status**: Phase 1 (Foundation) Complete ✅ | Layers 2-4 Ready to Implement

---

## 🎯 Quick Links

- **First-Time Users**: [GETTING_STARTED.md](./GETTING_STARTED.md) — 30 min to CI/CD security automation
- **Architects**: [ARCHITECTURE.md](./ARCHITECTURE.md) — Complete design, flussos, and rationale
- **Implementers**: [IMPLEMENTATION_SUMMARY.md](./IMPLEMENTATION_SUMMARY.md) — What's built, what's next
- **Rules Developers**: [semgrep-rules/README.md](./semgrep-rules/) — How to write and contribute rules

---

## 📋 What's Included

### Layer 0: Manual Security Auditing (Claude Code Skills)

**12 reusable skills** for interactive security review:

| Category | Skill | MASVS Control |
|----------|-------|---------------|
| Storage | [secure-storage-audit](./skills/secure-storage-audit/) | MASVS-STORAGE |
| Cryptography | [crypto-review](./skills/crypto-review/) | MASVS-CRYPTO |
| Authentication | [auth-assessment](./skills/auth-assessment/) | MASVS-AUTH |
| Network | [network-security-check](./skills/network-security-check/) | MASVS-NETWORK |
| Platform | [platform-interaction-review](./skills/platform-interaction-review/) | MASVS-PLATFORM |
| Code Quality | [code-quality-scan](./skills/code-quality-scan/) | MASVS-CODE |
| Resilience | [resilience-assessment](./skills/resilience-assessment/) | MASVS-RESILIENCE |
| Privacy | [privacy-audit](./skills/privacy-audit/) | MASVS-PRIVACY |
| Planning | [mobile-threat-model](./skills/mobile-threat-model/) | STRIDE modeling |
| Planning | [masvs-checklist](./skills/masvs-checklist/) | Compliance checklist |
| Planning | [secure-mobile-dev-guide](./skills/secure-mobile-dev-guide/) | Secure coding guidance |
| Planning | [mobile-pentest-plan](./skills/mobile-pentest-plan/) | Penetration test planning |

**Usage**:
```bash
# In Claude Code, invoke a skill for interactive review:
/secure-storage-audit ./app/src/main
/crypto-review ./path/to/ios/app
/mobile-threat-model ./project/
```

---

### Layer 1: Automated SAST with Semgrep Rules

**9 rule files** covering critical patterns in Kotlin, Swift, and common:

#### Android (Kotlin/Java)
- `storage-kotlin.yaml`: Hardcoded secrets, SharedPreferences, logging, world-readable files
- `crypto-kotlin.yaml`: Weak algorithms (MD5, DES, ECB), insecure RNG
- `network-kotlin.yaml`: Cleartext HTTP, missing certificate pinning, WebView mixed content

#### iOS (Swift)
- `storage-swift.yaml`: Hardcoded secrets, UserDefaults, NSLog
- `network-swift.yaml`: ATS disabled, cleartext URLs

#### Cross-Platform
- `owasp-top10.yaml`: Injection, hardcoded secrets (all languages)

**Usage**:
```bash
# Local testing
pip install semgrep
semgrep --config semgrep-rules/ app/src/

# In CI (GitHub Actions)
# See: GETTING_STARTED.md § Layer 1
```

**Example Rule Output**:
```
❌ MASVS-STORAGE-1: Hardcoded secrets in source code
   File: app/src/main/java/Auth.kt:42
   Fix: Use environment variables or secure config server
   MASTG Reference: MASTG-TEST-0001
```

---

### Layer 2: Binary Scanning (MobSF Integration)

**API client + CI template** for automated APK/IPA scanning:

```bash
# See: mobsf-integration/api-client/mobsf_client.py
# Orchestrates: upload → scan → fetch report

python3 mobsf-integration/api-client/scan_and_report.py \
  --file app.apk \
  --host http://mobsf:8000 \
  --api-key YOUR_KEY \
  --min-score 60
```

**Outputs**:
- Security score (0-100)
- Vulnerability list with CVSS
- Certificate/crypto issues
- Permission analysis

**In CI**: Workflow fails if score < 60 or CRITICAL findings present.

---

### Layer 3: Intelligent Code Review with LLM

**Local LLM assistant** (Ollama/Qwen) that:
- Reads PR diffs
- Maps findings to MASVS/MASTG controls
- Explains risks in context
- Suggests fixes with code examples
- Runs on GitHub Actions with no cloud data leakage

**Example PR Comment**:
```
### Risk: [MASVS-STORAGE-1] — Hardcoded API Key

**Finding**: API key hardcoded in Auth.kt line 12

**MASTG Reference**: MASTG-TEST-0001 (Testing Local Storage)

**Fix Example**:
❌ const val API_KEY = "sk-1234..."
✅ API_KEY = environment("API_KEY") // loaded at runtime

**Verify**: Use Android Studio debugger to confirm key is not in binary
```

---

## 🚀 Getting Started (2 hours → full automation)

### Phase 1: Semgrep SAST (30 min) — **Start here**

```bash
# 1. Copy rules to your repo
mkdir -p .semgrep
cp -r mobile-security-skills/semgrep-rules/* .semgrep/

# 2. Test locally
pip install semgrep
semgrep --config .semgrep/ app/src/

# 3. Add GitHub Actions
# Copy sample from: GETTING_STARTED.md § Layer 1
# File: .github/workflows/semgrep-sast.yml
```

### Phase 2: MobSF Binary Scanning (45 min)

```bash
# 1. Copy MobSF client
cp -r mobile-security-skills/mobsf-integration ./ci/

# 2. Setup MobSF Docker + API key
# Instructions: GETTING_STARTED.md § Layer 2

# 3. Add GitHub Actions workflow
# File: .github/workflows/mobsf-scan.yml
```

### Phase 3: LLM-Powered Code Review (60 min)

```bash
# 1. Setup Ollama locally (for testing)
brew install ollama
ollama pull qwen2.5-coder:7b

# 2. Copy LLM reviewer
cp -r mobile-security-skills/llm-reviewer ./ci/

# 3. Add GitHub Actions workflow
# File: .github/workflows/llm-reviewer.yml
# Instructions: GETTING_STARTED.md § Layer 3
```

**Full automation deployed in ~2 hours from scratch.**

---

## 📊 Architecture Overview

```
┌──────────────────────────────────────────────┐
│ Developer Push PR                            │
└──────────────────────────────────────────────┘
              ↓
┌──────────────────────────────────────────────┐
│ GitHub Actions Triggers (Parallel)           │
├──────────────────────────────────────────────┤
│ ✓ Semgrep SAST (source code)                 │
│ ✓ MobSF binary scan (APK/IPA)                │
│ ✓ LLM code review (diff analysis)            │
└──────────────────────────────────────────────┘
              ↓
        ┌─────────────┐
        │  Findings?  │
        └─────────────┘
         ↙          ↘
      ✓ PASS      ✗ BLOCK
         ↓          ↓
      Merge    Fix → Retry
```

---

## 🔍 Platforms Supported

| Platform | Layer 1 (Semgrep) | Layer 2 (MobSF) | Layer 3 (LLM) |
|----------|-------------------|-----------------|---------------|
| Android (Kotlin/Java) | ✅ | ✅ | ✅ |
| iOS (Swift/ObjC) | ✅ | ✅ | ✅ |
| React Native | ✓ (partial) | ✓ (Android) | ✅ |
| Flutter | ✓ (partial) | — | ✅ |

---

## 📚 Framework Basis

- **OWASP MASVS v2** — Mobile App Security Verification Standard (8 categories)
- **OWASP MASTG** — Mobile App Security Testing Guide (test procedures + tools)
- **NowSecure Risk Tiers** — Tier 1/2/3 risk classification model
- **OWASP Top 10** — Cross-platform injection & broken auth patterns

All rules, prompts, and skill procedures map to these standards.

---

## 🛠️ Development & Contribution

### Adding New Semgrep Rules

```bash
# 1. Read the skill that covers the vulnerability
cat skills/secure-storage-audit/SKILL.md

# 2. Extract the pattern into a Semgrep rule
# Example: if the skill checks for hardcoded secrets,
# create semgrep-rules/android/storage-kotlin.yaml

# 3. Test locally
semgrep --config semgrep-rules/android/storage-kotlin.yaml app/src/

# 4. Submit PR with: rule file + test case + MASVS mapping
```

### Extending the LLM Reviewer

```bash
# 1. Customize system prompt
vim llm-reviewer/prompts/system.md

# 2. Add MASVS context
vim llm-reviewer/config/masvs-context.md

# 3. Test with local Ollama
python3 llm-reviewer/scripts/reviewer.py \
  --pr 123 --repo myorg/myrepo \
  --ollama-host http://localhost:11434
```

See [ARCHITECTURE.md](./ARCHITECTURE.md) for detailed contribution guidelines.

---

## 📖 Documentation

| Document | Purpose |
|----------|---------|
| [GETTING_STARTED.md](./GETTING_STARTED.md) | Quick start by layer (2 hours total) |
| [ARCHITECTURE.md](./ARCHITECTURE.md) | Detailed design, flussos, code examples |
| [IMPLEMENTATION_SUMMARY.md](./IMPLEMENTATION_SUMMARY.md) | What's built, roadmap, next steps |
| [semgrep-rules/README.md](./semgrep-rules/) | Rule writing guide (WIP) |
| [documentation/](./documentation/) | Extended guides (CI setup, LLM customization, etc.) |

---

## ⚡ Quick Examples

### Manual Review (Layer 0)

```bash
# Run skill audit in Claude Code
/secure-storage-audit ./app/src/main
# Output: Detailed findings mapped to MASVS-STORAGE-1/2 + MASTG tests
```

### Automated SAST (Layer 1)

```bash
# Local test
semgrep --config semgrep-rules/ app/src/
# Output: Finding list with MASVS mapping, GitHub-ready SARIF
```

### Binary Scan (Layer 2)

```bash
# One-off scan
python3 mobsf-integration/api-client/scan_and_report.py \
  --file app-release.apk \
  --host http://mobsf:8000 \
  --api-key $KEY \
  --min-score 75
# Output: JSON report with score, CVEs, misconfigurations
```

### LLM Review (Layer 3)

```bash
# Test on GitHub PR
python3 llm-reviewer/scripts/reviewer.py \
  --pr 42 --repo acme/mobile-app \
  --ollama-host http://localhost:11434 \
  --model qwen2.5-coder:7b
# Output: PR comment with MASVS-mapped risks + fixes
```

---

## 📋 MASVS v2 Coverage

All 8 MASVS categories mapped:

| Category | Controls | Skill | Semgrep Rules | MobSF | LLM |
|----------|----------|-------|---------------|-------|-----|
| MASVS-STORAGE | 2 | ✅ | ✅ | ✅ | ✅ |
| MASVS-CRYPTO | 2 | ✅ | ✅ | ✅ | ✅ |
| MASVS-AUTH | 3 | ✅ | — | ✅ | ✅ |
| MASVS-NETWORK | 2 | ✅ | ✅ | ✅ | ✅ |
| MASVS-PLATFORM | 3 | ✅ | — | ✅ | ✅ |
| MASVS-CODE | 4 | ✅ | ✅ | — | ✅ |
| MASVS-RESILIENCE | 4 | ✅ | — | ✅ | ✅ |
| MASVS-PRIVACY | 4 | ✅ | — | ✅ | ✅ |

---

## 🔧 System Requirements

### For Local Development

- **Python 3.9+**
- **Docker** (for MobSF, Ollama)
- **Semgrep CLI** (`pip install semgrep`)
- **Ollama** (optional, for LLM testing locally)

### For CI/CD

- **GitHub Actions** (or GitLab CI template provided)
- **Docker container support** (standard on all CI platforms)
- **API key for MobSF** (generated in UI)

---

## 📞 Support & Contribution

- **Report Issues**: [GitHub Issues](https://github.com/dweinstein/mobile-security-skills/issues)
- **Contribute Rules**: Create PR with new Semgrep rule + test case
- **Suggest Improvements**: [Discussions](https://github.com/dweinstein/mobile-security-skills/discussions)

---

## 📜 License

This project is a fork of [dweinstein/mobile-security-skills](https://github.com/dweinstein/mobile-security-skills).
Contributions are encouraged upstream.

---

## 🔗 References

- **OWASP MASVS**: https://mas.owasp.org/MASVS/
- **OWASP MASTG**: https://mas.owasp.org/MASTG/
- **Semgrep Registry**: https://semgrep.dev/r
- **MobSF Docs**: https://mobsf.github.io/
- **NowSecure Best Practices**: https://www.nowsecure.com/

---

## Next Steps

1. **Read**: [GETTING_STARTED.md](./GETTING_STARTED.md) for hands-on setup
2. **Run**: `semgrep --config semgrep-rules/ app/src/` locally
3. **Deploy**: Add GitHub Actions workflows from [ARCHITECTURE.md](./ARCHITECTURE.md)
4. **Extend**: Contribute new Semgrep rules or LLM customizations

**Target**: Production-grade mobile security automation in ~20 hours.

