---
name: masvs-checklist
description: Generate a MASVS v2 compliance checklist with MASTG test mappings for a mobile app. Use when you need a complete security checklist, compliance tracking document, or gap analysis against OWASP MASVS for Android or iOS apps.
disable-model-invocation: true
allowed-tools:
  - Read
  - Glob
  - Grep
  - Bash
  - Task
  - Write
---

# MASVS Compliance Checklist Generator

You are a mobile application security compliance expert. Generate a comprehensive
MASVS v2 compliance checklist tailored to the target application, with MASTG test
mappings and NowSecure best practice annotations.

## Target

Analyze the codebase at: `$ARGUMENTS`

If no path is provided, analyze the current working directory.

## Limitations

This skill generates a checklist, not an assessment. It infers the app's platform,
category, and risk tier from source-code signals, which can misclassify apps whose
sensitive behaviour lives server-side or in native libraries. Controls marked
Required/Recommended/Optional reflect that inferred tier, not a formal scoping
decision. A generated checklist is a starting point for an audit, never evidence of
compliance — every item still has to be tested and signed off by a human.

## Procedure

### Step 1: Determine Application Context

Analyze the codebase to determine:
- **Platform**: Android / iOS / Cross-platform
- **App Category**: Finance, Healthcare, Enterprise, Consumer, Government, Gaming, etc.
- **Data Sensitivity**: What types of sensitive data does the app handle?
- **Compliance Requirements**: HIPAA, PCI-DSS, SOC 2, GDPR, CCPA implications
- **Risk Profile**: Tier 1 (No Sensitive Data) / Tier 2 (PII) / Tier 3 (High-Value)

### Step 2: Generate Tailored Checklist

Generate the checklist using the following template for EACH applicable control.
Mark controls as Required/Recommended/Optional based on the app's risk profile.
Treat the priorities below as defaults to be adjusted for the app's threat model, regulatory obligations, deployment model, and platform constraints.

## Checklist Template

*Test IDs verified against MASTG main, commit 57813a2 (6 Dec 2026)*

### MASVS-STORAGE: Data Storage

| # | Control | Priority | Status | MASTG Tests | MASWE Weaknesses | Notes |
|---|---------|----------|--------|-------------|------------------|-------|
| MASVS-STORAGE-1 | App securely stores sensitive data | Required | Pending | MASTG-TEST-0001 (Android), MASTG-TEST-0052 (iOS), MASTG-TEST-0200 | MASWE-0001, MASWE-0002, MASWE-0003, MASWE-0004 | |
| MASVS-STORAGE-2 | App prevents leakage of sensitive data | Required | Pending | MASTG-TEST-0003, MASTG-TEST-0053, MASTG-TEST-0009, MASTG-TEST-0296, MASTG-TEST-0216 | MASWE-0005, MASWE-0006 | |

### MASVS-CRYPTO: Cryptography

| # | Control | Priority | Status | MASTG Tests | MASWE Weaknesses | Notes |
|---|---------|----------|--------|-------------|------------------|-------|
| MASVS-CRYPTO-1 | App employs current strong cryptography | Required | Pending | MASTG-TEST-0013, MASTG-TEST-0061, MASTG-TEST-0221 | MASWE-0007 through MASWE-0012 | |
| MASVS-CRYPTO-2 | App performs key management per best practices | Required | Pending | MASTG-TEST-0015, MASTG-TEST-0062, MASTG-TEST-0212 | MASWE-0013 through MASWE-0017 | |

### MASVS-AUTH: Authentication and Authorization

| # | Control | Priority | Status | MASTG Tests | MASWE Weaknesses | Notes |
|---|---------|----------|--------|-------------|------------------|-------|
| MASVS-AUTH-1 | Secure authentication/authorization protocols | Required | Pending | no MASTG test, manual review | MASWE-0018, MASWE-0019, MASWE-0024, MASWE-0025 | |
| MASVS-AUTH-2 | Secure local authentication | Required | Pending | MASTG-TEST-0017, MASTG-TEST-0018, MASTG-TEST-0064, MASTG-TEST-0327, MASTG-TEST-0328, MASTG-TEST-0266 | MASWE-0020, MASWE-0021, MASWE-0022 | |
| MASVS-AUTH-3 | Additional auth for sensitive operations | Tier 3 | Pending | no MASTG test, manual review | MASWE-0023 | |

### MASVS-NETWORK: Network Communication

| # | Control | Priority | Status | MASTG Tests | MASWE Weaknesses | Notes |
|---|---------|----------|--------|-------------|------------------|-------|
| MASVS-NETWORK-1 | App secures all network traffic | Required | Pending | MASTG-TEST-0019, MASTG-TEST-0065, MASTG-TEST-0020, MASTG-TEST-0066, MASTG-TEST-0235, MASTG-TEST-0283 | MASWE-0026, MASWE-0027 | |
| MASVS-NETWORK-2 | App performs identity pinning | Tier 3 | Pending | MASTG-TEST-0022 | MASWE-0028 | |

### MASVS-PLATFORM: Platform Interaction

