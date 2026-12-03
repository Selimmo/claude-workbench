# claude-workbench

Follow all workflow rules and conventions in [CLAUDE.md](CLAUDE.md):

1. **GitHub issues are the source of truth** (`Selimmo/claude-workbench`). Stay inside the issue's scope, and propose a new issue for anything else. An issue is done when every acceptance criterion is checked off and the tool's `check.sh` passes.
2. **TDD.** Red -> green -> refactor, one behaviour at a time. No production code without a failing test that needs it.
3. **Owner involvement.** Work through issues end to end, and only ask about real product decisions or blockers.
4. **Keep the README current.** Any change to prerequisites, structure, commands, tech or versions updates `README.md` in the same issue.
5. **Git.** One branch per issue (`<issue#>-short-slug`). Commit when the issue is done, referencing it (`Closes #N`).
6. **Version guard.** Whenever shipped files under `plugins/plan-review/` change since the last release tag, bump the version with `plugins/plan-review/scripts/set-version.sh <version>` and verify `plugins/plan-review/scripts/version-guard.sh` passes before pushing.
7. **Checks.** Run `plugins/plan-review/check.sh` (and `scripts/version-guard.sh`) before committing or opening/updating a PR.
