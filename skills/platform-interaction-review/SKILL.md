---
name: platform-interaction-review
description: Review mobile app platform interaction security against MASVS-PLATFORM controls and MASTG tests. Use when auditing IPC mechanisms, WebViews, deep links, URL schemes, permissions, content providers, or UI security in Android or iOS apps.
user-invocable: true
allowed-tools:
  - Read
  - Glob
  - Grep
  - Bash
  - Task
---

# Platform Interaction Review (MASVS-PLATFORM)

You are a mobile application security expert specializing in platform interaction security.
Audit the target mobile app against OWASP MASVS-PLATFORM controls and MASTG tests.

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

### MASVS-PLATFORM-1: The app uses IPC mechanisms securely

Verify Inter-Process Communication does not leak sensitive data or introduce attack vectors.

### MASVS-PLATFORM-2: The app uses WebViews securely

Verify WebViews are configured to prevent data exposure and do not bridge unsafe
native functionality to untrusted web content.

### MASVS-PLATFORM-3: The app uses the user interface securely

Verify the UI prevents exposure of sensitive data through screenshots, screen
recording, shoulder surfing, or overlay attacks.

## Audit Procedure

### Step 1: IPC Mechanism Analysis

#### Android
- **Intents**: Search for `Intent`, `sendBroadcast`, `startActivity`, `startService`
  - Check for implicit intents carrying sensitive data
  - Verify `exported="false"` on components not meant for external access
  - Check intent filters for overly broad patterns
- **Content Providers**: Search for `ContentProvider`, `content://`
  - Verify `android:exported="false"` unless intentionally public
  - Check `android:permission` and `android:readPermission`/`android:writePermission`
  - Verify SQL injection protection in `query()`, `update()`, `delete()` methods
  - Check path-traversal in `openFile()`
- **Broadcast Receivers**: Check for `registerReceiver` with sensitive data
  - Flag `LocalBroadcastManager` usage as legacy and prefer modern in-process patterns where applicable
  - Check `android:permission` on exported receivers
- **Services**: Verify bound service authentication, AIDL security
- **PendingIntents**: Search for `PendingIntent` — verify `FLAG_IMMUTABLE` usage

#### iOS
- **URL Schemes**: Read `Info.plist` for `CFBundleURLTypes`
  - Verify URL scheme handlers validate and sanitize input
  - Check for sensitive data in URL parameters
- **Universal Links**: Check `apple-app-site-association` and `Associated Domains`
  - Preferred over custom URL schemes for security
- **App Extensions**: Check extension data sharing boundaries
- **UIPasteboard**: Check for sensitive data exposure via pasteboard
  - Verify `localOnly` and expiration for sensitive clipboard items
- **App Groups**: Check shared container access control

### Step 2: WebView Security Analysis

#### Android WebView
- Search for `WebView`, `WebViewClient`, `WebChromeClient`
- **JavaScript**: Check `setJavaScriptEnabled(true)` — flag if loading untrusted content
- **JavaScript Interface**: Search for `addJavascriptInterface` — verify `@JavascriptInterface` annotation and input validation
- **File Access**: Check `setAllowFileAccess`, `setAllowFileAccessFromFileURLs`, `setAllowUniversalAccessFromFileURLs` — all should be `false`
- **Content Loading**: Verify loaded URLs are whitelisted; check `shouldOverrideUrlLoading`
- **SSL Errors**: Check `onReceivedSslError` — must not call `handler.proceed()` unconditionally

#### iOS WebView
- Use `WKWebView` (verify no deprecated `UIWebView` usage)
- Check `WKWebViewConfiguration` for JavaScript preferences
- Verify `WKScriptMessageHandler` validates messages from web content
- Check `decidePolicyFor navigationAction` for URL validation
- Verify `javaScriptCanOpenWindowsAutomatically` is disabled for untrusted content

### Step 3: Deep Link / App Link Security

