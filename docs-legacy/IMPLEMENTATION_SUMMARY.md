# Mobile Security Skills → CI/CD Stack — Sintesi Esecutiva

## Il Problema (Stato Attuale)

Hai una collezione di **Skills Claude Code** per audit manuali di sicurezza mobile:
- ✅ Forniscono guidance strutturata su MASVS/MASTG
- ✅ Permettono review profonde con LLM reasoning
- ❌ Non sono automatizzabili in CI/CD
- ❌ Richiedono invocazione manuale per ogni PR
- ❌ Non bloccano PRs con findings critici

---

## La Soluzione (Proposta Architettura)

**Stack multi-layer** che mantiene i skill e aggiunge automazione:

```
┌─────────────────────────────────────────────────────────────┐
│ Layer 0: Manual Review (Skills Claude Code) — Inalterato    │
│ /secure-storage-audit, /crypto-review, /network-check, ... │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ Layer 1: SAST Rules (Semgrep) — Scansione PR Automatica     │
│ 20+ regole Kotlin/Swift estratte dai skill                  │
│ → Commenta PR con finding, blocca se HIGH/CRITICAL         │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ Layer 2: Binary Scanning (MobSF) — Scansione APK/IPA        │
│ Docker container + REST API                                 │
│ → Genera security score, espone CVEs, misconfigurations    │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ Layer 3: Intelligent Review (LLM) — Assistente PR Esperto   │
│ Ollama (Qwen/Llama) + MASVS/MASTG context                   │
│ → Commenta ogni PR con spiegazioni e suggerimenti           │
└─────────────────────────────────────────────────────────────┘
```

### Flusso in PR Automatico

```
1. Developer push PR
   ↓
2. GitHub Actions triggera 3 job parallele:
   a) Semgrep scansiona il diff → commenta con finding
   b) Build APK/IPA → MobSF lo scansiona → score + CVEs
   c) LLM analyzer legge diff → commenta con MASVS mapping
   ↓
3. Se Semgrep HIGH/CRITICAL o MobSF score < 60:
   ✗ PR blocked fino a fix
   ↓
4. Developer corregge → push update → re-run → se OK: merge ✓
```

---

## Cosa è Stato Creato (Struttura)

```
mobile-security-skills/
│
├── ARCHITECTURE.md                    ← Progettazione dettagliata
├── GETTING_STARTED.md                 ← Quick start (2 ore, 4 layer)
├── IMPLEMENTATION_SUMMARY.md          ← Questo file
│
├── skills/                            [Layer 0 — Inalterato]
│   ├── secure-storage-audit/
│   ├── crypto-review/
│   ├── auth-assessment/
│   ├── network-security-check/
│   └── ... (tutti i skill)
│
├── semgrep-rules/                     [Layer 1 — Nuove Regole SAST]
│   ├── android/
│   │   ├── storage-kotlin.yaml        ✓ Creato
│   │   ├── crypto-kotlin.yaml         ✓ Creato
│   │   └── network-kotlin.yaml        ✓ Creato
│   ├── ios/
│   │   ├── storage-swift.yaml         ✓ Creato
│   │   └── network-swift.yaml         ✓ Creato
│   └── common/
│       └── owasp-top10.yaml           ✓ Creato
│
├── ci/                                [Workflows — Nuovi]
│   ├── github-actions/
│   │   └── .github/workflows/
│   │       ├── semgrep-sast.yml       [Da creare]
│   │       ├── mobsf-scan.yml         [Da creare]
│   │       └── llm-reviewer.yml       [Da creare]
│   └── gitlab-ci/
│       └── .gitlab-ci.yml             [Da creare — template]
│
├── mobsf-integration/                 [Layer 2 — MobSF API Client]
│   ├── api-client/
│   │   └── mobsf_client.py            [Da creare]
│   └── scripts/
│       └── scan-and-report.py         [Da creare]
│
├── llm-reviewer/                      [Layer 3 — LLM Code Review]
│   ├── config/
│   │   ├── masvs-context.md           [Da creare]
│   │   └── mastg-checklist.yaml       [Da creare]
│   ├── prompts/
│   │   ├── system.md                  [Da creare]
│   │   └── diff-analysis.md           [Da creare]
│   └── scripts/
│       ├── reviewer.py                [Da creare]
│       └── pr-diff-extractor.py       [Da creare]
│
└── documentation/                     [Docs — Aggiungi]
    ├── SEMGREP_RULES_DEV.md           [Come scrivere nuove regole]
    └── LLM_REVIEWER_SETUP.md          [Setup locale Ollama]
```

---

## Layer by Layer: Cosa Puoi Fare Adesso

### Layer 0: Skill Claude Code (✅ Già fatto)

**Usa i skill manuali:**

