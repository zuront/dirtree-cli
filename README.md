# dirtree-cli

A small directory-tree printer for inspecting RPC endpoint layouts and other deep project folders without flooding the terminal. It walks with pathlib, applies ignore globs, and prunes by depth and file size before rendering.

## Behavior
- Prints directories before files, alphabetically within each group.
- `--depth` counts levels below the root; `--depth 0` shows only the root.
- `--ignore` accepts comma-separated glob patterns matched against entry names.
- Common noise (`.git`, `node_modules`, `__pycache__`, `.venv`) is skipped unless `--no-default-ignores` is set.
- `--min-size` and `--max-size` filter files by bytes; directories stay visible.
- Unreadable entries are omitted instead of aborting the walk.

## Usage
```sh
python -m dirtree.cli . --depth 3 --ignore .git,node_modules
```

```text
.
├── rpc/
│   ├── endpoints.json
│   └── health/
│       └── probe.py
└── README.md
```

## Caveats
- Symlinked directories are followed only through normal `pathlib` checks; loops are not detected.
- Size filters apply to files, not to the total size of a directory.
- Output is plain text; pipe it through `less` or a file when the tree is large.

## Tests
```sh
python -m unittest discover -s tests -v
```
