# Getting Started: Da Skills Claude Code a CI/CD Automatizzato

## Scenario

Hai un repo Kotlin o Swift. Vuoi:
1. **Scansione statica automatica** in PR (Semgrep + MobSF)
2. **Assistente intelligente** che spiega i finding con MASVS/MASTG
3. **Mantenere** i skill Claude Code per review manuali profonde

Questo file ti guida a implementare un layer per volta.

---

## Layer 0: Usa i skill Claude Code (oggi)

Se stai in Claude Code e vuoi fare una review manuale:

```bash
/secure-storage-audit ./app/src/main
/crypto-review ./app/src/main
/network-security-check ./app/src/main
```

Leggi il report di output → trasforma i finding in test case o regole Semgrep.

**Beneficio**: Impari il MASVS/MASTG mapping prima di automatizzare.

---

## Layer 1: Primo Semgrep in PR (veloce, 30 min)

### 1.1 Copia le regole base

```bash
mkdir -p .semgrep
cp mobile-security-skills/semgrep-rules/android/*.yaml .semgrep/
cp mobile-security-skills/semgrep-rules/ios/*.yaml .semgrep/
cp mobile-security-skills/semgrep-rules/common/*.yaml .semgrep/
```

### 1.2 GitHub Actions: `mobsf-scan.yml` minimale

```yaml
# .github/workflows/security-scan.yml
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
          sarif-output: semgrep.sarif
      
      - name: Upload SARIF
        uses: github/codeql-action/upload-sarif@v2
        with:
          sarif_file: semgrep.sarif
```

### 1.3 Testa localmente

```bash
# Installa Semgrep
pip install semgrep

# Scansiona il tuo codice
semgrep --config .semgrep/ app/src/
```

**Output**: Troverai vulnerabilità comuni (hardcoded secrets, cleartext traffic, weak crypto).

**Tempo**: ~30 min per configurare, ~5 min per run.

---

## Layer 2: MobSF in CI (45 min)

### 2.1 Copia lo script MobSF client

```bash
cp -r mobile-security-skills/mobsf-integration ./ci/mobsf
```

### 2.2 GitHub Actions: `mobsf-scan.yml`

```yaml
# .github/workflows/mobsf-scan.yml
name: Security Scan - MobSF

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main]

jobs:
  mobsf:
    runs-on: ubuntu-latest
    permissions:
      checks: write
    
    services:
      mobsf:
        image: opensecurity/mobile-security-framework-mobsf:latest
        ports:
          - 8000:8000
        options: >-
          --memory 4g
          --health-cmd="curl -f http://localhost:8000/api/v1/upload || exit 1"
          --health-interval=10s

    steps:
      - uses: actions/checkout@v4
      
      - name: Build APK
        run: ./gradlew assembleDebug
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      
      - name: Scan with MobSF
        env:
          MOBSF_API_KEY: ${{ secrets.MOBSF_API_KEY }}
        run: |
          pip install requests pyyaml
          python3 ci/mobsf/api-client/mobsf_client.py \
            --file app/build/outputs/apk/debug/app-debug.apk \
            --host http://mobsf:8000 \
            --api-key $MOBSF_API_KEY \
            --min-score 60 \
            --output mobsf-report.json
      
      - name: Upload report
        if: always()
        uses: actions/upload-artifact@v3
        with:
          name: mobsf-report
          path: mobsf-report.json
```

### 2.3 Genera la MOBSF_API_KEY

Nel container MobSF:
```bash
docker exec -it <container-id> \
  python3 manage.py changepassword admin

# Poi in web UI, Settings → API Key
```

Salva in GitHub: **Settings → Secrets → MOBSF_API_KEY**

**Output**: Report JSON con security score. Se < 60, fallisce la PR.

---

## Layer 3: LLM Reviewer in PR (60 min setup)

### 3.1 Copia lo script reviewer

```bash
cp -r mobile-security-skills/llm-reviewer ./ci/
```

### 3.2 GitHub Actions: `llm-reviewer.yml`

```yaml
# .github/workflows/llm-reviewer.yml
name: AI Code Review - MASVS/MASTG

on:
  pull_request:
    branches: [main, develop]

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
          --memory 6g

    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      
      - name: Install dependencies
        run: pip install requests pyyaml
      
      - name: Pull LLM model
        run: |
          curl http://ollama:11434/api/pull \
            -d '{"name":"qwen2.5-coder:7b"}' -X POST \
            --output /dev/null -s
      
      - name: Run LLM Review
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
        run: |
          python3 ci/llm-reviewer/scripts/reviewer.py \
            --pr ${{ github.event.pull_request.number }} \
            --repo ${{ github.repository }} \
            --token $GITHUB_TOKEN \
            --ollama-host http://ollama:11434 \
            --model qwen2.5-coder:7b \
            --output review.md
      
      - name: Post Review
        uses: actions/github-script@v7
        with:
          script: |
            const fs = require('fs');
            const comment = fs.readFileSync('review.md', 'utf8');
            github.rest.issues.createComment({
              issue_number: context.issue.number,
              owner: context.repo.owner,
              repo: context.repo.repo,
              body: comment
            });
```

### 3.3 Test locale con Ollama

```bash
# Installa Ollama (macOS/Linux)
brew install ollama

# Avvia in background
ollama serve &

# Scarica il modello
ollama pull qwen2.5-coder:7b

# Testa l'API
curl http://localhost:11434/api/generate \
  -d '{"model":"qwen2.5-coder:7b","prompt":"Che cos''è MASVS?"}'
```

**Output**: Commento strutturato su ogni PR con finding + fix.

---

## Checklist veloce (pronta in 2 ore)

- [ ] Clona `mobile-security-skills`
- [ ] Copia `.semgrep/` nel tuo repo
- [ ] Aggiungi `semgrep-scan.yml` a `.github/workflows/`
- [ ] Testa localmente: `semgrep --config .semgrep/ app/src/`
- [ ] Push a un branch e apri PR → Semgrep commenta i finding
- [ ] (Opzionale) Aggiungi MobSF workflow se hai CI che builda APK
- [ ] (Opzionale) Aggiungi LLM reviewer per comentari intelligenti

---

## Troubleshooting

### Semgrep non trova nulla
- Controlla che il path sia corretto: `semgrep --config .semgrep/ app/src/`
- Verifica che `.yaml` file siano validi: `yamllint .semgrep/*.yaml`

### MobSF API timeout
- Aumenta timeout in script: `max_wait=600` (10 min)
- Controlla che MobSF container sia healthy: `docker ps`

### LLM reviewer non commenta
- Controlla che Ollama sia running: `curl http://localhost:11434/api/tags`
- Verifica il modello: `ollama list`
- Cerca log: `docker logs -f <ollama-container>`

---

## Prossimi passi

1. **Aggiungi regole custom**: Leggi [SEMGREP_RULES_DEV.md](./documentation/SEMGREP_RULES_DEV.md)
2. **Estendi il LLM reviewer**: Personalizza prompt in `llm-reviewer/prompts/`
3. **Integra nel tuo CI**: GitHub Actions, GitLab CI, Jenkins — usa i template in `ci/`
4. **Contribuisci indietro**: Pull request con nuove regole/miglioramenti

---

## Referenze

- **MASVS v2**: https://mas.owasp.org/MASVS/
- **MASTG**: https://mas.owasp.org/MASTG/
- **Semgrep Rules**: https://semgrep.dev/r
- **MobSF API**: https://mobsf.github.io/docs/
- **Ollama Models**: https://ollama.ai/models

