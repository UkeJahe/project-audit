---
name: project-audit
description: "Use when asked to audit a project or codebase: find and fix band-aid fixes, security holes, privacy and compliance gaps, bugs and performance problems at the root cause, without hiding errors."
---

# Project Audit

Do a full audit of the entire project and fix everything you find. Fix root causes only. Do not hide problems.

## Ground rules (non-negotiable)
A fix has to remove the cause, not just stop the symptom from showing. None of these count as fixes, and you can't use them unless the user approves:
- Empty or catch-all try/catch or except blocks that swallow errors, or "log and continue" where the failure should stop the work or be handled
- Returning default or empty values (null, [], 0, "") to hide a failure
- Adding ts-ignore, type: ignore, eslint-disable, noqa, `any`, unsafe casts, or lowering linter or compiler strictness
- Skipping, deleting or weakening tests or assertions, or mocking the thing under test
- Removing, disabling or early-returning out of a feature because it errors
- Hardcoding values or special-casing inputs so the output "looks right"
- Adding sleeps, retries or longer timeouts to cover up race conditions or slow code
- Optional chaining or null checks that quietly skip work when the null itself is the bug
- Downgrading or pinning dependencies, or using --force, --legacy-peer-deps or --no-verify, to get around errors
- Silencing warnings or lowering log levels
- Commenting code out instead of fixing it or deleting it

If something really can't be fixed properly right now (it needs credentials, an external service, a product decision or a data migration), do NOT hide it. Leave it failing loudly, mark it with an `AUDIT:` comment that says why, and list it in the report.

Real error handling stays, but it has to:
- catch the narrowest specific error
- handle it in a way that makes sense (retry with a limit and backoff, show the user a clear message, or use a fallback that is actually correct)
- log with enough context to debug it

## Phase 1: Understand before touching anything
1. Map the project: stack, entry points, how to install, run, build and test it, configs, env vars, external services, and where data is stored.
2. Run every existing check (tests, type checker, linter, build, dependency audit) and record the baseline results.
3. Read the code in full. Don't audit based on file names.

## Phase 2: Find existing band-aids
Search the whole codebase, and the git history if there is one, for everything on the forbidden list above. Also look for TODO, FIXME, HACK and XXX comments, dead feature flags, and code paths that can never run. Earlier AI tools or rushed fixes probably added these. For each one, find the real root cause and fix it properly.

## Phase 3: Security
Check for these and fix them:
- Secrets: hardcoded tokens, keys or passwords, committed .env files, secrets in git history, and secrets printed in logs or error messages. Move them to env vars, add the files to .gitignore, and list every secret the user needs to rotate. Don't rotate them yourself.
- Injection: SQL, shell commands, path traversal, eval/exec, template injection, unsafe deserialization (pickle, yaml.load) and SSRF.
- Auth and permissions: every command, endpoint, button and webhook must check who is calling it, on the server side. Never trust IDs, roles, prices or amounts sent by the client. Verify webhook signatures. Check for IDOR.
- Validation and limits on all outside input: user messages, API parameters, uploads and files.
- Rate limiting and abuse/spam protection anywhere users can trigger work.
- Dependencies: known CVEs, and packages that are abandoned or not needed.
- Config: debug mode off in production, no stack traces shown to users, safe CORS, cookie and CSRF settings, least-privilege file permissions, and nothing running as root without a reason.
- Crypto: secure randomness for tokens, proper password hashing, and no homemade crypto.
- Sensitive or personal data must not be logged or exposed.
- Game servers and other client-server code: never trust client events. Validate everything on the server.

## Phase 4: Privacy and legal compliance
First work out what the project is (website, mobile app, bot, API, SaaS), where its users are, and what data it collects. Then check what applies, fix the technical gaps, and flag the legal ones. You are not a lawyer: anything that needs legal judgment goes in the report as "needs review", never as "compliant".

Data inventory (do this first):
- List every piece of personal data collected (names, emails, phone numbers, IPs, device IDs, location, payment info, messages, Discord/user IDs), where it's stored, who it's shared with (third-party APIs, analytics, AI providers), and how long it's kept.
- Remove data that's collected but never used.

