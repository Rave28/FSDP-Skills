# Install and use a Skill

Choose one Skill from the [catalog](../catalog/README.md). Read its activation guidance, resources and evidence limits. Copy the whole Skill folder so relative paths still work. The catalog shows any owner-scope or redistribution hold. Only distribute a Skill whose rights are clear.

## First-time setup

While the repository is private, use a GitHub account with repository access. Clone it into your intended workspace using your existing Git authentication:

```sh
git clone https://github.com/Rave28/FSDP-Skills.git
```

For example, if you have a receiving project beside the checkout, your workspace looks like this:

```text
workspace/
├── FSDP-Skills/
└── my-project/
```

Run catalog searches, packaging and the Explorer server from `FSDP-Skills/`. Run the Codex and Claude Code copy commands from `my-project/`. Commands below use a POSIX-compatible shell (for example Bash or Git Bash).

## Find a Skill

Use your browser's find function in the [catalog](../catalog/README.md), or search the source index with Python 3.10+ and PyYAML:

```sh
python -m pip install -r tools/requirements.txt
python -B tools/catalog.py search uncertainty measurement
python -B tools/catalog.py search --json target-first-inference
```

The search matches every supplied term across names, topics, descriptions and resource metadata. Use one broad term if a query yields no matches.

## Codex

Use a project directory for the first trial. Run this from the receiving project, with the library checked out next to it:

```sh
mkdir -p .agents/skills
test ! -e .agents/skills/target-first-inference &&
  cp -R ../FSDP-Skills/skills/target-first-inference .agents/skills/
```

For your own local projects, use `~/.agents/skills/` as the destination instead. In the CLI or IDE, type `$` and select the Skill, or use `/skills`. An eligible Skill may load automatically when its name or activation guidance matches the task. Explicit selection is easier to verify, and some Codex versions omit descriptions from the model's initial list by default. In a remote Codex session, the selected machine must have the Skill in its own loader path. [Official Codex and ChatGPT authoring guide](https://learn.chatgpt.com/docs/build-skills)

## ChatGPT

For an eligible account with uploads enabled, open **Plugins → Skills → Add → Upload from your computer** and select the ZIP built below. Review any upload scan or workspace permission message. Once installed, type `@` to select the Skill where supported, or ask ChatGPT to perform a matching task. Workspace plans and admin settings determine availability and upload rights. [Skills in ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt)

## Claude

In **Claude Code**, copy the Skill folder into the receiving project's `.claude/skills/`, or into `~/.claude/skills/` for personal use on that machine. Use `/target-first-inference` to select the example Skill explicitly, or describe a task that matches its activation guidance. [Claude Code Skill discovery](https://code.claude.com/docs/en/skills)

