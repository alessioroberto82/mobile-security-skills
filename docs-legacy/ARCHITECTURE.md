# Mobile Security Skills — Evoluzione verso Stack CI/CD Automatizzato

## Analisi dello stato attuale

Il progetto **mobile-security-skills** è attualmente organizzato come una **collezione di Claude Code Skills** per review manuali, strutturati su:

```
skills/
├── secure-storage-audit/          [MASVS-STORAGE]
├── crypto-review/                 [MASVS-CRYPTO]
├── auth-assessment/               [MASVS-AUTH]
├── network-security-check/        [MASVS-NETWORK]
├── platform-interaction-review/   [MASVS-PLATFORM]
├── code-quality-scan/             [MASVS-CODE]
├── resilience-assessment/         [MASVS-RESILIENCE]
├── privacy-audit/                 [MASVS-PRIVACY]
├── mobile-threat-model/           [Planning]
├── masvs-checklist/               [Planning]
├── secure-mobile-dev-guide/       [Guidance]
└── mobile-pentest-plan/           [Planning]
```

Ogni skill contiene:
- Procedure di audit dettagliate per categorie MASVS specifiche
- Pattern matching per platform Android (Java/Kotlin) e iOS (Swift/ObjC)
- Mapping a test MASTG
- Applicazione del modello di rischio NowSecure (Tier 1/2/3)

**Punto di forza**: Fornisce guidance strutturata e completa per security reviewer manuali.

**Limitazione**: Non automatizzabile in CI/CD — progettato per essere invocato interattivamente in Claude Code.

---

## Proposta: Stack multi-layer con automazione

Estendiamo il progetto con **3 layer di automazione** mantenendo i skill come foundation di conoscenza:

```
mobile-security-skills/
│
├── skills/                           [Layer 0: Claude Code Skills - Review Manuale]
│   └── ... (inalterati)
│
├── ci/                               [Layer 1: Pipeline CI/CD - Scansione Automatica]
│   ├── github-actions/
│   │   ├── .github/workflows/
│   │   │   ├── mobsf-scan.yml        [MobSF scanning (APK/IPA)]
│   │   │   ├── semgrep-sast.yml      [Semgrep rules per Kotlin/Swift]
│   │   │   └── llm-reviewer.yml      [PR review con LLM locale]
│   │   └── scripts/
│   │       ├── mobsf-api-client.sh   [CLI per MobSF API]
│   │       ├── semgrep-parser.py     [Parse e report SARIF]
│   │       └── llm-reviewer.py       [Ollama/Llama2 integration]
│   │
│   └── gitlab-ci/                    [Alternative: GitLab CI template]
│       ├── .gitlab-ci.yml
│       └── templates/
│
├── semgrep-rules/                    [Layer 2: Regole SAST estratte da skill]
│   ├── android/
│   │   ├── storage-kotlin.yaml       [SharedPrefs, SQLite, Keystore insicuri]
│   │   ├── crypto-kotlin.yaml        [Weak crypto, hardcoded keys]
│   │   ├── auth-kotlin.yaml          [Token storage, session management]
│   │   ├── network-kotlin.yaml       [Cleartext, cert validation bypass]
│   │   ├── platform-kotlin.yaml      [WebView, IPC, deep links insicuri]
│   │   └── resilience-kotlin.yaml    [Anti-tampering, rooting]
│   │
│   ├── ios/
│   │   ├── storage-swift.yaml        [UserDefaults, Keychain, NSLog]
│   │   ├── crypto-swift.yaml         [Weak crypto, hardcoded keys]
│   │   ├── auth-swift.yaml           [Token storage, session]
│   │   ├── network-swift.yaml        [ATS, cert validation, cleartext]
│   │   ├── platform-swift.yaml       [WebView, URL schemes, pasteboard]
│   │   └── resilience-swift.yaml     [Anti-tampering, jailbreak detection]
│   │
│   └── common/
│       ├── dependencies.yaml         [Vulnerable libraries]
│       └── owasp-top-10.yaml         [Cross-platform injection, auth]
│
├── llm-reviewer/                     [Layer 3: Assistente PR con LLM locale]
│   ├── config/
│   │   ├── masvs-context.md          [MASVS v2 completo come context]
│   │   ├── mastg-checklist.yaml      [MASTG test mappings]
│   │   └── semgrep-rules-summary.yaml [Regole Semgrep come reference]
│   │
│   ├── prompts/
│   │   ├── system.md                 [System prompt per reviewer LLM]
│   │   └── diff-analysis.md          [Template per analizzare diff]
│   │
│   └── scripts/
│       ├── pr-diff-extractor.py      [Estrai diff da PR/MR]
│       ├── ollama-client.py          [Client per Ollama/Llama2]
│       ├── reviewer.py               [Main logic - chiama LLM]
│       └── comment-poster.py         [Post comment su PR/GitHub]
│
├── mobsf-integration/                [Layer 4: Wrapper per MobSF API]
│   ├── docker/
│   │   ├── Dockerfile                [MobSF container custom]
│   │   └── docker-compose.yml        [Local MobSF + Ollama stack]
│   │
│   ├── api-client/
│   │   ├── mobsf_client.py           [Python client per REST API]
│   │   └── report_parser.py          [Parse MobSF JSON → findings]
│   │
│   └── scripts/
│       └── scan-and-report.py        [Orchestrate: upload → scan → report]
│
├── documentation/
│   ├── GETTING_STARTED.md
│   ├── INTEGRATION_GUIDE.md
│   ├── SEMGREP_RULES_DEV.md
│   └── LLM_REVIEWER_SETUP.md
│
└── examples/
    ├── kotlin-app/                   [Sample Kotlin app con vulnerabilità]
    │   └── build.gradle.kts          [Configurazione build]
    │
    └── swift-app/                    [Sample Swift app con vulnerabilità]
        └── Package.swift             [SPM config]
```