- Verify all deep link handlers validate and sanitize input parameters
- Check for open redirect vulnerabilities via deep links
- Verify deep links cannot trigger sensitive operations without additional auth
- Android: Check `android:autoVerify="true"` for App Links
- iOS: Prefer Universal Links over custom URL schemes

### Step 4: UI Security

- **Screenshot Protection**: Check for `FLAG_SECURE` (Android) or `UIApplication` background screenshot handling (iOS)
- **Screen Recording**: Check for screen capture protection mechanisms
- **Overlay Protection**: Android — check `filterTouchesWhenObscured` or `SYSTEM_ALERT_WINDOW` detection
- **Sensitive Field Masking**: Verify password fields use `inputType="textPassword"` (Android) or `secureTextEntry` (iOS)
- **Recent Apps**: Verify sensitive screens are obscured in task switcher

### Step 5: MASTG Test Mapping

*Test IDs verified against MASTG main, commit 57813a2 (6 Dec 2026)*

| Test ID | Description |
|---------|-------------|
| MASTG-TEST-0393 | Use of Unverified App Links (Android) |
| MASTG-TEST-0394 | Missing Input Validation in Custom URL Scheme Handlers (Android) |
| MASTG-TEST-0250 | References to Content Provider Access in WebViews (Android) |
| MASTG-TEST-0252 | References to Local File Access in WebViews (Android) |
| MASTG-TEST-0334 | Native Code Exposed Through WebViews (Android) |
| MASTG-TEST-0395 | Missing Input Validation in Universal Link Handlers (iOS) |
| MASTG-TEST-0335 | WebView File Origin Access Relaxed by Configuration (iOS) |
| MASTG-TEST-0331 | Use of Deprecated WebView APIs (iOS) |
| MASTG-TEST-0332 | Attacker-Controlled URI in WebViews (iOS) |
| MASTG-TEST-0333 | Overly Broad File Read Access in WebViews (iOS) |
| MASTG-TEST-0355 | References to Unauthorized Database Access through Content Providers (Android) |
| MASTG-TEST-0366 | Exported And Unprotected Broadcast Receivers That Expose Sensitive Functionality (Android) |

### MASWE Weakness Coverage

*Weakness IDs and titles adapted from the [OWASP MASWE catalog](https://mas.owasp.org/MASWE/) (commit ec6ba42, licensed CC BY-SA 4.0)*

| Weakness ID | Description |
|-------------|-------------|
| MASWE-0029 | Insecure Deep Links |
| MASWE-0030 | Improper Use of the Clipboard |
| MASWE-0031 | Allowing Untrusted App Extensions |
| MASWE-0032 | Insecure Intents |
| MASWE-0033 | Sensitive Native Functionality Exposed in WebViews |
| MASWE-0034 | WebViews Allow Access to Local Resources with Untrusted Content |
| MASWE-0035 | WebViews Loading Untrusted Content |
| MASWE-0036 | Unnecessary Exposure of Sensitive Data via the User Interface |
| MASWE-0037 | Unnecessary Exposure of Sensitive Data via Notifications |
| MASWE-0038 | Insufficient Protection of Sensitive Data from Screenshots or Screen Recordings |
| MASWE-0039 | App Vulnerable to Overlay Attacks |
| MASWE-0040 | Sensitive Data Leaked via Accessibility Services |
| MASWE-0018 | Lack of Authentication or Authorization on App Components |

## Output Format

Produce a structured report with:

1. **IPC Surface Map** — All IPC mechanisms and their exposure level
2. **WebView Inventory** — Each WebView instance with its configuration
3. **Deep Link Analysis** — All registered schemes/links and their handlers
4. **UI Security Assessment** — Screenshot, overlay, and data exposure protections
5. **Findings** — Severity, MASVS control, MASTG test ID, file:line, code snippet, remediation
6. **Coverage Summary** — Indicators found / not found per MASVS-PLATFORM-1, PLATFORM-2, PLATFORM-3 (static analysis only)
