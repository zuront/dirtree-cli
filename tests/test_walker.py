import tempfile
import unittest
from pathlib import Path

from dirtree.walker import TreeOptions, parse_patterns, render_tree


class WalkerTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / 'rpc' / 'health').mkdir(parents=True)
        (self.root / 'rpc' / 'endpoints.json').write_text('{}', encoding='utf-8')
        (self.root / 'rpc' / 'health' / 'probe.py').write_text('print(1)', encoding='utf-8')
        (self.root / 'node_modules' / 'pkg').mkdir(parents=True)
        (self.root / 'node_modules' / 'pkg' / 'index.js').write_text('x', encoding='utf-8')
        (self.root / 'tiny.txt').write_text('x', encoding='utf-8')
        (self.root / 'large.bin').write_bytes(b'0' * 12)

    def tearDown(self):
        self.temp.cleanup()

    def test_parse_patterns(self):
        self.assertEqual(parse_patterns(' .git, node_modules ,,'), ('.git', 'node_modules'))
        self.assertEqual(parse_patterns(None), ())

    def test_depth_limit(self):
        output = render_tree(self.root, TreeOptions(max_depth=1))
        self.assertIn('rpc/', output)
        self.assertNotIn('endpoints.json', output)

    def test_ignore_and_size_filters(self):
        options = TreeOptions(
            ignores=('node_modules',),
            min_size=2,
            max_size=10,
        )
        output = render_tree(self.root, options)
        self.assertIn('endpoints.json', output)
        self.assertNotIn('node_modules', output)
        self.assertNotIn('tiny.txt', output)
        self.assertNotIn('large.bin', output)


if __name__ == '__main__':
    unittest.main()
