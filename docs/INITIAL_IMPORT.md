> Historical bootstrap procedure. The owner subsequently selected per-Skill cumulative reconciliation before import. Follow [RECONCILIATION_ROADMAP.md](RECONCILIATION_ROADMAP.md); do not bulk-import over the admitted catalog.

# Initial library import — 2026-12-01

Use the exact local release artifacts below. The admitted seed combines the 99 selected cumulative owners (including six later replacements) and 64 retained additional owner snapshots. It contains 161 complete selected development trees, 2,141 Skill resource files and two explicit HOLD entries. This is not an assertion about every native installed version. No raw private transcript, historical archive or protected held-out fixture is part of the seed.

Seed: `FSDP_SKILLS_REPOSITORY_SEED_20261201.zip`
SHA-256: `5a68260a47358442ed70fe86f8477e661bf2d79206bf9b9c6e672def1459179b`

From a clean authenticated Git checkout, **only if catalog state is BOOTSTRAP_EMPTY**:

```bash
git switch -c import/cumulative-library-20261201
python -B tools/library.py import-seed /path/to/FSDP_SKILLS_REPOSITORY_SEED_20261201.zip --sha256 5a68260a47358442ed70fe86f8477e661bf2d79206bf9b9c6e672def1459179b --apply
python -B tools/library.py check
python -B -m unittest discover -s tests
git add skills catalog/library.json provenance/initial-import.json
git diff --cached --stat
git commit -m "feat: admit cumulative Skill development library"
git push -u origin import/cumulative-library-20261201
```

If already IMPORTED, do not replay; compare exact inventory and revision. Review and merge the import PR only after checks. Do not install the complete library blindly.

| Held owner | Reason |
| --- | --- |
| adaptive-frontier-orchestrator | Original includes protected held-out fixture and regression dependencies. Preserve original outside Git; develop a safe reviewed public-development split without editing the protected experiment. |
| fsdp-roadmap-gates | Original includes a bundled historical V3 source ZIP; admit only after its actual data boundaries and resource dependencies are resolved. |

Historical source artifacts retained offline, with exact archive identities:

- FSDP_CUMULATIVE_SKILL_INTEGRATION_20261130.zip — `623da840845c5ab38ede9e90c581986ce24d1474b6ab941a741ea7a503a91ffd`
- FSDP_FUNCTIONAL_RECOVERY_UPDATE_20261201.zip — `f17abb3dbb2dcd63fba96519daba50620f5c241ca8c86215ac97da4db16ad76b`
- SKILL_DEVELOPMENT_SOURCE_INDEX_20261201.zip — `1bca9060840f53f93e6d13f2744fa54eb8b0cc339ffb347918530a814a44d072`
- SKILL_DEVELOPMENT_SOURCE_VAULT_20261201.zip — `e794835944752917105de33ecdcc19a3a78873abeda1f9efec9be20c9f070bd4`

Use the historical index's per-skill coverage, version origins, curated development trails and access status to recover an operation or justify a repair. Do not treat the vault's indexed documents as independently verified results. Record relevant source anchors in each future change. Preserve sources that cannot currently be opened as unresolved rather than reconstructing false originals.
