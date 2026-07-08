'''Directory tree walking helpers.'''
from __future__ import annotations

import fnmatch
from pathlib import Path
from typing import Sequence


def parse_patterns(raw: str | None) -> tuple[str, ...]:
    '''Split a comma-separated ignore argument into glob patterns.'''
    if not raw:
        return ()
    return tuple(part.strip() for part in raw.split(',') if part.strip())


def is_ignored(path: Path, patterns: Sequence[str]) -> bool:
    '''Return True when a path name matches any ignore glob.'''
    return any(fnmatch.fnmatch(path.name, pattern) for pattern in patterns)
