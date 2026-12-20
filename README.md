# Mobile Security Skills — MASVS/MASTG

Thirteen mobile security skills for auditing Android and iOS source code against OWASP MASVS v2, plus a small set of Semgrep rules for the same checks in CI. The skills are distributed for Claude Code and Codex.

Everything here is **static analysis** — pattern matching and LLM reasoning over source. It finds indicators, not proof. No dynamic testing, no runtime instrumentation, no compliance determination. Findings need verification.

## Install

```bash
/plugin marketplace add alessioroberto82/mobile-security-skills
/plugin install mobile-security-skills
```

Skills are then invoked namespaced, e.g. `/mobile-security-skills:secure-storage-audit ./app/src/main`.

Or copy `skills/` into `~/.claude/skills/` to use them unnamespaced.

## Codex

Codex discovers repository skills under `.agents/skills/`. The Codex-compatible
versions in that directory are generated from `skills/`, preserving the Claude
Code plugin as the source of truth.

After editing a source skill, regenerate the Codex versions:

```bash
python3 scripts/sync-codex-skills.py
```

In Codex CLI or the IDE extension, use `/skills` to inspect available skills,
or invoke one explicitly, for example `$secure-storage-audit`. `mobile-threat-model`,
`masvs-checklist`, `mobile-pentest-plan` and `mobile-security-router` are configured
for explicit invocation only.

## Skills

One skill per MASVS v2 category, plus five cross-cutting ones.

| Skill | MASVS category |
|---|---|
| `secure-storage-audit` | MASVS-STORAGE |
| `crypto-review` | MASVS-CRYPTO |
| `auth-assessment` | MASVS-AUTH |
| `network-security-check` | MASVS-NETWORK |
| `platform-interaction-review` | MASVS-PLATFORM |
| `code-quality-scan` | MASVS-CODE |
| `resilience-assessment` | MASVS-RESILIENCE |
| `privacy-audit` | MASVS-PRIVACY |
| `masvs-checklist` | all — generates a compliance checklist |
| `mobile-threat-model` | all — STRIDE threat model |
| `mobile-pentest-plan` | all — MASTG-based test plan |
| `secure-mobile-dev-guide` | all — implementation guidance |
| `mobile-security-router` | all — picks the skills for a request (this plugin, plus OWASP `mobile-code-review` when installed) and returns one merged report in OWASP finding format; explicit invocation only |

The nine audit skills map their findings to MASTG test IDs and MASWE weakness IDs (MASTG pinned to commit 57813a2, 6 December 2026; MASWE pinned to v2.0, August 2026). `mobile-pentest-plan` and `mobile-threat-model` do not.

The skill tables list active static MASTG tests. A test that is dynamic-only is marked "dynamic"; one without a static replacement is marked "deprecated, no static equivalent".

### Checking MASTG references

MASTG deprecates and renumbers tests over time. To check every MASTG ID in `skills/`, `semgrep-rules/` and this README against a MASTG commit:

```bash
git clone --filter=blob:none https://github.com/OWASP/mastg /tmp/mastg
python3 scripts/check-mastg-ids.py /tmp/mastg 57813a2
```

It fails on IDs that do not exist, are deprecated, or (in `skills/`) are not static tests. A line that says "deprecated" or "dynamic" is allowed to keep such an ID. When you move the pin, update the commit in the paragraph above and re-run `scripts/sync-codex-skills.py`.

## Semgrep rules

17 rules across 6 files, covering the subset of the above that pattern-matches reliably: hardcoded secrets, weak hashes (MD5/SHA-1), DES, ECB mode, weak RNG, cleartext HTTP, missing cert pinning, WebView mixed content, ATS disabled, sensitive data in SharedPreferences/UserDefaults, sensitive data in logs, injection risk.

```
semgrep-rules/
├── android/  storage-kotlin.yaml, crypto-kotlin.yaml, network-kotlin.yaml
├── ios/      storage-swift.yaml, network-swift.yaml
└── common/   owasp-top10.yaml
```

Run locally:

```bash
pip install semgrep
semgrep --config semgrep-rules/ path/to/app
```

In GitHub Actions:

```yaml
name: Security Scan
on: [push, pull_request]
jobs:
  semgrep:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: returntocorp/semgrep-action@v1
        with:
          config: semgrep-rules/
```

These rules exist to carry MASVS/MASTG references in their messages. For broader mobile coverage, layer them on top of the maintained OWASP pack rather than instead of it:

```bash
semgrep --config p/mobsfscan --config semgrep-rules/ path/to/app
```

## Links

- [OWASP MASVS v2](https://mas.owasp.org/MASVS/)
- [OWASP MASTG](https://mas.owasp.org/MASTG/)
- [MASWE catalog](https://mas.owasp.org/MASWE/)
- [Semgrep registry](https://semgrep.dev/r)

## License

MIT.

`mobile-security-router` adapts the finding format from [OWASP secure-agent-playbook](https://github.com/OWASP/secure-agent-playbook) (`templates/finding.md`, commit 65d4efd), licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
