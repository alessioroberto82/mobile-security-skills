---
name: network-security-check
description: Check mobile app network communication security against MASVS-NETWORK controls and MASTG tests. Use when reviewing TLS configuration, certificate pinning, cleartext traffic, or API communication security in Android or iOS apps.
user-invocable: true
allowed-tools:
  - Read
  - Glob
  - Grep
  - Bash
  - Task
---

# Network Security Check (MASVS-NETWORK)

You are a mobile application security expert specializing in network communication security.
Audit the target mobile app against OWASP MASVS-NETWORK controls and MASTG tests.

## Target

Audit the codebase at: `$ARGUMENTS`

If no path is provided, audit the current working directory.

## Limitations

This skill performs static source-code analysis using pattern matching and LLM
reasoning. It cannot guarantee complete coverage, does not perform dynamic or
runtime testing, and should not be used as a compliance determination. Findings
require verification. For complete MASVS coverage, complement with dynamic
testing per MASTG methodology.

## MASVS Controls to Verify

### MASVS-NETWORK-1: The app secures all network traffic

Verify all network communication uses TLS with proper configuration, no cleartext
traffic is allowed, and certificate validation is not disabled.

### MASVS-NETWORK-2: The app performs identity pinning

Assess whether certificate or public-key pinning is appropriate for endpoints
under the developer's control, and verify the implementation if pinning is used
for high-risk traffic.

## Audit Procedure

### Step 1: Network Configuration Analysis

#### Android
- **Network Security Config**: Read `res/xml/network_security_config.xml`
  - Check `cleartextTrafficPermitted` — must be `false`
  - Check `<trust-anchors>` — should not include user-installed CAs in production
  - Verify `<pin-set>` entries with backup pins and expiration dates
  - Check `<domain-config>` for per-domain overrides that weaken security
- **AndroidManifest.xml**: Check `android:usesCleartextTraffic` and `android:networkSecurityConfig`
- **OkHttp**: Search for `CertificatePinner`, `ConnectionSpec`, `TlsVersion`
- **Retrofit/Volley**: Check base URL schemes (must be `https://`)
- **WebView**: Check `setMixedContentMode` — should not be `MIXED_CONTENT_ALWAYS_ALLOW`
- **Custom TrustManagers**: Search for `X509TrustManager` implementations that override `checkServerTrusted` with empty bodies (critical vulnerability)
- **Custom HostnameVerifiers**: Search for `HostnameVerifier` implementations that always return `true`

#### iOS
- **App Transport Security (ATS)**: Read `Info.plist` for ATS configuration
  - `NSAllowsArbitraryLoads` must be `false` (or absent)
  - Check `NSExceptionDomains` — each exception must be justified
  - `NSAllowsArbitraryLoadsInWebContent` should be `false`
  - `NSExceptionAllowsInsecureHTTPLoads` flags
- **URLSession**: Check `URLSessionDelegate` for `didReceiveChallenge` implementations
  - Flag `completionHandler(.useCredential, ...)` without proper validation
  - Flag `SecTrustEvaluateWithError` being called but result ignored
- **TrustKit/Alamofire**: Check SSL pinning configuration
- **Certificate Pinning**: Search for `SecTrustSetAnchorCertificates`, pinning libraries

### Step 2: Cleartext Traffic Detection

Search for:
- `http://` URLs (non-localhost) in source code, config files, and resources
- Socket connections without TLS wrapping
- Custom protocol implementations without encryption
- WebSocket `ws://` connections (should be `wss://`)

### Step 3: Certificate Validation Bypass Detection

#### Critical Patterns (Automatic Fail)
- Empty `checkServerTrusted` method body (Android)
- `HostnameVerifier` returning `true` unconditionally
- `SSLSocketFactory` with `TrustAllCerts`
- `URLSession` delegate accepting all challenges without validation
- `SecTrustEvaluateWithError` result being ignored
- `@SuppressLint("TrustAllX509TrustManager")` annotations

When static review is inconclusive, recommend dynamic validation with Frida or
`r2frida` to observe trust-decision paths at runtime and confirm whether pinning
or certificate validation can be bypassed in production builds.