Required pieces, wherever they apply:
- Privacy policy and terms of service: these must exist, be linked where users sign up or start using it, and match what the code actually does. If they don't exist, draft them from the data inventory, clearly marked "DRAFT – needs legal review".
- GDPR (EU/UK users): lawful basis, a consent record where consent is needed, the right to access, export and delete data, data minimization, and breach-notification readiness.
- CCPA/CPRA (California) and other US state privacy laws: a "Do Not Sell or Share" option if data is sold or shared for ads, plus access and deletion requests.
- Cookies and tracking: no non-essential cookies, analytics or pixels before consent where that's required (EU/UK). Provide a consent banner with a real "Reject" option, and respect Global Privacy Control signals.
- COPPA and age rules: if kids under 13 could use it, either age-gate or get parental consent. Don't knowingly collect kids' data without it.
- Account deletion: users must be able to delete their account and data from inside the app (required by Apple and Google Play) and actually purge it, including from backups on a stated schedule.
- App stores: Apple privacy nutrition labels and App Tracking Transparency, and the Google Play Data safety form. These must match what the code actually collects.
- SMS, calls and email: TCPA/A2P 10DLC consent and STOP/HELP handling for texts, and CAN-SPAM unsubscribe links and a physical address for marketing email.
- Payments: never store raw card numbers. Use the processor's hosted fields or tokens to stay within PCI DSS.
- Health, financial or kids' data: flag it if present (HIPAA, GLBA, FERPA) and don't guess at compliance.
- Accessibility: check websites and apps against WCAG 2.1 AA (alt text, contrast, keyboard navigation, labels). This matters for ADA risk.
- Platform rules: follow the terms for any platform it runs on (Discord Developer Policy, game platform rules, API providers' terms), including what data you're allowed to store.
- Data sent to AI providers: disclose it in the privacy policy, and don't send secrets or unnecessary personal data.
- Logs and analytics: no personal data in logs without a reason, a set retention period, and IP anonymization where possible.

## Phase 5: Correctness and reliability
Look for:
- race conditions
- missing awaits, and unhandled promise rejections or exceptions
- resource leaks (connections, files, intervals, listeners)
- operations that can run twice and do damage (not idempotent)
- timezone bugs, floating-point math on money, and off-by-one errors
- missing transactions
- graceful shutdown and reconnect logic
- state that breaks when the app restarts after a crash

## Phase 6: Performance and optimization
Measure before you optimize. Look for:
- N+1 queries and missing database indexes
- blocking or synchronous I/O inside async code
- repeated or unneeded API calls (add caching where it's correct)
- polling where events are available
- memory leaks and things that grow without limit (caches, arrays, logs)
- heavy work on hot paths
- oversized bundles or payloads

Give before and after numbers for anything you change. Don't make code harder to read for tiny gains.

## Phase 7: Cleanup
Remove dead code and unused dependencies and files, merge duplicate logic, and make naming and error handling consistent. Don't rewrite the architecture. Put any big refactor ideas in the report instead.

## How to work
- Before fixing anything, write all findings to AUDIT.md, ranked Critical, High, Medium or Low, with file:line for each.
- Fix in order of severity, in small, focused batches.
- For every bug you fix, add a regression test that fails before the fix and passes after it.
- If a test was checking for buggy behavior, you can change it, but explain why in the report.
- Keep existing behavior unless that behavior is the bug.
- Ask the user first before you change a database schema or data, change a public API or command interface, delete files you're unsure about, touch anything in production, or do anything that can't be undone.
- Never push, deploy or run destructive commands.
- After each batch, rerun all the checks. Nothing counts as "fixed" without evidence.

## Final self-check
Before you report, go through your whole diff against the forbidden list. If any change you made hides a problem instead of fixing it, undo it and fix it properly.

## Final report
1. Fixed: a table with severity, file:line, issue, root cause, fix, and how you verified it
2. Security: what you found and fixed, plus the secrets the user needs to rotate
3. Privacy and compliance: which laws and rules likely apply and why, what was fixed in code, what drafts were created, and what needs a lawyer or the user's decision
4. Needs the user's decision: each item with your recommendation
5. Couldn't fix: why, and what's needed to fix it
6. Performance: before and after numbers
7. Checks: baseline results compared with final results