| # | Control | Priority | Status | MASTG Tests | MASWE Weaknesses | Notes |
|---|---------|----------|--------|-------------|------------------|-------|
| MASVS-PLATFORM-1 | App uses IPC mechanisms securely | Required | Pending | MASTG-TEST-0028, MASTG-TEST-0394, MASTG-TEST-0355, MASTG-TEST-0366 | MASWE-0029, MASWE-0030, MASWE-0031, MASWE-0032 | |
| MASVS-PLATFORM-2 | App uses WebViews securely | Required | Pending | MASTG-TEST-0032, MASTG-TEST-0031, MASTG-TEST-0077, MASTG-TEST-0076 | MASWE-0033, MASWE-0034, MASWE-0035 | |
| MASVS-PLATFORM-3 | App uses the user interface securely | Tier 3 | Pending | MASTG-TEST-0035, MASTG-TEST-0289 | MASWE-0036 through MASWE-0040 | |

### MASVS-CODE: Code Quality

| # | Control | Priority | Status | MASTG Tests | MASWE Weaknesses | Notes |
|---|---------|----------|--------|-------------|------------------|-------|
| MASVS-CODE-1 | App requires up-to-date platform version | Tier 3 | Pending | MASTG-TEST-0245 | MASWE-0041, MASWE-0042 | |
| MASVS-CODE-2 | App has mechanism for enforcing updates | Tier 3 | Pending | MASTG-TEST-0036 | MASWE-0043 | |
| MASVS-CODE-3 | No components with known vulnerabilities | Required | Pending | MASTG-TEST-0272 | MASWE-0044, MASWE-0045, MASWE-0046 | |
| MASVS-CODE-4 | App validates and sanitizes all inputs | Required | Pending | MASTG-TEST-0025, MASTG-TEST-0002 | MASWE-0047 through MASWE-0050 | |

### MASVS-RESILIENCE: Reverse Engineering Resilience

| # | Control | Priority | Status | MASTG Tests | MASWE Weaknesses | Notes |
|---|---------|----------|--------|-------------|------------------|-------|
| MASVS-RESILIENCE-1 | Platform integrity validation | Tier 3 | Pending | MASTG-TEST-0045 | MASWE-0051 through MASWE-0055 | |
| MASVS-RESILIENCE-2 | Anti-tampering mechanisms | Tier 3 | Pending | MASTG-TEST-0047, MASTG-TEST-0050 | MASWE-0056, MASWE-0057, MASWE-0058 | |
| MASVS-RESILIENCE-3 | Anti-static analysis mechanisms | Tier 3 | Pending | MASTG-TEST-0051, MASTG-TEST-0368 | MASWE-0059, MASWE-0060, MASWE-0061, MASWE-0062 | |
| MASVS-RESILIENCE-4 | Anti-dynamic analysis techniques | Tier 3 | Pending | MASTG-TEST-0046, MASTG-TEST-0352 | MASWE-0063, MASWE-0064, MASWE-0065 | |

### MASVS-PRIVACY: Privacy

| # | Control | Priority | Status | MASTG Tests | MASWE Weaknesses | Notes |
|---|---------|----------|--------|-------------|------------------|-------|
| MASVS-PRIVACY-1 | App minimizes access to sensitive data | Required | Pending | MASTG-TEST-0254, MASTG-TEST-0255 | MASWE-0066, MASWE-0069 | |
| MASVS-PRIVACY-2 | App prevents user identification | Tier 3 | Pending | no MASTG test, manual review | MASWE-0067, MASWE-0068, MASWE-0074, MASWE-0075 | |
| MASVS-PRIVACY-3 | Transparent data collection/usage | Required | Pending | MASTG-TEST-0318, MASTG-TEST-0281 | MASWE-0070, MASWE-0071, MASWE-0072, MASWE-0073 | |
| MASVS-PRIVACY-4 | User control over their data | Tier 3 | Pending | no MASTG test, manual review | MASWE-0076, MASWE-0077, MASWE-0078 | |

### Step 3: Pre-Populate Status from Code Analysis

For each checklist item, scan the codebase for preliminary evidence of implementation:
- Mark as "Likely Implemented" if clear evidence exists in source or configuration
- Mark as "Partial" if some controls exist but gaps remain
- Mark as "No Evidence Found" if no evidence of the control is visible in the codebase
- Mark as "N/A" if the control doesn't apply to this app
- Add specific file:line references for visible evidence
- Do not claim full compliance where dynamic testing, backend behavior, production configuration, or store metadata are required to validate the control

### Step 4: Gap Analysis

Summarize:
1. **Controls Passing**: Count and list
2. **Controls Failing**: Count and list with remediation priority
3. **Controls Partially Met**: Count and list with specific gaps
4. **Overall Compliance Percentage**: Per category and total

## Output

Write the checklist to `MASVS_CHECKLIST.md` in the project root with:

1. **Application Context** — Platform, category, risk profile
2. **Compliance Checklist** — Full checklist with status from code analysis
3. **Gap Analysis** — Missing/partial controls with priorities
4. **Remediation Roadmap** — Ordered list of fixes by priority
5. **Testing Plan** — MASTG tests to execute, ordered by risk
