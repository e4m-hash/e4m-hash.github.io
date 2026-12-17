#!/usr/bin/env python3
"""Check publication paths and local references without running MkDocs.

Default: inspect tracked paths and current docs. --staged: inspect only Git's
index (including file contents), so unstaged edits cannot hide staged leaks.
"""

import argparse
import html
import json
from html.parser import HTMLParser
import os
from pathlib import Path, PurePosixPath
import posixpath
import re
import subprocess
from urllib.parse import unquote, urlsplit


SUPPORT_FILES = {
    '.gitignore', 'README.md', 'LICENSE', 'mkdocs.yml',
    '.github/workflows/ci.yml', 'hooks/obsidian_compat.py',
    'scripts/check_public_boundary.py', 'tests/test_public_boundary.py',
}


def allowed_path(path):
    parts = PurePosixPath(path).parts
    if not parts or '..' in parts or path.startswith('/'):
        return False
    if path in SUPPORT_FILES:
        return True
    if parts[0] != 'docs' or len(parts) < 2:
        return False
    return not any(
        p.startswith('.') and p != '.pages'
        or p == '__pycache__' or p.endswith(('~', '.swp'))
        for p in parts[1:]
    )


def git(root, *args):
    return subprocess.check_output(['git', '-C', str(root), *args])


class Snapshot:
    def __init__(self, root, staged=False):
        self.root = Path(root).resolve()
        self.staged = staged
        self.entries = {}
        for record in git(self.root, 'ls-files', '--stage', '-z').split(b'\0'):
            if not record:
                continue
            metadata, path = record.split(b'\t', 1)
            mode, oid, stage = metadata.decode().split()
            name = os.fsdecode(path)
            if stage != '0':
                raise ValueError('Unresolved index entry: ' + name)
            self.entries[name] = (mode, oid)
        if staged:
            self.files = set(self.entries)
        else:
            self.files = {
                p.relative_to(self.root).as_posix()
                for p in (self.root / 'docs').rglob('*')
                if p.is_file() or p.is_symlink()
            }
        self.cache = {}

    def read(self, name):
        if name not in self.cache:
            if self.staged:
                self.cache[name] = git(self.root, 'cat-file', 'blob', self.entries[name][1])
            else:
                self.cache[name] = (self.root / name).read_bytes()
        return self.cache[name]

    def is_symlink(self, name):
        return (self.entries[name][0] == '120000' if self.staged
                else (self.root / name).is_symlink())


class HTMLReferences(HTMLParser):
    def __init__(self):
        super().__init__()
        self.targets = []

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if not value:
                continue
            if key in {'src', 'href', 'poster', 'data', 'xlink:href'}:
                self.targets.append(value)
            elif key == 'srcset':
                self.targets.extend(item.strip().split()[0] for item in value.split(',') if item.strip())
            elif key == 'style':
                self.targets.extend(css_references(value))


def without_code(text):
    lines = []
    fence = None
    for line in text.splitlines(keepends=True):
        opening = re.match(r'^\s{0,3}(`{3,}|~{3,})', line)
        if fence:
            if re.match(r'^\s{0,3}' + re.escape(fence[0]) + '{' + str(fence[1]) + r',}\s*$', line):
                fence = None
            lines.append('\n')
        elif opening:
            fence = (opening[1][0], len(opening[1]))
            lines.append('\n')
        else:
            lines.append(line)
    # Inline code can contain examples of private links, which are not links.
    return re.sub(r'(`+)([^`]|(?!\1)`)*?\1', '', ''.join(lines))


def css_references(text):
    values = re.findall(r'url\(\s*[\'\"]?([^\'\")]+)', text, re.I)
    values += re.findall(r'@import\s+[\'\"]([^\'\"]+)', text, re.I)
    return values


def markdown_references(text):
    # Properties are not Markdown body links (e.g. author names in metadata).
    text = re.sub(r'\A---\s*\n.*?\n---\s*(?:\n|$)', '', text, count=1, flags=re.S)
    text = without_code(text)
    references = []
    # Obsidian wikilinks, including embeds and size/display aliases.
    references.extend((m[1].split('|', 1)[0], True)
                      for m in re.finditer(r'!?\[\[([^\]\n]+)\]\]', text))
    text = re.sub(r'!?\[\[[^\]\n]+\]\]', '', text)
    definitions = {}
    for match in re.finditer(r'^\s{0,3}\[(?!\^)([^\]\n]+)\]:\s*(<[^>]+>|\S+)', text, re.M):
        definitions[' '.join(match[1].lower().split())] = match[2].strip('<>')
    references.extend((value, False) for value in definitions.values())
    text = re.sub(r'^\s{0,3}\[[^\]\n]+\]:.*$', '', text, flags=re.M)
    # Scan balanced Markdown destinations; filenames may contain parentheses.
    for match in re.finditer(r'!?\[[^\]\n]*\]\(', text):
        start = match.end()
        if text[start:start + 1] == '<':
            end = text.find('>', start + 1)
            if end != -1:
                references.append((text[start + 1:end], False))
            continue
        depth, end = 1, start
        while end < len(text) and depth:
            c = text[end]
            if c == '\\':
                end += 2
                continue
            if c == '(':
                depth += 1
            elif c == ')':
                depth -= 1
            if depth:
                end += 1
        if depth == 0:
            references.append((re.split(r'\s+[\'\"]', text[start:end], maxsplit=1)[0], False))
    for match in re.finditer(r'!?\[([^\]\n]+)\](?:\[([^\]\n]*)\])?', text):
        if text[match.end():match.end() + 1] == '(':
            continue
        label = match[2] or match[1]
        key = ' '.join(label.lower().split())
        if key in definitions:
            references.append((definitions[key], False))
        elif match[2] is not None and not label.startswith('^'):
            references.append((label, False))  # unresolved explicit reference
    parser = HTMLReferences()
    parser.feed(text)
    references.extend((target, False) for target in parser.targets)
    references.extend((target, False) for target in css_references(text))
    return references


