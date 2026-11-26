# CLI Reference

**Status:** Proposed logical CLI contract; commands are not yet implemented as a unified CLI  
**Updated:** 2026-11-26

Existing scripts are invoked individually. The following command surface is the proposed target interface. Do not claim a command exists until implemented and tested.

## 1. Planned Commands

| Command | Purpose | Mutates local derived data? |
|---|---|---:|
| doctor | Check Python, paths, dependencies, SQLite and FTS5 capability | No |
| inventory | Discover sources and compare hashes | Optional inventory write |
| profile | Run PDF profiling | Yes |
| extract | Extract page-level text | Yes |
| audit-extraction | Validate manifests and JSONL without re-extracting | Reports only |
| metadata-candidates | Collect bibliographic candidates | Yes |
| metadata-verify | Import human-confirmed overrides | Yes |
| db-init | Create or migrate local SQLite database | Yes |
| db-import | Import validated legacy records | Yes |
| index | Build or refresh FTS index | Yes |
| search | Search local page text and return traceable hits | No |
| page | Show page text by source and physical page number | No |
| evidence-add | Add curated evidence | Yes |
| evidence-export | Export selected evidence/context pack | Selected export only |
| status | Summarize source, extraction, database, and index status | No |

Names remain provisional until implementation. Existing individual scripts remain supported during transition.

## 2. First Implemented Command Target

The first coding task is a standalone, read-only extraction quality audit script. It should work in the current project environment, for example:

    cd tools/literature_pipeline
    uv run python scripts/audit_extraction.py --help
    uv run python scripts/audit_extraction.py

Exact option names can be finalized by the implementation, but must be documented. It must not require the future unified CLI.

## 3. Common Rules

- Paths resolve relative to an explicit project root or documented default, never the original developer's absolute path.
- Mutating operations state which derived files they write.
- Operations that can overwrite or migrate data provide dry-run capability.
- Destructive overwrite requires explicit opt-in.
- Exit codes: 0 completed with no structural failure; 1 audit completed with fail-level findings; 2 invalid configuration/usage or unrecoverable operational error. Heuristic review_required findings alone do not imply exit code 1.
- Human-readable output is concise; JSON is machine-readable.
- All commands support --help.
