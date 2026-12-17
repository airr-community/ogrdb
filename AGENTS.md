## Agent skills

### Issue tracker

Issues and specs live in GitHub Issues; use the `gh` CLI. See `docs/agents/issue-tracker.md`.
### Database schema notes

When querying databases directly with raw SQL, table names are singular (`germline_set`, `gene_description`, etc.). See `docs/agents/domain.md` for where to verify exact names before writing queries.


## Executing commands

The environment's default shell for tool execution is Windows PowerShell 5.x, not CMD.

- Chain multi-command sequences with `;` and gate dependent follow-ups on the previous command's success, e.g. `python -m py_compile tests\conftest.py ; if ($?) { pytest ... }`. Save complex logic for single short statements (or a script file — see below).
- For existence checks of multiple paths, pipe them through `Test-Path` (`@('a','b') | ForEach-Object { Test-Path $_ }`) or pass arrays to `Get-Item`; `-Filter` accepts only one string wildcard, so do not pass a list.

## Editing and running files

- After any edit to a Python file, compile-check it before relying on the change: run the conda env's python with `-m py_compile <file>`. Use `ogre314`.
- If `create` reports the path already exists, delete the file first and recreate — do not try to overwrite it.
- Write scripts as files (in the session state directory) and execute their paths; never pipe inline here-docs into `python -` or other interpreters.