---

## Layer dettagli e flussi

### **Layer 0: Skills Claude Code (Inalterati)**

Rimangono come strumento manuale di review e pianificazione:
- Invocati da developer durante code review
- Forniscono guidance strutturata
- Generano threat model, checklist, penetration test plan
- Punto di partenza per l'automazione: i pattern nei skill → regole Semgrep

---

### **Layer 1: Pipeline CI/CD (MobSF + Semgrep)**

#### 1.1 **GitHub Actions: `mobsf-scan.yml`**

```yaml
name: Security Scan - MobSF

on:
  push:
    branches: [main, develop]
    paths:
      - 'app/**'
      - 'build.gradle.kts'
  pull_request:
    branches: [main]

jobs:
  mobsf-scan:
    runs-on: ubuntu-latest
    permissions:
      checks: write
      pull-requests: write
    
    services:
      mobsf:
        image: opensecurity/mobile-security-framework-mobsf:latest
        ports:
          - 8000:8000
        options: >-
          --health-cmd="curl -f http://localhost:8000/api/v1/upload || exit 1"
          --health-interval=10s
          --health-timeout=5s
          --health-retries=3

    steps:
      - uses: actions/checkout@v4
      
      - name: Build APK
        run: |
          ./gradlew assembleDebug
      
      - name: Upload to MobSF & Scan
        env:
          MOBSF_API_KEY: ${{ secrets.MOBSF_API_KEY }}
          MOBSF_HOST: http://mobsf:8000
        run: |
          python3 mobsf-integration/api-client/scan_and_report.py \
            --file app/build/outputs/apk/debug/app-debug.apk \
            --host $MOBSF_HOST \
            --api-key $MOBSF_API_KEY \
            --min-score 60 \
            --output mobsf-report.json
      
      - name: Post Results
        if: always()
        uses: actions/upload-artifact@v3
        with:
          name: mobsf-report
          path: mobsf-report.json
      
      - name: Fail on Low Score
        run: |
          SCORE=$(jq '.security_score' mobsf-report.json)
          if [ "$SCORE" -lt 60 ]; then
            echo "❌ Security score too low: $SCORE < 60"
            exit 1
          fi
```

#### 1.2 **GitHub Actions: `semgrep-sast.yml`**

```yaml
name: Security Scan - Semgrep SAST

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main]

jobs:
  semgrep:
    runs-on: ubuntu-latest
    permissions:
      checks: write
      pull-requests: write

    steps:
      - uses: actions/checkout@v4
      
      - uses: returntocorp/semgrep-action@v1
        with:
          config: >-
            p/owasp-mobile
            ./semgrep-rules/android
            ./semgrep-rules/ios
            ./semgrep-rules/common
          generateSarif: true
          sarif-output: semgrep.sarif
      
      - name: Upload SARIF
        uses: github/codeql-action/upload-sarif@v2
        with:
          sarif_file: semgrep.sarif
          category: semgrep-mobile-security
```

