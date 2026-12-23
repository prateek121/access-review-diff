# Access Review Diff

Review role grants and removals from two identity exports. Status 1 indicates a change.

## Try the synthetic example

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

## Counts for CI

Requires Python 3.8+ and runs locally with the standard library. Use `--counts-only` on a trusted runner to report the number of distinct grants changed without printing user names or roles. This mode also omits file paths from input errors.

```sh
python3 tool.py --counts-only examples/before.csv examples/after.csv
```

The result is `{"added": 1, "removed": 0}`. In either mode exit 0 means identical assignments, 1 means changes, and 2 means invalid or unreadable input. Keep raw exports, detailed output and paths out of shared logs.

## Check new access against MFA enrollment

Which newly granted accounts need an MFA review? Use [MFA Coverage Check](https://github.com/prateek121/mfa-coverage-check#quarterly-access-review) to compare recipients with a separate account roster and enrollment export. In a new directory, clone both repositories side by side. Run the following in Bash with Python 3.9+.

```bash
git clone https://github.com/prateek121/access-review-diff.git
git clone https://github.com/prateek121/mfa-coverage-check.git
cd mfa-coverage-check
set -o pipefail
python3 ../access-review-diff/tool.py ../access-review-diff/examples/{before,after}.csv |
  python3 tool.py examples/quarterly/accounts.csv --expected examples/quarterly/roster.csv --access-diff -
```

Expect exit 1. The example has one new grant and one recipient without MFA enrollment. The pipe carries the detailed JSON locally so the second command can match IDs. Only counts reach the terminal. Keep tracing and log capture off for the detailed output. A counts-only diff cannot be joined to accounts.

## Input and scope

Use UTF-8 CSV with unique column headings including `user` and `role`. Additional columns are ignored. Identifiers are case-sensitive with surrounding whitespace stripped. Repeated pairs collapse into one assignment. A header-only export represents zero grants. Compare exports covering the same scope and flatten inherited roles beforehand if you need effective permissions. The report reflects the provided snapshots and cannot evaluate authorization policy.

Run the regression suite with `python3 -m unittest -v`.
