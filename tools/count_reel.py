"""Count one reel's follower votes from the Instagram comments export.

Usage:
    python3 tools/count_reel.py "<comments.csv>" [--top-level-only]

Rule (ONE-GLOBE-system.md, rule 4): one vote per follower per reel = the first
country they name in that reel (comments in time order). Israel is not counted.
Prints the votes per country as CSV on stdout, and on stderr the follower
comments where no country was found, so they can be checked by hand.
"""
import csv, sys, os
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from detect_country import detect

path = sys.argv[1]
top_only = '--top-level-only' in sys.argv
rows = list(csv.DictReader(open(path, encoding='utf-8-sig')))
rows.sort(key=lambda r: r['Date (UTC)'])
vote, unknown = {}, {}
for r in rows:
    u = r['Commenter']
    if r['Follows account?'] != 'Yes' or u == 'oneglobe.world' or u in vote:
        continue
    if top_only and r['Type'] != 'Top-level':
        continue
    c = detect(r['Comment'])
    if c and c != 'Israel':
        vote[u] = c
        unknown.pop(u, None)
    elif not c:
        unknown.setdefault(u, []).append(r['Comment'])
cnt = Counter(vote.values())
w = csv.writer(sys.stdout)
w.writerow(['country', 'votes'])
for c, v in cnt.most_common():
    w.writerow([c, v])
print(f'{len(vote)} follower votes', file=sys.stderr)
for u, cs in unknown.items():
    print(f'NO COUNTRY  {u}: ' + ' | '.join(x.replace('\n', ' ')[:80] for x in cs), file=sys.stderr)