def variants(path):
    yield path
    if not PurePosixPath(path).suffix:
        yield path + '.md'
        yield path.rstrip('/') + '/index.md'
    if path.endswith('.html'):
        yield path[:-5] + '.md'


def resolve_reference(source, raw, wiki, files):
    target = html.unescape(raw.strip())
    if not target or target.startswith(('#', '^', '//')):
        return None
    parsed = urlsplit(target)
    if parsed.scheme:
        if parsed.scheme.lower() in {'http', 'https', 'mailto', 'tel', 'data'}:
            return None
        return 'unsupported or private URI: ' + raw
    path = re.sub(r'\\([ ()])', r'\1', unquote(parsed.path)).replace('\\', '/')
    if not path:
        return None
    if path.startswith('/'):
        # In MkDocs, leading / is a site-root path; /docs/ is a vault-root path.
        candidates = [path.lstrip('/') if path.startswith('/docs/') else 'docs/' + path.lstrip('/')]
    elif path.startswith('docs/'):
        candidates = [path]
    else:
        candidates = [posixpath.join(posixpath.dirname(source), path)]
        if wiki:
            candidates += [path, 'docs/' + path]
    for candidate in candidates:
        for name in variants(posixpath.normpath(candidate)):
            if name in files:
                return None if allowed_path(name) and name.startswith('docs/') else 'private target: ' + raw
    if wiki and not path.startswith(('.', '/')):
        suffixes = tuple('/' + v for v in variants(path))
        matches = {name for name in files if name.startswith('docs/') and name.endswith(suffixes)}
        if len(matches) == 1:
            return None
        if len(matches) > 1:
            return 'ambiguous target: ' + raw
    return 'missing or private target: ' + raw


def check(snapshot):
    errors = []
    for name in sorted(snapshot.entries):
        if not allowed_path(name):
            errors.append('Git tracks a non-public path: ' + name)
        elif snapshot.entries[name][0] == '160000':
            errors.append('Git submodule is not allowed: ' + name)
    public = {name for name in snapshot.files if name.startswith('docs/')}
    # Reject all public symlinks, including links into docs: Git/OS resolution
    # differs across CI and working trees, and a later target may escape docs.
    for name in sorted(public):
        if not allowed_path(name):
            errors.append('Non-public artifact under docs: ' + name)
            continue
        if snapshot.is_symlink(name):
            errors.append('Public symlink is not allowed: ' + name)
            continue
        if any(snapshot.is_symlink(parent.as_posix()) for parent in PurePosixPath(name).parents
               if parent.as_posix() in snapshot.files):
            errors.append('Public file has a symlink parent: ' + name)
            continue
        suffix = PurePosixPath(name).suffix.lower()
        if suffix not in {'.md', '.html', '.htm', '.css', '.svg', '.base', '.canvas'}:
            continue
        try:
            text = snapshot.read(name).decode('utf-8')
            if suffix == '.css':
                refs = [(target, False) for target in css_references(text)]
            elif suffix == '.base':
                refs = []
                for folder in re.findall(r'file\.inFolder\([\'\"]([^\'\"]+)', text):
                    if folder != 'docs' and not folder.startswith('docs/'):
                        errors.append(f'{name}: private Base query folder: {folder}')
                refs.extend((target, True) for target in re.findall(r'!?\[\[([^\]]+)\]\]', text))
            elif suffix == '.canvas':
                canvas = json.loads(text)
                refs = [(node['file'], True) for node in canvas.get('nodes', []) if 'file' in node]
                for node in canvas.get('nodes', []):
                    refs.extend(markdown_references(node.get('text', '')))
            else:
                refs = markdown_references(text)
            for target, wiki in refs:
                error = resolve_reference(name, target, wiki, snapshot.files)
                if error:
                    errors.append(f'{name}: {error}')
        except (UnicodeError, ValueError, OSError) as exc:
            errors.append(f'{name}: cannot inspect references: {exc}')
    return sorted(set(errors))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--vault-root', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--staged', action='store_true', help='Inspect the Git index, not working files')
    args = parser.parse_args()
    try:
        errors = check(Snapshot(args.vault_root, args.staged))
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f'Public boundary check failed: {exc}\n')
    if errors:
        parser.exit(1, 'Public boundary violations:\n' + '\n'.join('  ' + e for e in errors) + '\n')
    print('Public boundary check passed' + (' (Git index).' if args.staged else ' (working tree).'))


if __name__ == '__main__':
    main()
