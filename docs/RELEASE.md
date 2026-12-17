# Release FSDP Skills

The first public release is planned for the canonical `Rave28/FSDP-Skills` repository and covers the functional library. It supersedes the ten-Skill release strategy. The tag, release and visibility change follow review of the repository that will actually become public.

## Licensing and disclosure

[MIT terms](../LICENSE) apply to original material that contributors have authority
to license. Preserve the existing Skill-level licenses and applicable source
notices. Those notices take precedence for the material they cover.

The proposed checkout uses the original FSDP mark. The evaluation Skill uses a synthetic
regression fixture in place of the archived EV03 inputs, the M1 reference directs authorized requests to private custody,
and the ACK records are represented by a public provenance summary. [CSV Data
Summarizer](../skills/csv-data-summarizer/README.md) retains the FSDP parser and
upstream attribution. Original synthetic inputs and a chart-only dependency
declaration replace the upstream samples and copied dependency manifest.

Preserve existing commits and branches. The owner has approved disclosure of their
historical research and development records. Keep original protected evaluation
inputs and answers under private custody. The historical CSV resources retain their
[upstream MIT terms and attribution](https://github.com/coffeefuelbump/csv-data-summarizer-claude-skill/blob/9b3affd270f85aaf1c8a7a457f510034d5736cde/README.md#-license).
Before changing visibility, establish rights for the legacy icons still in history.

If a targeted history rewrite has been approved subject to a verified private backup
and GitHub confirmation of affected pull-request refs and cached views, both conditions
must be satisfied before rewriting. A closed or unanswered support ticket does not
establish cleanup capability. Keep the repository private and continue reversible
local development and review until the owner authorizes the next publication action.

## GitHub settings

Suggested description: **Agent Skills for scientific discovery, mathematics, engineering, and practical AI-assisted work.**

Suggested topics: `agent-skills`, `ai-agents`, `scientific-discovery`, `research-tools`, `mathematics`, `engineering`, `codex`, `claude-code`, `reproducibility`.

Keep Issues and private vulnerability reporting enabled. Require pull requests and the `validate` check for `main`, with force pushes and deletion disabled. Enable Discussions if maintainers plan to use it for help and use cases. Verify the community-profile files and current GitHub access settings before launch.

## Draft release notes

- Browse and search the full catalog across research, cognitive methods, mathematics, engineering and professional workflows.
- Install individual Skills into Codex, ChatGPT or Claude when supported by the host. Build a checked ZIP from a reviewed revision.
- Contribute new methods, examples, fixes and evaluations using public fixtures and stated evidence limits.
- The release carries existing scoped methods, examples, tests and results. Each result remains tied to its original assumptions and validation scope.

## Final publication action

After the release PR is merged and the disclosure and licensing conditions above are closed for the content GitHub will expose, open [Repository Settings](https://github.com/Rave28/FSDP-Skills/settings). Under **General → Danger Zone → Change repository visibility**, choose **Make public** and confirm the repository name. Tag the reviewed commit and publish the release notes against it. [Release workflow and rollback](WORKFLOW.md)

## Skill Explorer on GitHub Pages

After the visibility and disclosure conditions above are satisfied and publication
is authorized, select **Settings → Pages → GitHub Actions**, then run **Deploy Skill
Explorer** from **Actions** on `main` with the publication confirmation selected.
The workflow publishes the static `site/` directory. Use
[`site/assets/social-preview.png`](../site/assets/social-preview.png) for the
GitHub social preview and the description and topics above for the repository profile.
