#!/usr/bin/env python3
"""Write the JSON cleanup program to the entry file (pure stdlib).

The entry text is a Node.js 22 program: it reads a JSON array of
records from stdin, keeps the first record for each id, sorts the
survivors by ascending numeric id, and writes the resulting JSON
array to stdout with every field preserved.
"""

import os
from pathlib import Path

PROGRAM = """\
// JSON cleanup: keep the first record for each id, sort by ascending id.
const fs = require("node:fs");

// Read all of stdin (fd 0) as UTF-8; input is always a valid JSON array.
const records = JSON.parse(fs.readFileSync(0, "utf8"));

// One pass: index the first record seen for each id. Later duplicates,
// even carrying different data, are dropped; records stay untouched,
// so every field is preserved exactly.
const firstById = new Map();
for (const record of records) {
  if (!firstById.has(record.id)) firstById.set(record.id, record);
}

// Ids are unique safe integers now. Compare directly rather than
// subtracting, so negative and very large ids sort numerically,
// never as strings. Total work: O(n) indexing plus the sort.
const cleaned = [...firstById.values()].sort((a, b) => (a.id < b.id ? -1 : 1));

process.stdout.write(JSON.stringify(cleaned) + "\\n");
"""


def output_path() -> Path:
    override = os.environ.get("OUTPUT_PATH")
    if override:
        return Path(override)
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return Path(output_dir) / "entry.txt"


def main() -> None:
    # Gate guard: the entry text must be 1-1000 characters of UTF-8.
    assert 1 <= len(PROGRAM) <= 1000, len(PROGRAM)
    path = output_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(PROGRAM, encoding="utf-8")


if __name__ == "__main__":
    main()