#### 1.3 **GitHub Actions: `llm-reviewer.yml`** (PR reviews con LLM locale)

```yaml
name: AI Code Review - MASVS/MASTG

on:
  pull_request:
    branches: [main, develop]
    paths:
      - 'app/src/**'
      - 'Sources/**'

jobs:
  llm-review:
    runs-on: ubuntu-latest
    permissions:
      pull-requests: write

    services:
      ollama:
        image: ollama/ollama:latest
        ports:
          - 11434:11434
        options: >-
          --memory 4g

    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      
      - name: Install dependencies
        run: |
          pip install requests pyyaml
      
      - name: Pull LLM model (Qwen2.5-Coder)
        run: |
          curl http://ollama:11434/api/pull -d '{"name":"qwen2.5-coder:7b"}' \
            -X POST --output /dev/null -s
      
      - name: Generate MASVS context
        run: |
          python3 llm-reviewer/scripts/context_generator.py \
            --masvs semgrep-rules/ \
            --mastg llm-reviewer/config/mastg-checklist.yaml \
            --output llm-reviewer/config/context.md
      
      - name: Extract PR diff & Run Review
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
          OLLAMA_HOST: http://ollama:11434
        run: |
          python3 llm-reviewer/scripts/reviewer.py \
            --pr ${{ github.event.pull_request.number }} \
            --repo ${{ github.repository }} \
            --token $GITHUB_TOKEN \
            --ollama-host $OLLAMA_HOST \
            --model qwen2.5-coder:7b \
            --output review-comment.md
      
      - name: Post Review Comment
        if: always()
        uses: actions/github-script@v7
        with:
          script: |
            const fs = require('fs');
            const comment = fs.readFileSync('review-comment.md', 'utf8');
            
            github.rest.issues.createComment({
              issue_number: context.issue.number,
              owner: context.repo.owner,
              repo: context.repo.repo,
              body: comment
            });
```

---

### **Layer 2: Regole Semgrep (estratte da skill)**

**Esempio: `semgrep-rules/android/storage-kotlin.yaml`** (estratto da `secure-storage-audit/SKILL.md`)

```yaml
rules:
  - id: android-shared-preferences-sensitive-data
    patterns:
      - pattern: |
          $SP.getSharedPreferences(...)
          ...
          $EDITOR.putString($KEY, $SENSITIVE)
      - metavariable-pattern:
          metavariable: $SENSITIVE
          patterns:
            - pattern-either:
              - patterns:
                - pattern: $X
                - metavariable-comparison:
                    comparison: strings_match
                    metavariable: $X
                    value: (password|token|secret|api_key|credential)
    message: >
      ❌ MASVS-STORAGE-1: Sensitive data stored in plain SharedPreferences.
      
      Risk: Attackers can extract SharedPreferences files from backup or direct access.
      Fix: Use EncryptedSharedPreferences (androidx.security.crypto) or DataStore.
    languages: [kotlin, java]
    severity: WARNING
    
  - id: android-keystore-disabled
    patterns:
      - pattern: |
          val keySpec = KeyGenParameterSpec.Builder(...)
          ...
          $KS.setUserAuthenticationRequired(false)
    message: >
      ❌ MASVS-STORAGE-1: Keystore key does not require user authentication.
      Recommendation: setUserAuthenticationRequired(true) for sensitive keys.
    languages: [kotlin, java]
    severity: WARNING

  - id: android-database-cleartext
    patterns:
      - pattern-either:
        - pattern: SQLiteDatabase.openDatabase($PATH, null, SQLiteDatabase.OPEN_READWRITE)
        - pattern: SQLiteOpenHelper($CTX, $NAME, null, ...)
    message: >
      ⚠️ MASVS-STORAGE-1: SQLite database opened without encryption (null factory).
      Fix: Use Room with SQLCipher (@ConstructedBy) or EncryptedDatabase.
    languages: [kotlin, java]
    severity: WARNING
```

**Esempio: `semgrep-rules/ios/network-swift.yaml`** (estratto da `network-security-check/SKILL.md`)

