"""
管理画面に入力する title / meta description / meta keywords / Twitter・OGP用説明文 を作る補助スクリプト。

使い方（ieir/product_meta で実行）:
  python3 make_meta.py gallery
      → {カテゴリ}_select.txt の指定と ../product_list_ex/{カテゴリ}.txt から {カテゴリ}.txt を作る

元データ:
  - 商品名・説明文: ../product_list_ex/{カテゴリ}.txt（make_list.py で作った一覧用の説明文）
  - OGP用の文: ../products/{カテゴリ}/{商品番号}.html の文（make_list.py candidates の番号）

select の書き方: 1行に「商品番号: 文番号, 文番号… | キーワード,キーワード… | title」
  例) 50096: I1 | 髙村光雲,聖観世音菩薩,観音像 | 髙村光雲 総本金箔 聖観世音菩薩 ブロンズ美術作品
  - 文は元の文章をそのまま使う（要約・言い換えはしない）
  - キーワードの最後に「IEI」を自動で付ける
  - title を省略すると商品名をそのまま使う

ルール:
  - title            = 商品タイトルとして読める短い形（select で指定。サイト名は付けない）
  - meta keywords    = select で指定した語句 + IEI
  - meta description = 一覧用の説明文をそのまま
  - Twitter/OGP用    = select で指定した文（60〜80文字）

出力形式（{カテゴリ}.txt）:
  商品番号 / 商品名 / title: / 内容 / keywords: / 内容 / description: / 内容 / og:description: / 内容 / 空行
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LIST_EX = os.path.join(HERE, '..', 'product_list_ex')
sys.path.insert(0, LIST_EX)
import make_list  # noqa: E402  文の区切り・番号付けを make_list.py と共通にする

OGP_MIN, OGP_MAX = 60, 80
SITE_KEYWORD = 'IEI'


def read_list(cat):
    items = {}
    for block in open(os.path.join(LIST_EX, f'{cat}.txt'), encoding='utf-8').read().strip().split('\n\n'):
        no, name, text = block.strip().split('\n', 2)
        items[no.strip()] = (name.strip(), text.strip())
    return items


def main(cat):
    items = read_list(cat)
    out = []
    for line in open(os.path.join(HERE, f'{cat}_select.txt'), encoding='utf-8'):
        line = line.split('#')[0].strip()
        if not line:
            continue
        no, rest = [x.strip() for x in line.split(':', 1)]
        keys, words, title = (rest.split('|') + ['', ''])[:3]
        keys, words, title = keys.strip(), words.strip(), title.strip()
        name, desc = items[no]
        html = open(os.path.join(make_list.PRODUCTS, cat, f'{no}.html'), encoding='utf-8').read()
        table = dict(make_list.sentences(html))
        ogp = ''.join(table[k.strip()] for k in keys.split(','))
        keywords = ','.join([w.strip() for w in words.split(',') if w.strip()] + [SITE_KEYWORD])
        mark = '' if OGP_MIN <= len(ogp) <= OGP_MAX else '  ← OGP範囲外'
        title = title or name
        print(f'{no}: title {len(title)}文字 / description {len(desc)}文字 / OGP {len(ogp)}文字{mark}')
        out.append('\n'.join([no, name,
                              'title:', title,
                              'keywords:', keywords,
                              'description:', desc,
                              'og:description:', ogp]) + '\n')
    path = os.path.join(HERE, f'{cat}.txt')
    open(path, 'w', encoding='utf-8').write('\n'.join(out))
    print('→', path)


if __name__ == '__main__':
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(1)
    main(sys.argv[1])
