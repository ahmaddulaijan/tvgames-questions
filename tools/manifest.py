"""Checks every pack and rewrites manifest.json from packs/. Run before each push:

    python -I tools/manifest.py

Fails (exit 1) on invalid JSON, a duplicate id anywhere, a missing field, a question without «؟»,
a horof answer that does not start with its letter, a wordle word of the wrong length, or a bad
"img" (it names a picture shipped inside the app, so it must be a plain file name).
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIELDS = {'quiz': ('cat', 'q', 'a', 'c'), 'seenjeem': ('cat', 'p', 'q', 'a'), 'horof': ('l', 'q', 'a'), 'wordle': ('w', 'n')}
LEVELS = ('easy', 'medium', 'hard')


def fold(s):
    return re.sub('[أإآ]', 'ا', s)


def main():
    errors, packs, ids, texts = [], [], set(), {}
    for game in sorted(FIELDS):
        folder = os.path.join(ROOT, 'packs', game)
        if not os.path.isdir(folder):
            continue
        for name in sorted(os.listdir(folder)):
            if not name.endswith('.json'):
                continue
            rel = 'packs/%s/%s' % (game, name)
            try:
                with open(os.path.join(folder, name), encoding='utf-8') as f:
                    p = json.load(f)
            except Exception as e:
                errors.append('%s: bad JSON (%s)' % (rel, e))
                continue
            level = p.get('level')
            if p.get('game') != game or level not in LEVELS or not p.get('id'):
                errors.append('%s: game/level/id header wrong' % rel)
                continue
            for it in p.get('items', []):
                i = it.get('id')
                if not i or i in ids:
                    errors.append('%s: missing or duplicate id %r' % (rel, i))
                ids.add(i)
                for k in FIELDS[game]:
                    if k not in it:
                        errors.append('%s %s: missing %s' % (rel, i, k))
                if 'q' in it and not it['q'].rstrip().endswith('؟'):
                    errors.append('%s %s: question does not end with ؟' % (rel, i))
                if game == 'quiz' and (len(it.get('a', [])) != 4 or it.get('c') not in (0, 1, 2, 3)):
                    errors.append('%s %s: needs 4 options and c 0-3' % (rel, i))
                if game == 'horof':
                    a = fold(re.sub('^ال', '', it.get('a', '').strip()))
                    if not a.startswith(fold(it.get('l', ''))):
                        errors.append('%s %s: answer %r does not start with %s' % (rel, i, it.get('a'), it.get('l')))
                if game == 'wordle' and len(it.get('w', '')) != it.get('n'):
                    errors.append('%s %s: %r is not %s letters' % (rel, i, it.get('w'), it.get('n')))
                img = it.get('img', '')
                if img and (not isinstance(img, str) or '/' in img or '\\' in img or img.startswith('.')):
                    errors.append('%s %s: bad img %r' % (rel, i, img))
                # «من هذه الشخصية؟» is asked of every picture, so the picture is part of what makes
                # a question its own; without it, every image question would look like a duplicate.
                key = (game, fold(it.get('q', it.get('w', ''))).strip(), img)
                if key in texts:
                    errors.append('%s %s: same text as %s' % (rel, i, texts[key]))
                texts[key] = i
            packs.append({'id': p['id'], 'game': game, 'level': level, 'file': rel, 'n': len(p.get('items', []))})
    if errors:
        print('\n'.join(errors))
        sys.exit(1)
    path = os.path.join(ROOT, 'manifest.json')
    try:
        with open(path, encoding='utf-8') as f:
            old = json.load(f)
    except Exception:
        old = {'version': 0, 'packs': []}
    version = old.get('version', 0) + (0 if old.get('packs') == packs else 1)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump({'version': version, 'packs': packs}, f, ensure_ascii=False, indent=1)
        f.write('\n')
    total = sum(p['n'] for p in packs)
    print('manifest v%d: %d packs, %d items' % (version, len(packs), total))
    for p in packs:
        print('  %-28s %4d' % (p['id'], p['n']))


if __name__ == '__main__':
    main()
