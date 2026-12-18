# Changes

## 0.3.0, 16 December 2026

- **Scan first, then ask only the serious unknowns.** At most three cards of four questions. "Not sure" becomes a find-out step. Everything else waits for Going deeper.
- **A scorecard replaces the letter grade.** The score counts only what was looked at, so an unanswered check no longer drags it down. Twelve rows, one per way a thief gets in, rated Open, Weak, Good or Not scanned.
- **Next steps by how serious they are:** Serious, Important, Minor, shortest first, each with minutes and who does it.
- **New fields.** Each area has `way_in`, each check a short `do`, and each problem in a results file must say what was `found`. No check was added, removed or renamed.

## 0.2.0, 16 December 2026

Fixes from the first real run. No check was added, removed or renamed.

- **Broken or misleading checks fixed.** LAPTOP-03 is now a question with the exact System Settings path, because `tccutil list` does not exist. A browser whose add-on folder cannot be read is recorded as not checked, never as "no add-ons" (LAPTOP-05). The code history scan (CODE-02) uses a faster method that finishes on large projects, skips copies of other people's tools, and only counts real-looking keys. The search for agents that act without asking (AGENT-02) now catches approvals of whole connectors and reads block rules and hooks.
- **Fewer false alarms.** Agent settings scans skip folder paths and web addresses with no password (AGENT-04). A key only counts when the key itself follows its header line (AGENT-05, CODE-02). Old chat logs are judged by the files that exist (AGENT-05). Clearer rules for DOMAIN-04 (`p=none` fails), DOMAIN-05 (a second certificate source), HOME-04 (WPA2 counts as half), HOME-07 (Macs on Tailscale), EMERG-02 (Backblaze and other cloud backups) and LAPTOP-02 (up-to-date fix when automatic installs are already on).
- **Checks that run a command and then ask.** Some checks now carry a `then_ask` question. They stay not checked until the person answers.
- **Every account counts.** The run asks for every email account and website address, work and personal. When some pass and some fail, the check is partly done, and the evidence names the ones that fail. App codes and app prompts count as half on the main login checks.
- **Asking and reports.** A new How to ask section covers how to word questions. Each report is saved under its own date, readable only by its owner, so old reports are kept.
