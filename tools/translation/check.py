#!/usr/bin/env python3
"""Periksa naskah terjemahan terhadap naskah sumber, baris per baris.
Pakai: python3 check.py fullscript_en-mm.txt fullscript_id.txt
"""
import re
import sys
from pathlib import Path

INLINE = re.compile(r'!(?:sd|s\d+|w\d+|d\d+)')


def glossary():
    text = Path(__file__).with_name('GLOSSARY.md').read_text(encoding='utf-8')
    section = text.split('## Istilah yang tidak diterjemahkan')[1].split('\n## ')[0]
    return [line[2:].strip() for line in section.splitlines() if line.startswith('- ')]


def skeleton(line):
    """Bagian baris yang tidak boleh berubah."""
    stripped = line.strip()
    if stripped.startswith('`'):
        end = stripped[-1] if stripped[-1] in '@\\' else ''
        return ('text', tuple(INLINE.findall(stripped)), stripped.count('@'), end)
    # teks pilihan di dalam backtick boleh diterjemahkan
    return ('code', re.sub(r'`[^`,]*(?:, [^`*]*?)*`', '``', stripped))


def check(source, target, terms):
    problems = []
    if len(source) != len(target):
        problems.append(f'jumlah baris beda: {len(source)} vs {len(target)}')
    for n, (src, dst) in enumerate(zip(source, target), 1):
        if src.strip().startswith(';'):
            continue
        if skeleton(src) != skeleton(dst):
            problems.append(f'baris {n}: perintah atau tanda baca skrip berubah')
        for term in terms:
            if term.lower() in src.lower() and term.lower() not in dst.lower():
                problems.append(f'baris {n}: istilah "{term}" hilang')
    return problems


def read(path):
    return Path(path).read_text(encoding='utf-8-sig').splitlines()


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    found = check(read(sys.argv[1]), read(sys.argv[2]), glossary())
    print('\n'.join(found) or 'OK')
    sys.exit(1 if found else 0)
