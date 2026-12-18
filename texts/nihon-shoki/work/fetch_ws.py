# fetch_ws.py : zh.wikisource「日本書紀/卷第N」の 30 ページの wikitext を raw/wikisource-NN.txt に取る (照合用)。
# 1 行目に revid と時刻を書く。
import urllib.request, urllib.parse, json, os, time

D = os.path.dirname(os.path.abspath(__file__))
UA = 'yomipoyo-translation/0.1 (personal reading project)'
KAN = '一二三四五六七八九十'


def name(n):
    if n <= 10: return KAN[n - 1]
    if n < 20: return '十' + KAN[n - 11]
    if n == 20: return '二十'
    if n < 30: return '廿' + KAN[n - 21]
    return '三十'


os.makedirs(f'{D}/raw', exist_ok=True)
for n in range(1, 31):
    if os.path.exists(f"{D}/raw/wikisource-{n:02d}.txt"): continue
    title = f'日本書紀/卷第{name(n)}'
    u = 'https://zh.wikisource.org/w/api.php?' + urllib.parse.urlencode({
        'action': 'query', 'prop': 'revisions', 'rvprop': 'content|ids|timestamp', 'rvslots': 'main',
        'titles': title, 'format': 'json', 'formatversion': 2})
    d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': UA})))
    p = d['query']['pages'][0]
    r = p['revisions'][0]
    open(f'{D}/raw/wikisource-{n:02d}.txt', 'w').write(
        f"# zh.wikisource {title} revid {r['revid']} ({r['timestamp']})\n" + r['slots']['main']['content'])
    print(n, title, len(r['slots']['main']['content']))
    time.sleep(6)
