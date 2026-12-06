# Access Review Diff

Review role grants and removals from two identity exports. Status 1 indicates a change.

## Use in CI or automation

From the repository root, run the bundled example:

```sh
python3 tool.py examples/before.csv examples/after.csv
```

Expected result:

```text
{"added": [["lee", "editor"]], "removed": []}
```

## Usage details

Compare two CSV exports of user and role assignments during a periodic access review. The JSON report lists newly granted and removed assignments in sorted order.

## Try it

Requires Python 3.8+ and runs locally with the standard library.

```sh
python3 tool.py examples/before.csv examples/after.csv
```

The report contains `"added": [["lee", "editor"]]` and an empty removed list. Each pair contains the user followed by the role. Exit codes are 0 for identical assignments, 1 for changes, and 2 for invalid or unreadable input.

## Input and scope

Use UTF-8 CSV with unique column headings including `user` and `role`. Additional columns are ignored. Identifiers are case-sensitive with surrounding whitespace stripped. Repeated pairs collapse into one assignment. A header-only export represents zero grants. Compare exports covering the same scope and flatten inherited roles beforehand if you need effective permissions. The report reflects the provided snapshots and cannot evaluate authorization policy.

Run the regression suite with `python3 -m unittest -v`.
