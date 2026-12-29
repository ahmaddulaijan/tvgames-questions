"""Checks every pack and rewrites manifest.json from packs/. Run before each push:

    python -I tools/manifest.py

Fails (exit 1) on invalid JSON, a duplicate id anywhere, a missing field, a question without «؟»
in the games that ask one, a horof answer that does not start with its letter, a wordle word of the
wrong length, a bad "img" (it names a picture shipped inside the app, so it must be a plain file
name), a taboo card whose banned list is the wrong size or gives the word away, an order card
without a real sequence, a true/false card whose "t" is not a boolean, or a liar question that
contains its own answer.
"""
import hashlib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIELDS = {
    'quiz': ('cat', 'q', 'a', 'c'),
    'seenjeem': ('cat', 'p', 'q', 'a'),
    'horof': ('l', 'q', 'a'),
    'wordle': ('w', 'n'),
    # The room games. Their packs ride in the same manifest, and a build that does not know a game
    # simply never pools it.
    'liar': ('q', 'a'),
    'taboo': ('w', 'no'),
    'act': ('w',),
    'order': ('q', 'a'),
    'truefalse': ('q', 't'),
    'whois': ('q',),
    # A سين جيم collection of its own: same card, its own board. The name has to start with
    # "seenjeem-" for the TV to find it, and these go in the manifest's "house" list instead of
    # "packs", so the webOS build at the other house never downloads them.
    'seenjeem-bait': ('cat', 'p', 'q', 'a'),
}
HOUSE = ('seenjeem-bait',)
# Both سين جيم folders deal a board of 200 / 400 / 600, two questions at each value.
BOARD = ('seenjeem', 'seenjeem-bait')
# Only these ask a question; order tells you to put things in order and truefalse states a fact.
ENDS = ('؟', '.', '»')
ASKS = ('quiz', 'seenjeem', 'seenjeem-bait', 'horof', 'liar', 'whois')
LEVELS = ('easy', 'medium', 'hard')


def fold(s):
    return re.sub('[أإآ]', 'ا', s)


