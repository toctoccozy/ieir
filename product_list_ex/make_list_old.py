"""
現在の（旧）商品ページから一覧ページ用の説明文（約120〜150文字）を作り、
recategory の一覧ページに反映する補助スクリプト。スヌーピー・キティ用。
（make_list.py は変換済みの products/ を読むが、こちらは公開中の旧ページを読む）

使い方（ieir/product_list_ex で実行）:
  python3 make_list_old.py fetch snoopy
      → {カテゴリ}_select.txt の商品番号の旧ページを https://iei.jp/{番号}/ から取得し
        old_pages/{カテゴリ}/{番号}.html に保存する（保存済みのものは取得しない）
  python3 make_list_old.py candidates snoopy
      → 句点で区切った文を番号・文字数つきで表示する
        I1, I2… = 商品紹介文（p.txt-goods / p.intro）の文
        D1, D2… = 商品詳細の <p> の文
        A1, A2… = 画像の alt に書かれた文章の文（キティなど本文が画像のページ用）
  python3 make_list_old.py build snoopy
      → {カテゴリ}_select.txt の指定どおりに文をつなげて {カテゴリ}.txt を作る
  python3 make_list_old.py apply snoopy
      → {カテゴリ}.txt の説明文を ../views/recategory/{カテゴリ}/index.html の
        同じ商品番号（<a href="/番号">）のブロックの <dd> に入れる

select の書き方: 1行に「商品番号: 文番号, 文番号…」  例) 51645: I1, I2
  - 文は元の文章をそのまま使う（要約・言い換えはしない）
  - 旧ページの <br> は使わず、句点（。）の後ろにだけ <br> を入れる（文章の最後を除く）
    「。」」のように閉じ括弧が続く場合はその後ろに入れる
  - 文字数は <br> を除いて数える

出力形式（{カテゴリ}.txt）: 1行目 商品番号 / 2行目 商品名 / 3行目 文章 / 4行目 空行
"""
import html as H
import os
import re
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
VIEWS = os.path.join(HERE, '..', 'views', 'recategory')
MIN_LEN, MAX_LEN = 120, 150
BR = '<br>'


def clean(s):
    """<br> 以外のタグ・改行・空白を除去する（<ruby> は読み仮名を落とす）。"""
    s = re.sub(r'<rp>.*?</rp>|<rt>.*?</rt>', '', s, flags=re.S)
    s = re.sub(r'<br\s*/?>', '\0', s, flags=re.I)
    s = re.sub(r'<[^>]+>', '', s)
    s = re.sub(r'\s+', '', H.unescape(s))
    return s.replace('\0', BR)


def length(s):
    return len(s.replace(BR, ''))


def split_sentences(text):
    """句点で区切る。「。」」のように閉じ括弧が続く場合はその後ろで区切る。
    文の前にある <br> は (文, 前に<br>があったか) として返す。"""
    result = []
    for s in re.findall(r'.+?。[」』）)]*|.+$', text):
        lead = s.startswith(BR)
        s = re.sub(rf'^(?:{BR})+|(?:{BR})+$', '', s)
        if s:
            result.append((s, lead))
    return result


def sentences(html):
    """{番号: (文, 前に<br>があったか)}。番号は I/D/A + 連番。"""
    table = {}
    m = (re.search(r'<p class="(?:txt-goods|intro)[^"]*">(.*?)</p>', html, re.S)
         or re.search(r'<div class="intro[^"]*">(.*?)</div>', html, re.S))
    if m:
        for i, s in enumerate(split_sentences(clean(m.group(1))), 1):
            table[f'I{i}'] = s
    body = re.search(r'<!--商品詳細▼-->(.*?)<!--商品詳細▲-->', html, re.S)
    if body:
        n = 0
        for cls, p in re.findall(r'<p( class="[^"]*")?[^>]*>(.*?)</p>', body.group(1), re.S):
            if any(k in (cls or '') for k in ('txt-goods', 'intro', 'img-cnt', 'cart', 'flt')):
                continue
            for s, lead in split_sentences(clean(p)):
                if s.endswith(('。', '。」', '。』')):
                    n += 1
                    table[f'D{n}'] = (s, lead)
    n = 0
    for alt in re.findall(r'<img[^>]*alt="([^"]{40,})"', html):
        for part in alt.split('／'):
            for s, _ in split_sentences(clean(part)):
                n += 1
                table[f'A{n}'] = (s, False)
    return table


