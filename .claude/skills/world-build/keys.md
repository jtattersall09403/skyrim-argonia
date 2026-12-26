# When a file is written out

Only what is written out from what is stored has a key: the compiled tools, the database, the weather and item records, the map data, the
world file with its borders and markers, the copy in the bucket. `edit.sh write` writes each whose sources differ from those it was last
written from, and leaves the rest. The same sources write the same bytes. A built layer has no key ([SKILL.md](SKILL.md)).

## What a step reads

Each step's `reads` stand in `tools/newworld/worldfile.py`, and name exactly what its tool reads, every module it imports at any depth among
them. After an edit to a step's tool run `python -m pytest tools/tests/test_newworld_worldfile.py -k "reads_the_code and <step>"`: it names each
file left out.

| The step uses | Write |
|---|---|
| some fields of a file, or of each row of a `.jsonl` | `<path>#<field>,<field>`, dotted for a field inside a field |
| the cells a position falls in | `#cells:pos` |
| which files exist | `#exists` |
| some columns or rows of a table | `db:<table>[col,col]`, `db:<table>[-col]`, `db:<table>{col=value\|value}` |
| what a function returns from a file | `<path>#fn=<module>:<function>` |
| some definitions of a module and all they reach | `defs:<module>:<name>` |
| some groups of the read-back's check code | `verifygroups:<group>` |

- A file that holds none of the fields a step reads is no file to it.
- Code that only refuses a wrong interpreter is no code of a step's (`codekey.GUARD`).
- The compiled tools are known by the digest of their sources, written beside them (`sources.sha256`).

## Checks

Each check has a key of its own: the files it judges, what it alone reads, and its own code. One whose key stands is not run again; a
changed one runs alone. The read-back's `verify` is keyed by group.