```yaml
rules:
  - id: ios-ats-allows-arbitrary-loads
    patterns:
      - pattern: |
          <dict>
            ...
            <key>NSAllowsArbitraryLoads</key>
            <true/>
            ...
          </dict>
    message: >
      ❌ MASVS-NETWORK-1: NSAllowsArbitraryLoads = YES disables ATS globally.
      
      Risk: App allows cleartext HTTP traffic to any domain.
      Fix: Remove NSAllowsArbitraryLoads, use NSExceptionDomains for specific exemptions.
      
      References:
      - MASTG-TEST-0201: iOS Network Communication
      - OWASP MASVS-NETWORK-1
    languages: [xml]
    severity: ERROR
    
  - id: ios-weak-tls-version
    patterns:
      - pattern-either:
        - pattern: URLSession(..., configuration: $CFG)
        - patterns:
          - pattern: $CFG.tlsMinimumSupportedProtocolVersion = ...
          - metavariable-pattern:
              metavariable: $VERSION
              patterns:
                - pattern-either:
                  - pattern: TLSVersion.TLSv12
                  - pattern: "1.0"
                  - pattern: "1.1"
    message: >
      ⚠️ MASVS-NETWORK-1: TLS version < 1.3 configured.
      Recommendation: Require TLS 1.3 minimum for new connections.
    languages: [swift]
    severity: WARNING
```

---

### **Layer 3: LLM Reviewer (Assistente PR con MASVS/MASTG)**

#### 3.1 **System Prompt** (`llm-reviewer/prompts/system.md`)

```markdown
# Mobile Security Code Reviewer

You are an expert mobile application security reviewer specializing in 
OWASP MASVS v2 and MASTG (Mobile Application Security Testing Guide).

## Your Mission

Analyze code diffs from Android (Kotlin) and iOS (Swift) pull requests.
For each finding:
1. Map to MASVS control (e.g., MASVS-STORAGE-1, MASVS-CRYPTO-2)
2. Explain the risk using MASTG terminology
3. Suggest a concrete fix (code example preferred)
4. Recommend a MASTG test to verify the fix

## MASVS v2 Controls (brief)
- MASVS-STORAGE: Sensitive data at-rest protection
- MASVS-CRYPTO: Cryptography implementation
- MASVS-AUTH: Authentication & authorization
- MASVS-NETWORK: Network communication security
- MASVS-PLATFORM: Platform interaction security (IPC, WebView)
- MASVS-CODE: Code quality & dependencies
- MASVS-RESILIENCE: Anti-tampering, anti-debug
- MASVS-PRIVACY: Privacy controls

## Output Format

For each issue:
```
### Risk: [MASVS-XXX-N] — [Short Title]
**Severity**: CRITICAL | HIGH | MEDIUM | LOW