def product_name(html):
    m = re.search(r'<title>([^|<／]*)', html)
    return m.group(1).strip() if m else ''


def read_select(cat):
    path = os.path.join(HERE, f'{cat}_select.txt')
    for line in open(path, encoding='utf-8'):
        line = line.split('#')[0].strip()
        if line:
            no, keys = [x.strip() for x in line.split(':', 1)]
            yield no, [k.strip() for k in keys.split(',') if k.strip()]


def page_path(cat, no):
    return os.path.join(HERE, 'old_pages', cat, f'{no}.html')


def load(cat, no):
    return open(page_path(cat, no), encoding='utf-8', errors='replace').read()


def fetch(cat):
    os.makedirs(os.path.join(HERE, 'old_pages', cat), exist_ok=True)
    for no, _ in read_select(cat):
        path = page_path(cat, no)
        if os.path.exists(path):
            print(f'{no}: 保存済み')
            continue
        req = urllib.request.Request(f'https://iei.jp/{no}/', headers={'User-Agent': 'Mozilla/5.0'})
        data = urllib.request.urlopen(req, timeout=30).read()
        open(path, 'wb').write(data)
        print(f'{no}: 取得 {len(data)} bytes')
        time.sleep(1)


def candidates(cat):
    for no, _ in read_select(cat):
        html = load(cat, no)
        table = sentences(html)
        print(f'===== {no}  {product_name(html)}')
        for key, (s, _) in table.items():
            print(f'  {key:>4} ({length(s):>3}) {s}')
        print()


def join(table, keys):
    """文をつなげる。旧ページの <br> は外し、句点の後ろにだけ <br> を入れる（最後は除く）。"""
    text = ''.join(table[k][0] for k in keys).replace(BR, '')
    return re.sub(r'(。[」』）)]*)(?=.)', rf'\1{BR}', text)


def build(cat):
    out = []
    for no, keys in read_select(cat):
        html = load(cat, no)
        text = join(sentences(html), keys)
        mark = '' if MIN_LEN <= length(text) <= MAX_LEN else '  ← 範囲外'
        print(f'{no}: {length(text)}文字{mark}')
        out.append(f'{no}\n{product_name(html)}\n{text}\n')
    path = os.path.join(HERE, f'{cat}.txt')
    open(path, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    print('→', path)


def apply(cat):
    items = {}
    blocks = open(os.path.join(HERE, f'{cat}.txt'), encoding='utf-8').read().strip().split('\n\n')
    for b in blocks:
        no, _name, text = b.split('\n', 2)
        items[no.strip()] = text.strip()
    path = os.path.join(VIEWS, cat, 'index.html')
    src = open(path, encoding='utf-8').read()
    lis = re.split(r'(?=\n\s*<li class=)', src)
    done = set()
    for i, li in enumerate(lis):
        m = re.search(r'<a href="/(\d{5})"', li)
        if not m or m.group(1) not in items:
            continue
        no = m.group(1)
        new, n = re.subn(r'(<dd[^>]*>)\s*?.*?\n([ \t]*)</dd>',
                         lambda d: f'{d.group(1)}\n{d.group(2)}    {items[no]}\n{d.group(2)}</dd>',
                         li, count=1, flags=re.S)
        if n:
            lis[i] = new
            done.add(no)
    open(path, 'w', encoding='utf-8').write(''.join(lis))
    for no in items:
        print(f'{no}: {"反映" if no in done else "[注意] 一覧ページに見つからない"}')
    print('→', path)


if __name__ == '__main__':
    cmds = {'fetch': fetch, 'candidates': candidates, 'build': build, 'apply': apply}
    if len(sys.argv) != 3 or sys.argv[1] not in cmds:
        print(__doc__)
        sys.exit(1)
    cmds[sys.argv[1]](sys.argv[2])
