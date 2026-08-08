import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from dirtree.cli import main


class CliTest(unittest.TestCase):
    def test_prints_tree(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            (root / 'rpc').mkdir()
            (root / 'rpc' / 'endpoints.json').write_text('{}', encoding='utf-8')
            out = io.StringIO()
            with redirect_stdout(out):
                code = main([str(root), '--depth', '2'])
            self.assertEqual(code, 0)
            self.assertIn('rpc/', out.getvalue())
            self.assertIn('endpoints.json', out.getvalue())

    def test_missing_root_returns_two(self):
        out = io.StringIO()
        err = io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main(['/path/that/does/not/exist'])
        self.assertEqual(code, 2)
        self.assertIn('cannot read', err.getvalue())

    def test_invalid_depth_exits(self):
        with redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as caught:
                main(['.', '--depth', '-1'])
        self.assertEqual(caught.exception.code, 2)


if __name__ == '__main__':
    unittest.main()