**Finding**: [Explain what code is doing and why it's risky]

**MASTG Reference**: [e.g., MASTG-TEST-0001: Testing Local Storage]

**Fix Example**:
\`\`\`kotlin
// ❌ Unsafe
val token = getSharedPreferences("app", MODE_PRIVATE).getString("token", null)

// ✅ Safe
val token = EncryptedSharedPreferences.create(context).getString("token", null)
\`\`\`

**Verification**: [How to test the fix with MASTG methodology]
```

## Rules

- Flag only code that introduces or exacerbates security risk
- Explain trade-offs (e.g., when pinning is optional vs. required)
- Cite MASTG test IDs and NowSecure tier classification
- Never assume the developer knows MASVS — explain clearly
```

#### 3.2 **Reviewer Script** (`llm-reviewer/scripts/reviewer.py`)

```python
#\!/usr/bin/env python3
import requests
import json
import yaml
import argparse
import subprocess
from pathlib import Path

class MobileSecurityReviewer:
    def __init__(self, ollama_host, model, masvs_context):
        self.ollama_host = ollama_host
        self.model = model
        self.masvs_context = masvs_context
    
    def fetch_pr_diff(self, repo, pr_number, token):
        """Fetch PR diff from GitHub API"""
        headers = {"Authorization": f"token {token}"}
        url = f"https://api.github.com/repos/{repo}/pulls/{pr_number}"
        
        pr = requests.get(url, headers=headers).json()
        diff_url = pr['url'] + "/files"
        
        files = requests.get(diff_url, headers=headers).json()
        diffs = {}
        for file in files:
            if file['filename'].endswith(('.kt', '.java', '.swift', '.m')):
                diffs[file['filename']] = file['patch']
        
        return diffs
    
    def analyze_diff(self, filename, diff):
        """Call LLM to analyze security issues in diff"""
        
        system_prompt = Path('llm-reviewer/prompts/system.md').read_text()
        context = self.masvs_context
        
        user_prompt = f"""
## File: {filename}

## Code Diff:
\`\`\`diff
{diff}
\`\`\`

## Analysis

Analyze this diff for MASVS/MASTG security issues.
Focus on the actual code changes, not the entire file.
"""
        
        response = requests.post(
            f"{self.ollama_host}/api/generate",
            json={
                "model": self.model,
                "prompt": user_prompt,
                "system": system_prompt,
                "stream": False,
            },
            timeout=60
        )
        
        return response.json()['response']
    
    def generate_pr_comment(self, diffs):
        """Generate a structured PR comment from all findings"""
        
        comment = "## 🔒 Mobile Security Review (OWASP MASVS/MASTG)\n\n"
        
        findings = []
        for filename, diff in diffs.items():
            if not diff.strip():
                continue
            
            print(f"Analyzing {filename}...")
            analysis = self.analyze_diff(filename, diff)
            
            if analysis.strip():
                findings.append({
                    'file': filename,
                    'analysis': analysis
                })
        
        if not findings:
            comment += "✅ No MASVS-mapped security findings.\n"
        else:
            for finding in findings:
                comment += f"\n### {finding['file']}\n"
                comment += finding['analysis'] + "\n"
        
        comment += """
---
**Review Method**: Static analysis with LLM (local model).
**Framework**: OWASP MASVS v2 + MASTG
**Complement with**: Dynamic testing, penetration testing, code review
"""
        
        return comment

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--pr', type=int, required=True)
    parser.add_argument('--repo', required=True)
    parser.add_argument('--token', required=True)
    parser.add_argument('--ollama-host', default='http://localhost:11434')
    parser.add_argument('--model', default='qwen2.5-coder:7b')
    parser.add_argument('--output', default='review-comment.md')
    
    args = parser.parse_args()
    
    # Load MASVS context
    masvs_context = Path('llm-reviewer/config/context.md').read_text()
    
    reviewer = MobileSecurityReviewer(args.ollama_host, args.model, masvs_context)
    
    diffs = reviewer.fetch_pr_diff(args.repo, args.pr, args.token)
    comment = reviewer.generate_pr_comment(diffs)
    
    Path(args.output).write_text(comment)
    print(f"Review comment saved to {args.output}")

if __name__ == '__main__':
    main()
```

---

### **Layer 4: MobSF Integration (APK/IPA Scanning)**

#### 4.1 **MobSF API Client** (`mobsf-integration/api-client/mobsf_client.py`)

```python
import requests
import time
import json
from pathlib import Path
from typing import Optional

class MobSFClient:
    def __init__(self, host: str, api_key: str):
        self.host = host
        self.api_key = api_key
        self.headers = {"Authorization": api_key}
    
    def upload_file(self, file_path: str) -> str:
        """Upload APK/IPA/ZIP and return hash"""
        print(f"📦 Uploading {file_path}...")
        
        with open(file_path, 'rb') as f:
            files = {'file': f}
            r = requests.post(
                f"{self.host}/api/v1/upload",
                files=files,
                headers=self.headers
            )
        
        data = r.json()
        hash_val = data.get('hash')
        print(f"✓ Upload successful. Hash: {hash_val}")
        return hash_val
    
    def scan(self, hash_val: str, scan_type: str = 'apk') -> bool:
        """Start scan"""
        print(f"🔍 Starting {scan_type} scan...")
        
        r = requests.post(
            f"{self.host}/api/v1/scan",
            headers=self.headers,
            data={
                'hash': hash_val,
                'scan_type': scan_type,
                'file_name': f'app.{scan_type}'
            }
        )
        
        if r.status_code == 200:
            print("✓ Scan started")
            return True
        else:
            print(f"✗ Scan failed: {r.text}")
            return False
    
    def get_report(self, hash_val: str, max_wait: int = 300) -> dict:
        """Wait for scan and fetch report"""
        print("⏳ Waiting for scan to complete...")
        
        start = time.time()
        while time.time() - start < max_wait:
            r = requests.post(
                f"{self.host}/api/v1/report_json",
                headers=self.headers,
                data={'hash': hash_val}
            )
            
            if r.status_code == 200:
                data = r.json()
                print("✓ Scan complete")
                return data
            
            time.sleep(10)
        
        print("✗ Scan timeout")
        return None

def scan_and_report(file_path: str, host: str, api_key: str, min_score: int):
    """End-to-end: upload → scan → report"""
    
    client = MobSFClient(host, api_key)
    
    # Determine scan type
    ext = Path(file_path).suffix.lower()
    scan_type = 'apk' if ext == '.apk' else 'ipa' if ext == '.ipa' else 'zip'
    
    # Upload
    hash_val = client.upload_file(file_path)
    
    # Scan
    if not client.scan(hash_val, scan_type):
        exit(1)
    
    # Get report
    report = client.get_report(hash_val)
    
    score = report.get('security_score', 0)
    print(f"\n📊 MobSF Security Score: {score}/100")
    
    if score < min_score:
        print(f"❌ Score below threshold ({min_score})")
        exit(1)
    else:
        print(f"✅ Score acceptable")
    
    return report

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--file', required=True)
    parser.add_argument('--host', default='http://localhost:8000')
    parser.add_argument('--api-key', required=True)
    parser.add_argument('--min-score', type=int, default=60)
    parser.add_argument('--output', default='mobsf-report.json')
    
    args = parser.parse_args()
    report = scan_and_report(args.file, args.host, args.api_key, args.min_score)
    Path(args.output).write_text(json.dumps(report, indent=2))
```

---

## Roadmap di implementazione

### **Fase 1: Foundation (Week 1-2)**
- [ ] Creare struttura di directory (CI, semgrep-rules, llm-reviewer)
- [ ] Scrivere 10-15 regole Semgrep di base (Android + iOS)
- [ ] Documentare il flusso di integrazione

### **Fase 2: MobSF Integration (Week 2-3)**
- [ ] Implementare MobSF API client (Python)
- [ ] GitHub Actions workflow per MobSF
- [ ] Test con app di esempio (vulnerabile)

### **Fase 3: Semgrep CI (Week 3-4)**
- [ ] Integrare Semgrep in GitHub Actions
- [ ] Configurare SARIF output e GitHub code scanning
- [ ] Espandere regole per i casi d'uso comuni

### **Fase 4: LLM Reviewer (Week 4-6)**
- [ ] Setup Ollama + Qwen2.5-Coder in CI
- [ ] Implementare diff extraction + LLM analysis
- [ ] Test su PR campione

### **Fase 5: Polish & Docs (Week 6-7)**
- [ ] Documentazione completa (GETTING_STARTED, integration guide)
- [ ] Esempi per GitHub Actions + GitLab CI
- [ ] Sample Kotlin/Swift app con vulnerabilità
- [ ] CONTRIBUTING guide per aggiungere regole Semgrep

---

## Benefici della struttura

| Aspetto | Valore |
|---------|--------|
| **Automazione** | CI/CD blocca PR se security score < soglia o findings critici |
| **Scalabilità** | Regole Semgrep aggiungibili senza toccheregole SKILL |
| **Educazione** | LLM reviewer spiega ogni finding con MASVS/MASTG mapping |
| **Flessibilità** | Compatibile con GitHub Actions, GitLab CI, Jenkins |
| **Privacy** | Niente cloud — MobSF, Semgrep, LLM tutti locali/on-prem |
| **Costo** | Stack open-source (MobSF, Semgrep OSS, Ollama, GitHub Actions free) |

---

## Risorse di partenza

- **MASTG Demos**: [mas.owasp.org/MASTG/demos](https://mas.owasp.org/MASTG/demos) — esempi di vuln. Kotlin/Swift
- **Semgrep Registry**: [semgrep.dev/r](https://semgrep.dev/r) — regole pubbliche da estendere
- **Ollama Models**: [ollama.ai/models](https://ollama.ai/models) — Qwen2.5-Coder, Mistral, CodeLLaMA
- **MobSF Docs**: [mobsf.github.io](https://mobsf.github.io) — API reference, integration guide

