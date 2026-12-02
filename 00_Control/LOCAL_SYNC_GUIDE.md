# Local Repository Sync Guide

**Purpose:** Safely connect the existing Windows research workspace to the GitHub project without overwriting local PDFs or generated research data.  
**Status:** Inspection-first procedure  
**Updated:** 2026-11-26

## 1. Important Context

The earlier project audit reported that `C:\Users\Kadal\Documents\Skripsi` was not a Git repository. That observation may be outdated; verify the current state before acting.

A folder containing project files is not automatically a Git clone. `git pull` only works inside a repository with a configured remote and branch tracking relationship.

Never run `git init`, `git clone` into the existing populated folder, `git reset --hard`, `git clean`, or a broad copy/overwrite operation as a shortcut.

## 2. Read-Only Local Check

In PowerShell:

    Set-Location "C:\Users\Kadal\Documents\Skripsi"
    git rev-parse --show-toplevel
    git status --short --branch
    git remote -v
    git branch --show-current

If the first command fails, the folder is not currently inside a Git working tree. Do not run `git pull` there.

If it succeeds, inspect the working-tree status and remote before pulling. Do not overwrite uncommitted local changes.

## 3. If the Existing Folder Is Already a Clone

Only after the architecture PR has been reviewed and merged into main:

1. Confirm the working tree is clean or all local changes are safely backed up.
2. Confirm the expected remote points to `https://github.com/kadal-stacks/My-Thesis.git`.
3. Confirm the current branch and tracking branch.
4. Update using fast-forward-only behavior:

       git pull --ff-only

5. Review the resulting commit and changed files.
6. Do not run the PDF pipeline merely because documentation was updated.

If the working tree is not clean, stop and inspect. Do not stash, reset, or discard work automatically.

## 4. If the Existing Folder Is Not a Git Clone

Do not initialize Git inside the populated research folder without a separate migration plan.

Preferred safe approach:
1. Preserve the current `Skripsi` directory as the data-bearing workspace.
2. Clone the repository into a separate sibling directory, for example `Skripsi-Repo`, only after the user chooses this layout.
3. Inspect the cloned tree and identify the corpus paths already present there.
4. Compare local source PDF relative paths and SHA-256 values with the existing data-bearing workspace.
5. Configure the code to use the existing local PDF directory through an explicit input path. Do not copy or overwrite the PDFs by default.
6. Keep local outputs and drafts in a clearly designated data directory.
7. Decide later whether to consolidate folders. That is a separate, user-approved migration.

Do not create a second full corpus copy unless required and approved.

## 5. Repository Data Boundary

The repository currently tracks source PDFs and extraction outputs. New `.gitignore` rules prevent future untracked local artifacts at those paths from being added, but they do not stop Git from tracking files already committed.

No existing tracked PDF or extracted file is removed by this guide. Any untracking or history cleanup requires:
- verified local backup,
- source and derived file hash comparison,
- exact migration plan,
- explicit user approval.

## 6. Network and Offline Operation

- Git clone, fetch, and pull require network access.
- Once code and dependencies are available locally, the core PDF audit, ingestion, database, and lexical retrieval are intended to run offline.
- Dependency installation may require network unless required distributions are already cached.
- Do not claim offline readiness until it is tested with networking disabled.

## 7. Stop Conditions

Stop and report before proceeding if:
- local files differ from the expected repository state,
- uncommitted work exists,
- the remote URL is unexpected,
- a path would be overwritten,
- source hashes do not match,
- a migration would delete or duplicate user data.