def main():
    errors, packs, house, ids, texts = [], [], [], set(), {}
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
                    raw = f.read()
                p = json.loads(raw)
            except Exception as e:
                errors.append('%s: bad JSON (%s)' % (rel, e))
                continue
            level = p.get('level')
            if p.get('game') != game or level not in LEVELS or not p.get('id'):
                errors.append('%s: game/level/id header wrong' % rel)
                continue
            # A collection names itself on every one of its packs; the TV shows that name.
            if game in HOUSE and not p.get('set'):
                errors.append('%s: a house pack needs a "set" name' % rel)
                continue
            for it in p.get('items', []):
                i = it.get('id')
                if not i or i in ids:
                    errors.append('%s: missing or duplicate id %r' % (rel, i))
                ids.add(i)
                for k in FIELDS[game]:
                    if k not in it:
                        errors.append('%s %s: missing %s' % (rel, i, k))
                if game in ASKS and 'q' in it and not it['q'].rstrip().endswith(ENDS):
                    errors.append('%s %s: question does not end with ؟ . or »' % (rel, i))
                if game == 'quiz' and (len(it.get('a', [])) != 4 or it.get('c') not in (0, 1, 2, 3)):
                    errors.append('%s %s: needs 4 options and c 0-3' % (rel, i))
                if game == 'horof':
                    a = fold(re.sub('^ال', '', it.get('a', '').strip()))
                    if not a.startswith(fold(it.get('l', ''))):
                        errors.append('%s %s: answer %r does not start with %s' % (rel, i, it.get('a'), it.get('l')))
                if game == 'wordle' and len(it.get('w', '')) != it.get('n'):
                    errors.append('%s %s: %r is not %s letters' % (rel, i, it.get('w'), it.get('n')))
                if game == 'taboo':
                    no = it.get('no', [])
                    if not isinstance(no, list) or not 2 <= len(no) <= 5:
                        errors.append('%s %s: needs 2-5 banned words' % (rel, i))
                    elif any(not isinstance(x, str) or not x.strip() for x in no):
                        errors.append('%s %s: a banned word is empty' % (rel, i))
                    # A banned word that is the card itself leaves nothing to describe.
                    elif any(fold(x.strip()) == fold(it.get('w', '').strip()) for x in no):
                        errors.append('%s %s: a banned word is the card itself' % (rel, i))
                if game == 'order':
                    a = it.get('a', [])
                    if not isinstance(a, list) or not 3 <= len(a) <= 6:
                        errors.append('%s %s: needs 3-6 things to order' % (rel, i))
                    elif len({fold(x.strip()) for x in a if isinstance(x, str)}) != len(a):
                        errors.append('%s %s: the things to order repeat' % (rel, i))
                if game in BOARD and it.get('p') not in (200, 400, 600):
                    errors.append('%s %s: p must be 200, 400 or 600' % (rel, i))
                if game == 'truefalse' and not isinstance(it.get('t'), bool):
                    errors.append('%s %s: t must be true or false' % (rel, i))
                # A liar question that holds its own answer cannot be lied about.
                if game == 'liar' and fold(it.get('a', '').strip()) and \
                        fold(it.get('a', '').strip()) in fold(it.get('q', '')):
                    errors.append('%s %s: the question contains its answer' % (rel, i))
                img = it.get('img', '')
                if img and (not isinstance(img, str) or '/' in img or '\\' in img or img.startswith('.')):
                    errors.append('%s %s: bad img %r' % (rel, i, img))
                # «من هذه الشخصية؟» is asked of every picture, so the picture is part of what makes
                # a question its own; without it, every image question would look like a duplicate.
                key = (game, fold(it.get('q', it.get('w', ''))).strip(), img)
                if key in texts:
                    errors.append('%s %s: same text as %s' % (rel, i, texts[key]))
                texts[key] = i
            row = {'id': p['id'], 'game': game, 'level': level, 'file': rel,
                   'n': len(p.get('items', []))}
            if game in HOUSE:
                # A house pack the TV already holds is skipped by name, so a corrected file needs
                # a new name: "sum" is what changed and "rev" is what renames it on the TV.
                row['sum'] = hashlib.sha1(raw.encode('utf-8')).hexdigest()[:12]
                house.append(row)
            else:
                packs.append(row)
    # Every category of a board game needs two questions at each value, or it is never dealt.
    for game in BOARD:
        folder = os.path.join(ROOT, 'packs', game)
        if not os.path.isdir(folder):
            continue
        tally = {}
        for name in sorted(os.listdir(folder)):
            if not name.endswith('.json'):
                continue
            with open(os.path.join(folder, name), encoding='utf-8') as f:
                for it in json.load(f).get('items', []):
                    tally.setdefault(it.get('cat', ''), {}).setdefault(it.get('p'), 0)
                    tally[it.get('cat', '')][it.get('p')] += 1
        for cat, by in sorted(tally.items()):
            short = [v for v in (200, 400, 600) if by.get(v, 0) < 2]
            if short:
                errors.append('packs/%s: category %r has under two at %s'
                              % (game, cat, ', '.join(str(v) for v in short)))
    if errors:
        print('\n'.join(errors))
        sys.exit(1)
    path = os.path.join(ROOT, 'manifest.json')
    try:
        with open(path, encoding='utf-8') as f:
            old = json.load(f)
    except Exception:
        old = {'version': 0, 'packs': []}
    was = {p['id']: p for p in old.get('house', [])}
    for row in house:
        before = was.get(row['id'])
        if before is None:
            row['rev'] = 1
        elif before.get('sum') == row['sum']:
            row['rev'] = before.get('rev', 1)
        else:
            row['rev'] = before.get('rev', 1) + 1
    same = old.get('packs') == packs and old.get('house', []) == house
    version = old.get('version', 0) + (0 if same else 1)
    out = {'version': version, 'packs': packs}
    # "house" only appears once there is something in it, so the file a TV reads stays as it was.
    if house:
        out['house'] = house
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
        f.write('\n')
    every = packs + house
    total = sum(p['n'] for p in every)
    print('manifest v%d: %d packs (%d of them house), %d items'
          % (version, len(every), len(house), total))
    for p in every:
        print('  %-28s %4d' % (p['id'], p['n']))


if __name__ == '__main__':
    main()