```bash
# Nel tuo progetto mobile
/secure-storage-audit app/src/
/crypto-review app/src/
/network-security-check app/src/
```

**Output**: Dettagli completi di vulnerabilità + mapping MASVS/MASTG.

---

### Layer 1: Semgrep SAST in PR (⏱️ 30 min)

**Regole già create:**
- ✅ Hardcoded secrets (Kotlin, Swift, common)
- ✅ SharedPreferences plaintext (Android)
- ✅ UserDefaults plaintext (iOS)
- ✅ Cleartext HTTP (Android, iOS)
- ✅ Weak crypto: MD5, DES, ECB mode (Android)
- ✅ ATS disabled (iOS)
- ✅ Logging di dati sensibili

**Copia nel tuo repo:**

```bash
mkdir -p .semgrep
cp mobile-security-skills/semgrep-rules/* .semgrep/
```

**Testa localmente:**

```bash
pip install semgrep
semgrep --config .semgrep/ app/src/
```

**Aggiungi a GitHub Actions:**

Vedi `GETTING_STARTED.md` §1.2

**Risultato**: Ogni PR ottiene commenti Semgrep con finding e MASVS mapping.

---

### Layer 2: MobSF Scanning (⏱️ 45 min)

**Setup:**

```bash
# Copia client MobSF
cp -r mobile-security-skills/mobsf-integration ./ci/mobsf

# Genera API key in MobSF UI
# Settings → API Key → salva in GitHub Secrets
```

**Aggiungi a GitHub Actions:**

Vedi `GETTING_STARTED.md` §2.2

**Risultato**: Ogni PR blocca se security score < 60, mostra CVEs.

---

### Layer 3: LLM Reviewer (⏱️ 60 min setup)

**Setup locale (test):**

```bash
# Installa Ollama
brew install ollama

# Scarica modello
ollama pull qwen2.5-coder:7b

# Testa
curl http://localhost:11434/api/generate \
  -d '{"model":"qwen2.5-coder:7b","prompt":"Che cos'\''è MASVS?"}'
```

**In CI:**

Usa Docker service con Ollama (vedi `GETTING_STARTED.md` §3.2)

**Risultato**: Ogni PR ottiene commento intelligente con spiegazioni MASVS/MASTG.

---

## Roadmap Implementazione

### 🟢 Phase 1: Foundation (Completato)
- ✅ Architettura documentata
- ✅ 9 regole Semgrep create (Android + iOS)
- ✅ Quick start guide scritto

### 🟡 Phase 2: Quick Wins (2 ore — puoi fare subito)
- [ ] Copia regole Semgrep nel tuo repo
- [ ] Testa `semgrep --config .semgrep/ app/src/`
- [ ] Aggiungi `semgrep-sast.yml` a `.github/workflows/`
- [ ] Push PR di test → verifica che Semgrep commenta

### 🟠 Phase 3: MobSF Integration (4 ore)
- [ ] Copia MobSF client Python
- [ ] Setup MobSF API key
- [ ] Aggiungi `mobsf-scan.yml` workflow
- [ ] Test con APK release build

### 🔴 Phase 4: LLM Reviewer (6 ore)
- [ ] Setup Ollama locale (test)
- [ ] Copia script LLM reviewer
- [ ] Aggiungi `llm-reviewer.yml` workflow
- [ ] Test su PR vera

### ⚪ Phase 5: Polish (4 ore)
- [ ] Aggiungi più regole Semgrep (auth, platform, resilience)
- [ ] Customizza system prompt LLM per tuo contesto
- [ ] Documenta nel team

**Timeline totale**: ~20 ore per stack completo (o 2 ore solo Layer 1)

---

## Benefici Immediati

| Layer | Tempo | Beneficio |
|-------|--------|----------|
| Layer 1 (Semgrep) | 30 min | Blocca hardcoded secrets, cleartext HTTP, weak crypto in ogni PR |
| Layer 2 (MobSF) | +45 min | Scansione binaria APK/IPA, blocco su security score basso |
| Layer 3 (LLM) | +60 min | Assistente intelligente spiega ogni finding con MASVS/MASTG context |

---

## Prossimi Step

1. **Leggi GETTING_STARTED.md** — implemntazione incrementale
2. **Leggi ARCHITECTURE.md** — dettagli tecnici e flussi
3. **Inizia Layer 1**: Copia `.semgrep/` e testa localmente
4. **Aggiungi Layer 2/3**: Una per volta, una per settimana
5. **Contribuisci**: Pull request con nuove regole Semgrep

---

## Referenze

- **OWASP MASVS v2**: https://mas.owasp.org/MASVS/
- **OWASP MASTG**: https://mas.owasp.org/MASTG/
- **Semgrep**: https://semgrep.dev/r
- **MobSF**: https://mobsf.github.io/
- **Ollama**: https://ollama.ai/

