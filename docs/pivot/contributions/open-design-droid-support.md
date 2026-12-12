# Factory Droid support in nexu-io/open-design

Status on 2026-12-11: issue #9877 and PR #9878 are open. The PR is not a draft.

- Issue: https://github.com/nexu-io/open-design/issues/9877
- Pull request: https://github.com/nexu-io/open-design/pull/9878

## Pre-submission duplicate check (2026-12-11)

Before filing, GitHub issue and PR searches for the terms `factory droid`, `factory.ai`, `droid mcp` and `factory-droid` found no earlier matching request. These are point-in-time snapshots, not proof that no related request exists elsewhere. A current recheck varies by query form: the unquoted issue query did not return #9877, the [quoted issue query](https://github.com/nexu-io/open-design/issues?q=%22factory+droid%22) did, and the pull-request query returned #9878. Search indexing may lag. This check does not cover private discussions; code search was not verified.

On the default branch before filing, `AGENT_SLUGS` contained 17 entries and no `droid`; `apps/daemon/src/runtimes/defs/` contained 27 runtime definitions plus `shared.ts`, with no Droid runtime.

## Approach

The PR uses the existing `'json'` strategy and targets `~/.factory/mcp.json` (`mcpServers.<name>`, stdio entry), as documented at https://docs.factory.com/harness/mcp. That page documents `add`, `list`, `auth`, `remove` and `permissions`, but not a `get` command; the choice avoids relying on an undocumented command for the idempotence probe.

## Known gap

The open-design code was read but not run, per the brief's rule on third-party code. `pnpm guard`, `pnpm typecheck` and the daemon tests were not run locally. The repository's root `AGENTS.md` forbids `Co-authored-by` trailers, so the contribution commit has none.
