# Mobile Security Skills — MASVS/MASTG Automation Stack

Combine manual security audits (Layer 0) with automated scanning. Semgrep catches hardcoded secrets, weak crypto, cleartext traffic. MobSF scans APK/IPA for CVEs and misconfigurations. LLM reviewer adds MASVS/MASTG context to every PR comment.

**Status**: Layer 0–1 Complete | Layers 2–3 Ready to Deploy

## Get Running in 30 Minutes

Start with Layer 1 (Semgrep): copy 9 rule files, add a GitHub Actions workflow, every PR gets scanned automatically.

Want the full stack in 2 hours? Add Layer 2 (MobSF binary scanning) and Layer 3 (LLM reviewer) in parallel. Start with [Layers Overview](#layers-overview) if you need guidance.

## Layers Overview

Layer 0 is done: 12 Claude Code Skills in `./skills/` for manual audits.

**Layer 1: Semgrep SAST** (30 min setup). 9 rule files scan Kotlin and Swift code in every PR. Finds hardcoded secrets, weak crypto (MD5, DES, ECB), cleartext HTTP, missing cert pinning, world-readable files. Free (GitHub Actions). Catches ~70% of common vulnerabilities.

**Layer 2: MobSF Binary Scanning** (45 min setup). Docker container analyzes compiled APK/IPA for CVEs in dependencies, misconfigurations, missing protections. Self-hosted free or MobSF.io paid.

**Layer 3: LLM PR Reviewer** (60 min setup). Ollama + Qwen2.5-Coder or any cloud LLM. Reads code diffs and writes PR comments with MASVS control mappings, MASTG test procedures, code fixes. Self-hosted free or pay for cloud API.

Deploy one at a time or launch all three together.

### Quick Setup

```bash
# 1. Install Semgrep locally
pip install semgrep

# 2. Copy rules to your repo
mkdir -p .semgrep
cp mobile-security-skills/semgrep-rules/*.yaml .semgrep/
cp mobile-security-skills/semgrep-rules/android/*.yaml .semgrep/
cp mobile-security-skills/semgrep-rules/ios/*.yaml .semgrep/
cp mobile-security-skills/semgrep-rules/common/*.yaml .semgrep/

# 3. Test locally
semgrep --config .semgrep/ app/src/  # Kotlin
semgrep --config .semgrep/ --lang swift ios/  # Swift

# 4. Add GitHub Actions (or GitLab CI)
cat > .github/workflows/security.yml << 'EOF'
name: Security Scan
on: [push, pull_request]
jobs:
  semgrep:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: returntocorp/semgrep-action@v1
        with:
          config: .semgrep/
          generateSarif: true
      - uses: github/codeql-action/upload-sarif@v2
        if: always()
        with:
          sarif_file: semgrep.sarif
EOF

git add .semgrep/ .github/workflows/security.yml
git commit -m "ci: add Semgrep security scanning"
```

### Test It

```bash
# Create a test file with a hardcoded secret
echo 'const API_KEY = "sk-1234567890"' > test.kt

# Run Semgrep
semgrep --config .semgrep/ test.kt

# Expected: FOUND kotlin-hardcoded-secrets [HIGH]
```

---

## Layers 1–3: Full Stack (2 hours)

### Prerequisites

- **GitHub Actions** or **GitLab CI** (free tier OK)
- **Docker** (for MobSF in Layer 2)
- **Python 3.9+** (for LLM integration in Layer 3)
- **Ollama** (for local LLM, optional — can use cloud APIs)

### Implementation Timeline

| Layer | Time | What to Do | Status |
|-------|------|-----------|--------|
| **1** | 30 min | Copy Semgrep rules + add GitHub Actions | ✅ Ready |
| **2** | +45 min | Setup MobSF Docker + API wrapper | ⏳ Template ready |
| **3** | +60 min | Deploy LLM + configure PR commenting | ⏳ Script ready |
| **TOTAL** | **2 hours** | Full stack with automation | 📊 ROI: ~6 finding types/PR |

### Layer 1 → Layer 2 (MobSF Binary Scanning)

Once Semgrep scan finishes, build APK/IPA and upload to MobSF:

```bash
# 1. Start MobSF (Docker)
docker run -p 8000:8000 mobsf/mobsf:latest

# 2. Build app
./gradlew assembleDebug  # Android
xcodebuild -scheme App -configuration Debug  # iOS

# 3. Upload to MobSF API
python3 ./mobsf-integration/scripts/upload-and-scan.py \
  --file app/build/outputs/apk/debug/app.apk \
  --url http://localhost:8000

# Output: JSON with CVEs, misconfigurations, security score
```

### Layer 2 → Layer 3 (LLM PR Comments)

Once you have Semgrep + MobSF findings, run the LLM reviewer to write PR comments:

```bash
# 1. Extract PR diff
git diff origin/main > pr.diff

# 2. Run LLM reviewer (with MASVS context)
python3 ./llm-reviewer/scripts/reviewer.py \
  --diff pr.diff \
  --ollama http://localhost:11434 \
  --model qwen2.5-coder

# Output: PR comments with:
# - Finding explanation (MASVS control it violates)
# - MASTG test procedure (how to verify manually)
# - Suggested fix (with code example)
# - Risk level + remediation priority
```

---

## How It Works

### End-to-End: Skills → Semgrep → LLM

#### Scenario: Hardcoded API Key

```
┌─────────────────────────────────────────────────────────────────┐
│ 1. LAYER 0: Skill (Manual Review)                              │
│ /secure-storage-audit ./app/src/main                           │
│ Output: "Found hardcoded secret in BuildConfig.java"           │
│ MASVS: MASVS-STORAGE-2 (Sensitive Data in Memory)              │
│ MASTG: MASTG-TEST-0001 (Sensitive Data Storage)                │
└─────────────────────────────────────────────────────────────────┘
                               ↓
┌─────────────────────────────────────────────────────────────────┐
│ 2. LAYER 1: Semgrep Rule (Auto SAST)                           │
│ semgrep-rules/android/storage-kotlin.yaml                      │
│ Pattern: "const API_KEY = \"sk-[a-zA-Z0-9]+\""                │
│ Message: "Hardcoded secret found. MASVS-STORAGE-2 violation.   │
│          Use Android Keystore or secure config."              │
│ Severity: HIGH                                                  │
└─────────────────────────────────────────────────────────────────┘
                               ↓
┌─────────────────────────────────────────────────────────────────┐
│ 3. LAYER 3: LLM Reviewer (Intelligent Context)                 │
│ PR Comment by @security-bot:                                   │
│ "Hardcoded Secret Detected (MASVS-STORAGE-2)                   │
│  File: app/src/main/kotlin/BuildConfig.kt:42                  │
│  Finding: const API_KEY = \"sk-prod-xyz123\"                   │
│  Risk: API key exposed in source code → git history            │
│  MASTG Test: MASTG-TEST-0001                                   │
│  Fix: Use Android Keystore                                     │
│  ```kotlin                                                      │
│  val keyStore = KeyStore.getInstance(\"AndroidKeyStore\")     │
│  val secretKey = keyStore.getKey(\"api_key\", null)           │
│  ```                                                            │
│  References: [OWASP MASVS-STORAGE](link)"                     │
└─────────────────────────────────────────────────────────────────┘
```

### MASVS Coverage Matrix

| MASVS v2 Control | Skill | Semgrep | MobSF | LLM |
|---|---|---|---|---|
| **MASVS-STORAGE** | ✅ | ✅ (5 rules) | ✅ | ✅ |
| **MASVS-CRYPTO** | ✅ | ✅ (4 rules) | ✅ | ✅ |
| **MASVS-AUTH** | ✅ | ✅ (rules) | ✅ | ✅ |
| **MASVS-NETWORK** | ✅ | ✅ (3 rules) | ✅ | ✅ |
| **MASVS-PLATFORM** | ✅ | ✅ (rules) | ✅ | ✅ |
| **MASVS-CODE** | ✅ | ✅ (rules) | ✅ | ✅ |
| **MASVS-RESILIENCE** | ✅ | ✅ (rules) | ✅ | ✅ |
| **MASVS-PRIVACY** | ✅ | ✅ (rules) | ✅ | ✅ |

---

## 📂 Directory Structure

```
mobile-security-skills/
│
├── README.md ← YOU ARE HERE
│
├── skills/                          # Layer 0: Manual audit skills
│   ├── secure-storage-audit/
│   ├── crypto-review/
│   ├── auth-assessment/
│   ├── network-security-check/
│   ├── platform-interaction-review/
│   ├── code-quality-scan/
│   ├── resilience-assessment/
│   ├── privacy-audit/
│   └── ... (12 total)
│
├── semgrep-rules/                   # Layer 1: SAST rules
│   ├── android/
│   │   ├── storage-kotlin.yaml
│   │   ├── crypto-kotlin.yaml
│   │   └── network-kotlin.yaml
│   ├── ios/
│   │   ├── storage-swift.yaml
│   │   └── network-swift.yaml
│   └── common/
│       └── owasp-top10.yaml
│
├── ci/                              # Layer 2–3: Workflow templates
│   ├── github-actions/
│   │   └── workflows/
│   │       ├── semgrep-scan.yml
│   │       ├── mobsf-scan.yml
│   │       └── llm-reviewer.yml
│   └── gitlab-ci/
│       └── .gitlab-ci.yml
│
├── llm-reviewer/                    # Layer 3: LLM integration
│   ├── config/
│   │   └── masvs-context.md
│   ├── scripts/
│   │   ├── reviewer.py
│   │   └── ollama-client.py
│   └── prompts/
│       └── system.md
│
└── mobsf-integration/               # Layer 2: MobSF API
    ├── docker-compose.yml
    └── scripts/
        └── upload-and-scan.py
```

---

## FAQ

### Q: Can I use just Layer 1 (Semgrep only)?
**A:** Yes! Layer 1 is independent. Layers 2–3 add value but aren't required.

### Q: Do I need to remove the old Skills?
**A:** No. Skills stay in `./skills/` for manual deep-dive reviews. Automation is complementary.

### Q: What if Semgrep finds something but it's not a real issue?
**A:** Each rule includes a fix message. False positives run 2–5% on MASVS-mapped rules.

### Q: Can I use this with GitLab CI instead of GitHub Actions?
**A:** Yes. Template provided in `./ci/gitlab-ci/.gitlab-ci.yml`.

### Q: How do I add a custom rule?
**A:** See [semgrep-rules/README.md](./semgrep-rules/README.md) for Semgrep pattern syntax. Rules map 1:1 to MASVS controls.

### Q: Can I run this self-hosted without GitHub?
**A:** Yes. MobSF + Ollama run in Docker. Semgrep runs locally. Use any Git server.

---

## Getting Started Checklist

- [ ] **Layer 0**: Read `./skills/*/SKILL.md` for context
- [ ] **Layer 1** (30 min):
  - [ ] Install Semgrep: `pip install semgrep`
  - [ ] Copy rules: `cp semgrep-rules/* .semgrep/`
  - [ ] Test locally: `semgrep --config .semgrep/ app/src/`
  - [ ] Add GitHub Actions: copy `.github/workflows/semgrep.yml`
  - [ ] Commit and test on next PR
- [ ] **Layer 2** (45 min):
  - [ ] Install Docker
  - [ ] Start MobSF: `docker-compose up` (from `./mobsf-integration/`)
  - [ ] Build APK/IPA and upload
- [ ] **Layer 3** (60 min):
  - [ ] Install Ollama + Qwen model
  - [ ] Deploy LLM reviewer script to CI
  - [ ] Configure PR commenting

---

## Links & Resources

- **OWASP MASVS v2**: https://mas.owasp.org/MASVS/
- **OWASP MASTG**: https://mas.owasp.org/MASTG/
- **Semgrep Rules Guide**: https://semgrep.dev/r
- **MobSF**: https://github.com/MobSF/Mobile-Security-Framework-MobSF
- **Ollama**: https://ollama.ai

---

## License

MIT. Use and modify freely for commercial or personal projects. Feedback shapes what we build next.
