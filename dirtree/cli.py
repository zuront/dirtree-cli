'''Command-line interface for the pruned directory tree printer.'''
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from dirtree.walker import DEFAULT_IGNORES, TreeOptions, parse_patterns, render_tree


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog='dirtree',
        description='Print a directory tree with depth, size, and ignore limits.',
    )
    parser.add_argument('root', nargs='?', default=Path('.'), type=Path)
    parser.add_argument('--depth', type=int, default=None, help='levels below the root to show')
    parser.add_argument('--ignore', default='', help='comma-separated glob patterns')
    parser.add_argument('--min-size', type=int, default=0, help='hide files below this many bytes')
    parser.add_argument('--max-size', type=int, default=None, help='hide files above this many bytes')
    parser.add_argument(
        '--no-default-ignores',
        action='store_true',
        help='do not skip .git, node_modules, __pycache__, or .venv',
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.depth is not None and args.depth < 0:
        parser.error('--depth must be zero or greater')
    if args.min_size < 0:
        parser.error('--min-size must be zero or greater')
    if args.max_size is not None and args.max_size < args.min_size:
        parser.error('--max-size must be greater than or equal to --min-size')

    ignores = parse_patterns(args.ignore)
    if not args.no_default_ignores:
        ignores = tuple(DEFAULT_IGNORES) + ignores

    options = TreeOptions(
        max_depth=args.depth,
        min_size=args.min_size,
        max_size=args.max_size,
        ignores=ignores,
    )
    try:
        print(render_tree(args.root, options))
    except (FileNotFoundError, NotADirectoryError) as exc:
        print(f'dirtree: cannot read {exc}', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
