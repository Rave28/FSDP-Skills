# Contributing to FSDP Skills

Contributions can add a distinct method, make an existing method more usable, supply an example, correct an error or test an evidence claim. Search the [Skill catalog](catalog/README.md) before creating a second implementation.

1. Identify the target Skill and the operation that should change. Give a small public or synthetic example and describe the result you expect. For a new Skill, explain when an agent should use it and when it should use a different method.
2. Work from `main` on a focused branch. Follow the [Skill anatomy](docs/ARCHITECTURE.md#skill-anatomy) and [repository workflow](docs/WORKFLOW.md). Preserve existing examples, negative cases and supported inputs.
3. Run the checks below and any targeted tests for the changed Skill. For a new scientific method, include assumptions, an independently checkable derivation or fixture where possible, and a case where the method should abstain. Report experiments against a strong direct baseline with matched resources and opportunities when claiming an effect.
4. Open a PR with the useful change, supporting evidence, limitations and a rollback path. Reviewers check source rights, triggers, resource closure and preservation. Maintainers prefer small changes that can be reviewed and reverted independently.

```sh
python -m pip install -r tools/requirements.txt
python -B tools/library.py check
python -B tools/catalog.py generate
python -B tools/catalog.py check
python -B -m unittest discover -s tests
```

Only submit materials you have the right to redistribute. Identify third-party code, data and assets with their source and license notice. Do not attach private conversations, unpublished third-party data or protected evaluations. See the [code of conduct](CODE_OF_CONDUCT.md) and [security policy](SECURITY.md).
