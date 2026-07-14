'''Directory tree walking and rendering helpers.'''
from __future__ import annotations

import fnmatch
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

DEFAULT_IGNORES = ('.git', '__pycache__', 'node_modules', '.venv')


@dataclass(frozen=True)
class TreeOptions:
    '''Limits applied while rendering a directory tree.'''

    max_depth: int | None = None
    min_size: int = 0
    max_size: int | None = None
    ignores: tuple[str, ...] = ()


def parse_patterns(raw: str | None) -> tuple[str, ...]:
    '''Split a comma-separated ignore argument into glob patterns.'''
    if not raw:
        return ()
    return tuple(part.strip() for part in raw.split(',') if part.strip())


def is_ignored(path: Path, patterns: Sequence[str]) -> bool:
    '''Return True when a path name matches any ignore glob.'''
    return any(fnmatch.fnmatch(path.name, pattern) for pattern in patterns)


def _size_allowed(path: Path, options: TreeOptions) -> bool:
    try:
        size = path.stat().st_size
    except OSError:
        return False
    if size < options.min_size:
        return False
    if options.max_size is not None and size > options.max_size:
        return False
    return True


def _visible_children(directory: Path, options: TreeOptions) -> list[Path]:
    try:
        entries = list(directory.iterdir())
    except OSError:
        return []

    visible: list[Path] = []
    for child in entries:
        if is_ignored(child, options.ignores):
            continue
        if child.is_file() and not _size_allowed(child, options):
            continue
        visible.append(child)

    return sorted(visible, key=lambda item: (not item.is_dir(), item.name.lower(), item.name))


def _render_directory(
    directory: Path,
    options: TreeOptions,
    depth: int,
    prefix: str,
    lines: list[str],
) -> None:
    children = _visible_children(directory, options)
    for index, child in enumerate(children):
        last = index == len(children) - 1
        connector = '└── ' if last else '├── '
        suffix = '/' if child.is_dir() else ''
        lines.append(f'{prefix}{connector}{child.name}{suffix}')
        can_descend = options.max_depth is None or depth + 1 < options.max_depth
        if child.is_dir() and can_descend:
            extension = '    ' if last else '│   '
            _render_directory(child, options, depth + 1, prefix + extension, lines)


def render_tree(root: Path, options: TreeOptions | None = None) -> str:
    '''Render root as a pruned tree, returning one string with newlines.'''
    options = options or TreeOptions()
    if not root.exists():
        raise FileNotFoundError(str(root))
    if not root.is_dir():
        raise NotADirectoryError(str(root))

    label = root.name or str(root)
    lines = [label]
    if options.max_depth is None or options.max_depth > 0:
        _render_directory(root, options, 0, '', lines)
    return chr(10).join(lines)
