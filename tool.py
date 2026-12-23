"""Compare two CSV user and role exports."""

import argparse
import json
import sys
import csv


def rows(path, required):
    with open(path, encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source, strict=True)
        header = reader.fieldnames or []
        if len(set(header)) != len(header) or not required.issubset(header):
            raise ValueError(f"{path}: expected unique columns including {sorted(required)}")
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"{path}:{reader.line_num}: inconsistent column count")
            if any(not row[key].strip() for key in required):
                raise ValueError(f"{path}:{reader.line_num}: empty required field")
            yield {key: row[key].strip() for key in required}


def grants(path):
    return {(row["user"], row["role"]) for row in rows(path, {"user", "role"})}


def run(args):
    old, new = grants(args.before), grants(args.after)
    return {"added": sorted(new - old), "removed": sorted(old - new)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before")
    parser.add_argument("after")
    parser.add_argument("--counts-only", action="store_true",
                        help="print grant counts and suppress file names in input errors")
    args = parser.parse_args()
    try:
        result = run(args)
    except (OSError, ValueError, csv.Error) as error:
        if args.counts_only:
            parser.exit(2, "error: unreadable or invalid access export\n")
        parser.exit(2, f"error: {error}\n")
    if args.counts_only:
        result = {key: len(pairs) for key, pairs in result.items()}
    print(json.dumps(result, indent=2))
    return int(any(result.values()))


if __name__ == "__main__":
    sys.exit(main())