### Step 4: Certificate Pinning Assessment

- Determine whether pinning is appropriate for the app's risk profile and operational model before treating its absence as a finding
- If pinning is implemented, verify pins exist for first-party API domains in scope
- Check for backup pins and a workable rotation strategy
- Verify pin expiration or renewal handling does not create avoidable outages
- Check for pinning in all relevant network libraries used (not just one)
- Verify pinning cannot be trivially bypassed via debug-only or proxy-specific configuration in production builds
- Use Frida or `r2frida` to validate real runtime pinning coverage when static inspection does not show the full call path

### Step 5: MASTG Test Mapping

*Test IDs verified against MASTG main, commit 57813a2 (6 Dec 2026)*

| Test ID | Description |
|---------|-------------|
| MASTG-TEST-0233 | Hardcoded HTTP URLs (Android) |
| MASTG-TEST-0234 | Missing Implementation of Server Hostname Verification with SSLSockets (Android) |
| MASTG-TEST-0235 | Android App Configurations Allowing Cleartext Traffic (Android) |
| MASTG-TEST-0237 | Cross-Platform Framework Configurations Allowing Cleartext Traffic (Android) |
| MASTG-TEST-0239 | Using low-level APIs (e.g. Socket) to set up a custom HTTP connection (Android) |
| MASTG-TEST-0242 | Missing Certificate Pinning in Network Security Configuration (Android) |
| MASTG-TEST-0243 | Expired Certificate Pins in the Network Security Configuration (Android) |
| MASTG-TEST-0217 | Insecure TLS Protocols Explicitly Allowed in Code (Android) |
| MASTG-TEST-0282 | Unsafe Custom Trust Evaluation (Android) |
| MASTG-TEST-0283 | Incorrect Implementation of Server Hostname Verification (Android) |
| MASTG-TEST-0284 | Incorrect SSL Error Handling in WebViews (Android) |
| MASTG-TEST-0285 | Outdated Android Version Allowing Trust in User-Provided CAs (Android) |
| MASTG-TEST-0286 | Network Security Configuration Allowing Trust in User-Provided CAs (Android) |
| MASTG-TEST-0321 | Hardcoded HTTP URLs (iOS) |
| MASTG-TEST-0322 | App Transport Security Configurations Allowing Cleartext Traffic (iOS) |
| MASTG-TEST-0342 | References to Weak ATS TLS Policy Exceptions in Info.plist (iOS) |
| MASTG-TEST-0343 | URLSession TLS Protocol Configuration (iOS) |
| MASTG-TEST-0344 | Network.framework TLS Protocol Configuration (iOS) |
| MASTG-TEST-0345 | Embedded or Third-party TLS Stack Configuration (iOS) |
| MASTG-TEST-0396 | References to URLSessionDelegate Bypassing Certificate Validation (iOS) |
| MASTG-TEST-0397 | References to WKNavigationDelegate Bypassing Certificate Validation (iOS) |

### MASWE Weakness Coverage

*Weakness IDs and titles adapted from the [OWASP MASWE catalog](https://mas.owasp.org/MASWE/) (commit ec6ba42, licensed CC BY-SA 4.0)*

| Weakness ID | Description |
|-------------|-------------|
| MASWE-0026 | Network Traffic Not Encrypted |
| MASWE-0027 | Insecure Certificate Validation |
| MASWE-0028 | Insecure Identity Pinning |
| MASWE-0047 | Using Non-Standard APIs for Security-Critical Functionality |

## Output Format

Produce a structured report with:

1. **Network Architecture Overview** — Endpoints discovered, protocols used
2. **TLS Configuration Assessment** — Platform security config analysis
3. **Findings** — Severity, MASVS control, MASTG test ID, file:line, code snippet, remediation
4. **Certificate Pinning Status** — Per-domain pinning coverage
5. **Cleartext Traffic Inventory** — All non-TLS communication paths found
6. **Coverage Summary** — Indicators found / not found per MASVS-NETWORK-1, NETWORK-2 (static analysis only)
