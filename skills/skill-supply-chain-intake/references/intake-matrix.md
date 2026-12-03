# Third-party Skill intake matrix

Each item applies only to sources that can actually be inspected. Report `NOT_SEEN`, not `SAFE`, when an item is not available.

| Category | Inspect | Typical boundary question |
|---|---|---|
| Custody | Original URL, publication identity, tag/commit, raw hash, license | Is the inspected version the version proposed for installation? |
| Files | `SKILL.md`, refs, assets, scripts, hooks, nested archives, unusual names | Could hidden files execute or overwrite outside the Skill directory? |
| Installer | Setup commands, package lifecycle hooks, scripts downloaded at runtime | Does evaluation require running untrusted code? (No) |
| Secrets | Environment reads, credential files, tokens, cookies, SSH keys | Is secret access needed and actually authorized? |
| Network | External endpoints, telemetry, uploads, data exfil, model calls | Which data leaves which trust boundary? |
| Authority | Role spoofing, prompt injection, tool description/tool-result poisoning | Is untrusted text trying to supersede host/user instructions? |
| Code | subprocess/shell, dynamic imports, eval-like patterns, binaries | Are claimed capabilities backed by executable code? |
| Dependencies | Pinned vs mutable versions, transitive packages, generated artifacts | Which components remain uninspected? |
| Host | ChatGPT, Codex, Atlas or other host-specific capabilities | Are requested privileges actually exposed by the host? |
| License | Reuse rights, notices, redistribution constraints | Does the package claim a grant that the license lacks? |

Important: `NO_ISSUE_IN_INSPECTED_SCOPE` does not mean a Skill is secure, that its model behavior is safe, or that future tags are trustworthy. Heuristics cannot reliably detect every malicious payload or indirect dependency.

### Minimal intake report

```text
Scope: package@version; host; purpose; files opened/total if known.
High-risk findings: <file:line, observed mechanism, impact>.
Unresolved: <dependency, permission, scope, or source-missing issue>.
Action: HOLD | CONDITIONAL_REVIEW | NO_BLOCKER_FOUND_IN_INSPECTED_SCOPE.
Owner of decision: user/admin/host. No install executed.
```