For **Claude.ai or Claude Desktop** with custom Skills enabled, use **Customize → Skills**, then the upload action, and select the ZIP built below. Organization settings or roles can control uploads. [Claude custom Skills and ZIP format](https://claude.com/docs/skills/how-to)

The common format carries `SKILL.md` and its resources. OpenAI UI and invocation settings in `agents/openai.yaml` apply on eligible OpenAI surfaces. A script also needs its own runtime, dependencies and permissions. A host may accept an instruction-only Skill while restricting filesystem, browser, network or code access.

## Build a ZIP for one Skill

From the library checkout:

```sh
python -B tools/library.py package target-first-inference --out dist
python -m zipfile -l dist/target-first-inference/skill.zip
```

The archive has one top-level directory, `target-first-inference/`, with `SKILL.md` directly inside it. The packager verifies the indexed bytes, rejects owner-scope and redistribution holds, and preserves every file in the selected Skill tree. Keep the applicable [license and notices](RELEASE.md#licensing-and-disclosure) with any separately redistributed archive.

## Try an executable example

A small [aggregate-target fixture](../skills/target-first-inference/examples/aggregate-target.json)
shows how a shared measured sum can constrain a decision more tightly than independent
marginal ranges. From the repository root, run:

```sh
python -B skills/target-first-inference/scripts/aggregate_target.py \
  --input skills/target-first-inference/examples/aggregate-target.json
```

Compare the sharp endpoints and witness states with the
[solver contract](../skills/target-first-inference/references/aggregate-target-certificates.md).
This demonstration concerns the declared finite input and rational bounds. It supplies an
independent check for the numerical example.

## Customize and compose

Start with an explicit invocation and a specific input. For example, ask Target-First Inference to identify the action-relevant quantity, the compatible alternatives and the exact missing observation. If ambiguity remains and a new measurement is feasible, pass that result to [FSDP Observability Design](../skills/fsdp-observability-design/SKILL.md) as a concrete handoff with assumptions, candidate measurements and decision deadline. Test the direct answer first and keep a second Skill only when it contributes a distinct operation.

For local changes, use a separate copy under a distinct folder and frontmatter name, or version your changes in your own checkout. Retain applicable notices. Re-run checks for any scripts you edit and preserve a known-good version so you can roll back.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| The Skill is missing from the picker | Confirm the loader directory, matching folder and frontmatter name, and eligible account or workspace. Restart or open a fresh session after changing local folders if the Skill list is stale. |
| Multiple Skills appear under the same name | Check project and user scopes for duplicates. Keep the version you intend to test or give a custom variant a distinct name. |
| An upload fails | Check that the ZIP has exactly one top-level Skill folder and contains `SKILL.md`. Check host file limits, upload policy and scan status. |
| The Skill loads but a tool fails | Read its script or reference contract and check dependency versions and host tool availability. Use the manual method if the Skill describes one. |
| The agent chooses a different method | Select the Skill explicitly and give it an input that matches its description. Compare its actual output with a direct answer. |

## Skill Explorer

From the repository root, start a local-only preview:

```sh
python -m http.server 3000 --bind 127.0.0.1 --directory site
```

Open [http://127.0.0.1:3000](http://127.0.0.1:3000) on the same machine. Stop the server with Ctrl+C when finished. If port 3000 is busy, choose another unused local port and open the matching URL.

### Try one complete task

1. Choose **Decide with incomplete data**. Compare the two suggestions. If the existing evidence might settle your decision, open **Target-First Inference**. If you can collect new evidence, try **FSDP Observability Design**.
2. Read the activation guidance. Copy the starter prompt, replace the brackets with your own inputs and review the assumptions. A copied prompt does not activate a Skill.
3. Choose **Add to selection**, close the dialog, then open **Selection**. Check the names and remove anything you do not need. Filtering preserves your selection. Reloading clears it.
4. Choose **Codex** or **Claude Code** for copy commands to run in your receiving project. Choose **ChatGPT / Claude upload ZIP** for packaging commands to run in the library checkout. Review the paths before running commands. Nothing runs automatically.

### Navigate and recover

- Search uses keywords across names, descriptions, categories and tags. Try `heat recovery`. Press **Enter** in search to focus the first result, then **Enter** again to inspect it. **Esc** closes a dialog. **Tab** and **Shift+Tab** move between controls.
- On narrow screens expand **Filters**. Categories narrow the results and each selected tag must match. **Clear filters** resets the search and task. Use **Show more** for the next group of results.
- A task shows curated starting points. Typing a new search leaves that task. The URL includes the search and filters, so leave confidential details out of it.
- If the catalog fails to load, check that the terminal is still running and that you opened the HTTP address. Opening index.html directly can prevent data loading. If copying is unavailable, select the displayed text manually.

Source-only Skills can be inspected but are not selectable for installation through the Explorer. The [Markdown catalog](../catalog/README.md) and [static directory](../site/directory.html) provide alternative browsing paths.

Keep the preview local while the repository is private. Do not expose the server through a public tunnel, shared preview or Pages deployment without publication authorization. See the [release guide](RELEASE.md) for the deployment procedure.
