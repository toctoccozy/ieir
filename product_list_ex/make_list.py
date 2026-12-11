"""
カテゴリ一覧ページ用の説明文（約100〜120文字）を作る補助スクリプト。

使い方（ieir/product_list_ex で実行）:
  python3 make_list.py candidates gallery
      → 各ページの商品名と、句点で区切った文（番号・文字数つき）を表示する
        I1, I2… = 商品紹介文の文 / D1, D2… = 商品詳細の文（補う場合の候補）
        紹介文の連続する文で 100〜120文字に収まる組み合わせも表示する

  python3 make_list.py build gallery
      → {カテゴリ}_select.txt の指定どおりに文をつなげて {カテゴリ}.txt を作る
        select の書き方: 1行に「商品番号: 文番号, 文番号…」  例) 50096: I1, I3
        文は元の文章をそのまま使う（要約・言い換えはしない）

出力形式（{カテゴリ}.txt）: 1行目 商品番号 / 2行目 商品名 / 3行目 文章 / 4行目 空行
"""
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PRODUCTS = os.path.join(HERE, '..', 'products')
MIN_LEN, MAX_LEN = 100, 120


def clean(html):
    """タグ・改行・空白を除去する（<ruby> は読み仮名を落として本文だけ残す）。"""
    html = re.sub(r'<rp>.*?</rp>|<rt>.*?</rt>', '', html, flags=re.S)
    html = re.sub(r'<[^>]+>', '', html)
    html = re.sub(r'\{\{.*?\}\}|\{!!.*?!!\}', '', html, flags=re.S)
    return re.sub(r'\s+', '', html)


def split_sentences(text):
    """句点で区切る。「。」」のように閉じ括弧が続く場合はその後ろで区切る。"""
    return [s for s in re.findall(r'.+?。[」』）)]*|.+$', text) if s]


def product_name(html):
    """トップ画像・メイン画像の alt のうち、空でない最初のもの。"""
    for m in re.finditer(r'<img[^>]*src="([^"]*)"[^>]*alt="([^"]*)"', html):
        src, alt = m.groups()
        if alt.strip() and ('_01.' in src or 'main_600x600' in src or re.search(r'/\d{5,7}\.jpg$', src)):
            # タイトル画像の alt「「商品名」タイトル」→ 商品名
            m2 = re.fullmatch(r'「(.+)」タイトル', alt.strip())
            return m2.group(1) if m2 else alt.strip()
    m = re.search(r'<img[^>]*alt="([^"]+)"', html)
    return m.group(1).strip() if m else ''


def sentences(html):
    """(番号, 文) のリスト。I=商品紹介文、D=商品詳細の <p>。"""
    result = []
    m = re.search(r'<!-- 商品紹介文 -->.*?<p[^>]*>(.*?)</p>', html, re.S)
    if m:
        for i, s in enumerate(split_sentences(clean(m.group(1))), 1):
            result.append((f'I{i}', s))
    m = re.search(r'<!-- 商品詳細 -->(.*?)<!-- 価格', html, re.S) or re.search(r'<!-- 商品詳細 -->(.*)', html, re.S)
    if m:
        n = 0
        for p in re.findall(r'<p(?![^>]*leading-snug text-sm)[^>]*>(.*?)</p>', m.group(1), re.S):
            for s in split_sentences(clean(p)):
                if s.endswith(('。', '。」', '。』')):
                    n += 1
                    result.append((f'D{n}', s))
    return result


def pages(cat):
    files = glob.glob(os.path.join(PRODUCTS, cat, '*.html'))
    return sorted(files, key=lambda f: os.path.basename(f))


def candidates(cat):
    for f in pages(cat):
        no = os.path.basename(f)[:-5]
        html = open(f, encoding='utf-8').read()
        sents = sentences(html)
        print(f'===== {no}  {product_name(html)}')
        for key, s in sents:
            print(f'  {key:>4} ({len(s):>3}) {s}')
        intro = [s for k, s in sents if k.startswith('I')]
        combos = []
        for a in range(len(intro)):
            for b in range(a, len(intro)):
                total = sum(len(s) for s in intro[a:b + 1])
                if MIN_LEN <= total <= MAX_LEN:
                    combos.append(f'I{a + 1}-I{b + 1}={total}')
        print('  連続で収まる組み合わせ:', ', '.join(combos) or 'なし')
        print()


def build(cat):
    sel_path = os.path.join(HERE, f'{cat}_select.txt')
    out = []
    for line in open(sel_path, encoding='utf-8'):
        line = line.split('#')[0].strip()
        if not line:
            continue
        no, keys = [x.strip() for x in line.split(':', 1)]
        # 「| 商品名」があればその名前を使う（alt が空のページ用）
        keys, _, name = [x.strip() for x in keys.partition('|')]
        f = os.path.join(PRODUCTS, cat, f'{no}.html')
        html = open(f, encoding='utf-8').read()
        table = dict(sentences(html))
        text = ''.join(table[k.strip()] for k in keys.split(','))
        name = name or product_name(html)
        mark = '' if MIN_LEN <= len(text) <= MAX_LEN else '  ← 範囲外'
        print(f'{no}: {len(text)}文字{mark}' + ('' if name else '  ← 商品名なし'))
        out.append(f'{no}\n{name}\n{text}\n')
    path = os.path.join(HERE, f'{cat}.txt')
    open(path, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    print('→', path)


if __name__ == '__main__':
    if len(sys.argv) != 3 or sys.argv[1] not in ('candidates', 'build'):
        print(__doc__)
        sys.exit(1)
    {'candidates': candidates, 'build': build}[sys.argv[1]](sys.argv[2])
