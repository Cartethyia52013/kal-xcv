#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从公共通道拉取最近的星，合并进 stars.json（永久存档）。仅用标准库。"""
import json, os, sys, time, urllib.request

TOPIC = 'kalxcv-xinghe-c4e91b'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STARS = os.path.join(ROOT, 'stars.json')


def fetch():
    url = 'https://ntfy.sh/%s/json?poll=1&since=all' % TOPIC
    for i in range(4):
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                raw = r.read().decode('utf-8', 'ignore')
            out = []
            for line in raw.splitlines():
                line = line.strip()
                if not line:
                    continue
                try:
                    m = json.loads(line)
                    o = json.loads(m.get('message', ''))
                    if o and o.get('id') and o.get('n'):
                        out.append({'id': str(o['id'])[:40], 'n': str(o['n'])[:12],
                                    's': str(o.get('s', ''))[:40], 'c': str(o.get('c', ''))[:24],
                                    't': int(o.get('t') or 0)})
                except Exception:
                    pass
            return out
        except Exception as e:
            print('fetch failed (%d): %s' % (i, e))
            time.sleep(5)
    return []


def main():
    try:
        old = json.load(open(STARS, encoding='utf-8'))
    except Exception:
        old = {'v': 1, 'stars': []}
    seen = {x['id']: x for x in old.get('stars', [])}
    before = len(seen)
    for x in fetch():
        seen.setdefault(x['id'], x)
    stars = sorted(seen.values(), key=lambda x: x.get('t', 0))
    if len(stars) == before:
        print('no new stars, total', len(stars))
        return
    json.dump({'v': 1, 'updated': stars[-1]['t'] if stars else 0, 'stars': stars},
              open(STARS, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('added', len(stars) - before, 'total', len(stars))


if __name__ == '__main__':
    main()
