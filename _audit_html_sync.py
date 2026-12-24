"""Read-only, full-row validation of the published assignment HTML views.

Generate comparison files in a temporary directory, then independently compare
the displayed roots/identifiers/strokes and every injected learner entry.
Never rebuild an identifier, assignment, dictionary, or runtime asset here.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile


def text(path: Path) -> str:
    return path.read_text(encoding='utf-8-sig')


def rows(path: Path) -> list[dict]:
    source = text(path)
    match = re.search(r'const\s+D\s*=\s*', source)
    if not match:
        raise ValueError(f'No embedded data array: {path.name}')
    data, _ = json.JSONDecoder().raw_decode(source[match.end():])
    if not isinstance(data, list):
        raise ValueError(f'Embedded data is not an array: {path.name}')
    return data


def tsv(path: Path) -> list[dict]:
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream, delimiter='\t'))


def injected_rows(path: Path) -> list[dict]:
    reviewed_heads = json.loads(text(path.parent / '_kokolit_four_20261220.json'))['reviewed_word_glosses']
    naft_heads = json.loads(text(path.parent / '_naft_20261224.json'))['reviewed_word_glosses']
    assert not reviewed_heads.keys() & naft_heads.keys()
    reviewed_heads.update(naft_heads)
    sugar = {r['root']:r['gloss'] for r in tsv(path.parent / '_html_reviewed_glosses.tsv') if r['root'] in ('sakar','sakarid')}
    corvid = {r['root']+'/o':r['gloss'] for r in tsv(path.parent / '_html_reviewed_glosses.tsv') if r['root'] in ('perisore','krakt')}
    cinozur, = (r['gloss'] for r in tsv(path.parent / '_html_reviewed_glosses.tsv') if r['root']=='cinozur')
    leucine, = (r['gloss'] for r in tsv(path.parent / '_html_reviewed_glosses.tsv') if r['root']=='leu^cin')
    result = []
    for line in text(path).splitlines():
        left = line.find('⟦')
        right = line.find('⟧', left + 1)
        if left < 1 or right < 0:
            continue
        gloss = line[right + 1:]
        if gloss.startswith(':'):
            gloss = gloss[1:]
        level = ''
        match = re.match(r'^\{([^}]*)\}', gloss)
        if match:
            level, gloss = match[1], gloss[match.end():]
        gloss = re.sub(r'##.*$', '', gloss).strip()
        if line[:left] in reviewed_heads:
            gloss = reviewed_heads[line[:left]]
        elif line[:left] in corvid:
            gloss=corvid[line[:left]]
        elif line[:left]=='cinozur/o':
            gloss=cinozur
        elif line[:left]=='leu^cin/o':
            gloss=leucine
        elif line[:left]=='sakar/o':
            gloss=sugar['sakar']
        elif line[:left]=='sakar/id/o':
            gloss=sugar['sakarid']
        # The generator's .NET Substring limit is 56 UTF-16 code units.
        gloss = gloss.encode('utf-16-le')[:112].decode('utf-16-le', errors='surrogatepass')
        result.append(dict(h=line[:left], k=line[left + 1:right], g=gloss, lv=level))
    return result


def differences(actual, expected, label, limit=8):
    errors = []
    if len(actual) != len(expected):
        errors.append(f'{label}: count {len(actual)} != {len(expected)}')
    unequal = [(i, a, b) for i, (a, b) in enumerate(zip(actual, expected), 1) if a != b]
    for i, a, b in unequal[:limit]:
        identity = a.get('r', a.get('h', str(i)))
        fields = ','.join(k for k in set(a) | set(b) if a.get(k) != b.get(k))
        errors.append(f'{label}: row {i} {identity}: different {fields}')
    if len(unequal) > limit:
        errors.append(f'{label}: and {len(unequal)-limit} further row differences')
    return errors


def fingerprint(source: Path):
    names = [
        '_gen_html_view_id.ps1', '_gen_words_view.ps1', '_identifier_sidecar.tsv',
        '_kanji_map_master.tsv', '_gloss_override.tsv', '_html_academic_gloss_roots.txt',
        '_html_reviewed_glosses.tsv', '_kokolit_four_20261220.json', '_naft_20261224.json',
        '漢字注入_学習者版_20260620.txt', '漢字注入_学術版_20260620.txt',
        '通用规范汉字表_一级3500字_画数.tsv', '通用规范汉字表_二级3000字_画数.tsv',
        'kanji.html', 'words.html',
    ]
    paths = [source / n for n in names]
    for directory in ('20_PEJVO語彙リスト_原本・生成版_2024-2026', '30_重要語彙CSV_日中対照_2890語'):
        paths.extend(p for p in (source / directory).glob('*') if p.is_file())
    return {str(p.relative_to(source)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in paths if p.is_file()}


def check(source: Path, kanji: Path, words: Path, shell: str):
    before = fingerprint(source)
    errors = []
    roots = rows(kanji)
    word_rows = rows(words)
    side = [r for r in tsv(source / '_identifier_sidecar.tsv') if r['kanji'] and r['kanji'] != '未対応']
    expected_fields = [dict(r=r['root'], k=r['kanji'], i=r['id_super'], ip=r['id'],
                            b=r['band'], f=int(r['F'])) for r in side]
    actual_fields = [{k: r.get(k) for k in ('r', 'k', 'i', 'ip', 'b', 'f')} for r in roots]
    errors.extend(differences(actual_fields, expected_fields, 'root/identifier'))
    if len({r['r'] for r in roots}) != len(roots):
        errors.append('Duplicate root rows in kanji.html')
    reviewed = {line.strip() for line in text(source / '_html_academic_gloss_roots.txt').splitlines()
                if line.strip() and not line.lstrip().startswith('#')}
    for r in roots:
        if r['r'] in reviewed and not re.sub(r'【[^】]*】|《[^》]*》|\s', '', r.get('g', '')):
            errors.append(f"gloss/source: reviewed root {r['r']} has no text beyond labels")
    checked_glosses = tsv(source / '_html_reviewed_glosses.tsv')
    if len({r['root'] for r in checked_glosses}) != len(checked_glosses):
        errors.append('gloss/source: duplicate reviewed root')
    by_root = {r['r']: r for r in roots}
    for r in checked_glosses:
        if not r['source'].strip() or not r['gloss'].strip():
            errors.append(f"gloss/source: {r['root']} lacks gloss or provenance")
        if by_root.get(r['root'], {}).get('g') != r['gloss']:
            errors.append(f"gloss/source: {r['root']} does not match the reviewed gloss")

    strokes = {}
    for name in ('通用规范汉字表_一级3500字_画数.tsv', '通用规范汉字表_二级3000字_画数.tsv'):
        for line in text(source / name).splitlines()[1:]:
            cells = line.split('\t')
            if len(cells) >= 4 and cells[1].strip():
                strokes[cells[1].strip()] = int(cells[3])
    identifier_chars = set(''.join(r['id_super'] for r in side))
    stroke_errors = []
    for r in roots:
        unknown = {c for c in r['k'] if ord(c) >= 128 and c not in strokes and c not in identifier_chars}
        total = sum(strokes.get(c, 0) for c in r['k'])
        if unknown or r.get('s') != total:
            stroke_errors.append(f"{r['r']}: stored {r.get('s')}, expected {total}, unknown {''.join(sorted(unknown))}")
    errors.extend('strokes: '+e for e in stroke_errors[:8])
    if len(stroke_errors) > 8:
        errors.append(f'strokes: {len(stroke_errors)-8} further differences')

    injected = injected_rows(source / '漢字注入_学習者版_20260620.txt')
    errors.extend(differences(word_rows, injected, 'word/injection'))
    with tempfile.TemporaryDirectory(prefix='esperanto-html-audit-') as temporary:
        temporary = Path(temporary)
        for script, name in (('_gen_html_view_id.ps1', 'kanji.html'), ('_gen_words_view.ps1', 'words.html')):
            command = [shell, '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', str(source/script),
                       '-OutputPath', str(temporary/name), '-NoSnapshot']
            result = subprocess.run(command, capture_output=True, text=True, encoding='utf-8',
                                    errors='replace', timeout=180,
                                    creationflags=0x08000000 if os.name == 'nt' else 0)
            if result.returncode:
                raise RuntimeError(f'{script} preview failed: {(result.stdout+result.stderr)[-1600:]}')
        regenerated_roots = rows(temporary/'kanji.html')
        regenerated_words = rows(temporary/'words.html')
        errors.extend(differences(roots, regenerated_roots, 'root/generator (including gloss)'))
        errors.extend(differences(word_rows, regenerated_words, 'word/generator'))
    after = fingerprint(source)
    if before != after:
        errors.append('Source inputs changed during the read-only audit')
    return dict(ok=not errors, root_rows=len(roots), expected_root_rows=len(side),
                word_rows=len(word_rows), expected_word_rows=len(injected),
                roots_with_component_identifiers=sum(any(c in identifier_chars for c in r['k']) for r in roots),
                empty_gloss_rows=sum(not r['g'] for r in roots), stroke_mismatches=len(stroke_errors),
                reviewed_gloss_rows=len(checked_glosses),
                input_files_unchanged=before == after, checked_input_files=len(before), errors=errors)


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(errors='backslashreplace')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-dir', type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument('--kanji-html', type=Path)
    parser.add_argument('--words-html', type=Path)
    parser.add_argument('--powershell', default=shutil.which('pwsh') or shutil.which('powershell'))
    parser.add_argument('--json', action='store_true', help='Print machine-readable results to stdout')
    args = parser.parse_args()
    try:
        if not args.powershell:
            raise RuntimeError('PowerShell is required for isolated generator comparison')
        source = args.source_dir.resolve()
        result = check(source, args.kanji_html or source/'kanji.html',
                       args.words_html or source/'words.html', args.powershell)
    except (OSError, ValueError, KeyError, RuntimeError, subprocess.TimeoutExpired) as exc:
        result = dict(ok=False, errors=[str(exc)])
    if args.json:
        print(json.dumps(result, ensure_ascii=True, indent=2))
    elif result['ok']:
        print(f"[HTML] PASS roots={result['root_rows']} words={result['word_rows']} "
              f"strokes=0 errors inputs_unchanged={result['input_files_unchanged']}")
    else:
        print('[HTML] FAIL')
        for error in result['errors']:
            print('[HTML] '+error)
    return 0 if result['ok'] else 1


if __name__ == '__main__':
    sys.exit(main())
