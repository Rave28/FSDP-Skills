# Security policy

Report suspected credential exposure, unsafe execution, private-data disclosure or a vulnerability using the repository's **Security → Report a vulnerability** action where available. If the action is unavailable, contact the repository owner through an established private channel. Public issue titles and comments can expose sensitive details.

Include the affected commit or tag, Skill and file path, the likely impact and a minimal reproduction using synthetic material. Keep credentials, private records and working exploit payloads out of reports. Maintainers will acknowledge the report when available, determine affected revisions and coordinate any public advisory after a correction or mitigation is ready.

Security fixes target the current supported branch, `main`, and the latest release when maintainers can reasonably backport them. See the [data and execution boundaries](docs/SECURITY.md) for how the library handles sensitive materials.
