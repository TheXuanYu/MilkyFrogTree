"""把 ntfy 话题里最近 12 小时的心愿收进 wishes.json（按消息 id 去重）。"""
import json, os, urllib.request

TOPIC = 'milkyfrogtree-wishes-8k3q'
PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'wishes.json')

try:
    data = json.load(open(PATH, encoding='utf-8'))
except Exception:
    data = []
seen = {w.get('id') for w in data}
raw = urllib.request.urlopen(f'https://ntfy.sh/{TOPIC}/json?poll=1&since=12h', timeout=30).read().decode('utf-8')
new = 0
for line in raw.splitlines():
    try:
        m = json.loads(line)
    except Exception:
        continue
    text = (m.get('message') or '').strip()[:140]
    if m.get('event') != 'message' or not text or m.get('id') in seen:
        continue
    data.append({'id': m['id'], 'time': m.get('time'), 'text': text})
    seen.add(m['id'])
    new += 1
data = sorted(data, key=lambda w: w.get('time') or 0)[-3000:]
json.dump(data, open(PATH, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(f'new={new} total={len(data)}')
