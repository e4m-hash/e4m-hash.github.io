import importlib.util
from pathlib import Path
import subprocess
import tempfile
import unittest


spec = importlib.util.spec_from_file_location(
    'boundary', Path(__file__).resolve().parents[1] / 'scripts/check_public_boundary.py')
boundary = importlib.util.module_from_spec(spec)
spec.loader.exec_module(boundary)


class ReferenceTests(unittest.TestCase):
    files = {
        'docs/index.md', 'docs/notes/노트.md', 'docs/notes/topic (1).md',
        'docs/attachments/그림.png', 'docs/notes/a/index.md',
        'docs/notes/b/index.md', 'docs/notes/asset.svg',
        'docs/notes/a/duplicate.md', 'docs/notes/b/duplicate.md',
    }

    def resolve(self, target, wiki=False, source='docs/notes/노트.md'):
        return boundary.resolve_reference(source, target, wiki, self.files)

    def test_normal_public_references(self):
        for target, wiki in [('../index.md', False), ('docs/index', True),
                             ('그림.png|200'.split('|')[0], True),
                             ('/attachments/%EA%B7%B8%EB%A6%BC.png', False),
                             ('topic%20(1).md#header', False), ('#heading', False),
                             ('https://example.com/a', False), ('mailto:a@example.com', False),
                             ('//cdn.example.com/a.png', False), ('data:image/png;base64,AAAA', False)]:
            with self.subTest(target=target):
                self.assertIsNone(self.resolve(target, wiki))

    def test_private_missing_and_ambiguous_references(self):
        for target, wiki in [('../../metrank/secret.md', False),
                             ('metrank/secret', True), ('file:///home/private', False),
                             ('obsidian://open?vault=priv&file=secret', False),
                             ('duplicate', True), ('unknown.png', False),
                             ('%2e%2e/%2e%2e/metrank/secret.md', False)]:
            with self.subTest(target=target):
                self.assertIsNotNone(self.resolve(target, wiki))

    def test_private_file_even_if_present_in_index(self):
        files = self.files | {'metrank/secret.md'}
        self.assertIn('private', boundary.resolve_reference(
            'docs/index.md', '../metrank/secret.md', False, files))

    def test_nearest_index_wins(self):
        self.assertIsNone(self.resolve('index', True, 'docs/notes/a/note.md'))

    def test_extraction_footnotes_code_metadata_and_balanced_urls(self):
        text = '''---
authors: ["[[Author name]]"]
---
```markdown
[[metrank/secret]]
```
`[[example]]`
[^1]: 1\\. Citation text.
[public](topic%20(1).md "title")
![[그림.png|200]]
[reference][asset]
[asset]: ../attachments/그림.png
<img src="../attachments/그림.png" srcset="a.png 1x, b.png 2x">
'''
        refs = boundary.markdown_references(text)
        self.assertIn(('topic%20(1).md', False), refs)
        self.assertIn(('그림.png', True), refs)
        self.assertIn(('a.png', False), refs)
        self.assertIn(('b.png', False), refs)
        self.assertNotIn(('metrank/secret', True), refs)
        self.assertNotIn(('Author name', True), refs)
        self.assertFalse(any(target.startswith('1\\') for target, _ in refs))

    def test_css_references(self):
        self.assertEqual(boundary.css_references('@import "private.css"; x {background:url(../a.png)}'),
                         ['../a.png', 'private.css'])

    def test_allowlist(self):
        for path in ['docs/index.md', 'docs/.pages', 'docs/notes/.pages',
                     'scripts/check_public_boundary.py', '.github/workflows/ci.yml']:
            self.assertTrue(boundary.allowed_path(path), path)
        for path in ['metrank/secret.md', 'attachments/a.png', '.obsidian/app.json',
                     'AGENTS.md', '.trash/note.md', 'docs/.env', 'docs/.git/config',
                     'docs/.authors.yml',
                     'docs/__pycache__/a.pyc', 'docs/../metrank/a.md',
                     '.github/workflows/other.yml', 'scripts/private.py']:
            self.assertFalse(boundary.allowed_path(path), path)


class SnapshotTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.git('init', '-q')
        self.write('docs/index.md', '# Public\n')
        self.git('add', 'docs')

    def git(self, *args):
        return subprocess.check_output(['git', '-C', str(self.root), *args], stderr=subprocess.STDOUT)

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def errors(self, staged=True):
        return boundary.check(boundary.Snapshot(self.root, staged))

    def test_public_snapshot_passes(self):
        self.assertEqual(self.errors(), [])

    def test_forced_private_staging_fails(self):
        self.write('.gitignore', '/metrank/\n')
        self.write('metrank/secret.md', 'private')
        self.git('add', '-f', 'metrank/secret.md')
        self.assertTrue(any('non-public path' in error for error in self.errors()))

    def test_staged_contents_cannot_be_hidden_by_working_edits(self):
        self.write('docs/index.md', '[private](../metrank/secret.md)')
        self.git('add', 'docs/index.md')
        self.write('docs/index.md', '# Clean working file\n')
        self.assertTrue(any('secret' in error for error in self.errors()))
        self.assertEqual(self.errors(staged=False), [])

    def test_untracked_public_asset_cannot_resolve_staged_link(self):
        self.write('docs/index.md', '![image](image.png)')
        self.git('add', 'docs/index.md')
        self.write('docs/image.png', 'not staged')
        self.assertTrue(any('image.png' in error for error in self.errors()))
        self.assertEqual(self.errors(staged=False), [])

    def test_public_symlink_is_rejected_in_both_modes(self):
        self.write('metrank/secret.md', 'private')
        (self.root / 'docs/leak.md').symlink_to('../metrank/secret.md')
        self.git('add', 'docs/leak.md')
        for staged in [False, True]:
            self.assertTrue(any('symlink' in error for error in self.errors(staged)))

    def test_symlink_directory_is_rejected(self):
        (self.root / 'metrank').mkdir()
        (self.root / 'docs/leak').symlink_to('../metrank', target_is_directory=True)
        self.assertTrue(any('symlink' in error for error in self.errors(False)))

    def test_local_css_and_html_references_are_checked(self):
        self.write('docs/site.css', 'body { background: url(../metrank/secret.png); }')
        self.write('docs/page.html', '<img src="../metrank/secret.png">')
        self.git('add', 'docs')
        self.assertEqual(len(self.errors()), 2)

    def test_canvas_private_file_and_base_private_query(self):
        self.write('docs/board.canvas', '{"nodes": [{"type":"file","file":"metrank/secret.md"}]}')
        self.write('docs/list.base', 'filters:\n  - file.inFolder("metrank")\n')
        self.git('add', 'docs')
        self.assertEqual(len(self.errors()), 2)


if __name__ == '__main__':
    unittest.main()
