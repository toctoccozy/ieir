"""
タグ登録用の CSV を作る。（ieir/product_tag で実行: python3 make_tag_csv.py）

入力:
  tag_candidates.tsv … 最終のタグ一覧（グループ・タグ）
  product_list.tsv   … 商品番号・商品名・掲載元
出力:
  tag_master.csv     … ファイルA: グループ,タグ
  product_tags.csv   … ファイルB: 商品番号,グループ,タグ（1行に1タグ）
タグは商品名から下の RULES で判定する。RULES にないタグがあると [注意] を出す。
"""
import csv
import re

# (タグ, 商品名の正規表現, 除外する正規表現, 掲載元の条件)
RULES = {
    # IPキャラクター
    '名探偵コナン': (r'名探偵コナン|コナンVS|怪盗キッド', None, None),
    'ONE PIECE': (r'ONE PIECE|ワンピース|ルフィ|LUFFY|トラファルガー|ゾロ|ナミ|エース|オールブルー', None, 'プレミコ'),
    'ムーミン': (r'ムーミン|MOOMIN|スナフキン|リトルミイ|ミムラ|スティンキー', None, None),
    'メジャーリーグ': (r'大谷翔平|イチロー|MLB|ドジャース|山本由伸|佐々木朗希|村上宗隆|岡本和真', None, None),
    '美少女戦士セーラームーン': (r'セーラームーン', None, None),
    'サンリオ': (r'ハローキティ|シナモロール|ポムポムプリン|マイメロディ|クロミ|ハンギョドン|ポチャッコ|リトルツインスターズ', None, None),
    '刀剣乱舞': (r'刀剣乱舞', None, None),
    'スヌーピー': (r'スヌーピー|SNOOPY|ピーナッツ', None, None),
    '初音ミク': (r'初音ミク|雪ミク|桜ミク|鏡音|千本桜', None, None),
    'ザ・ビートルズ': (r'ビートルズ|BEATLES|ジョン・レノン', None, None),
    '手塚治虫作品': (r'手塚|鉄腕アトム|ブラック・ジャック|ジャングル大帝', None, None),
    'ハローキティ': (r'ハローキティ', None, None),
    '北斗の拳': (r'北斗の拳', None, None),
    '転生したらスライムだった件': (r'転生したらスライム', None, None),
    'ウマ娘 プリティーダービー': (r'ウマ娘', None, None),
    'エヴァンゲリオン': (r'エヴァンゲリオン|EVA', None, None),
    '響け！ユーフォニアム': (r'ユーフォニアム|リズと青い鳥', None, None),
    'ワイルド・スピード': (r'ワイルド・スピード', None, None),
    'ヴァイオレット・エヴァーガーデン': (r'ヴァイオレット・エヴァーガーデン', None, None),
    'SPY×FAMILY': (r'SPY×FAMILY', None, None),
    '薬屋のひとりごと': (r'薬屋のひとりごと', None, None),
    'ディズニー': (r'ディズニー|トイ・ストーリー|スター・ウォーズ', None, None),
    'ルパン三世': (r'ルパン三世', None, None),
    'ゴジラ': (r'ゴジラ', None, None),
    '頭文字D': (r'頭文字D', None, None),
    '銀河鉄道999': (r'銀河鉄道999', None, None),
    'モンスターハンター': (r'モンスターハンター', None, None),
    'うる星やつら': (r'うる星やつら', None, None),
    'ベルサイユのばら': (r'ベルサイユのばら', None, None),
    'ドラゴンボール': (r'ドラゴンボール', None, None),
    '仮面ライダー': (r'仮面ライダー', None, None),
    # 素材ブランド
    'セイコー': (r'セイコー|SEIKO', None, None),
    '純金': (r'純金|24金|金沢箔', None, None),
    '江戸切子': (r'江戸切子', None, None),
    '西陣織': (r'西陣織', None, None),
    '浅草文庫': (r'浅草文庫', None, None),
    '印伝': (r'印伝|印傳', None, None),
    'wicca': (r'wicca', None, None),
    'プラチナ': (r'プラチナ', None, None),
    'マダム・ナディーヌ': (r'ナディーヌ', None, None),
    'ギ・ラロッシュ': (r'ギ・ラロッシュ', None, None),
    'シチズン': (r'シチズン', None, None),
    '陶磁器': (r'有田焼|九谷焼|波佐見焼|柿右衛門', None, None),
    'INDEPENDENT': (r'INDEPENDENT', None, None),
    # モチーフ
    '鉄道': (r'新幹線|ドクターイエロー|D51|蒸気機関車|特急|ロマンスカー|北斗星|スペーシアX|こまち|はやぶさ|かもめ|のぞみ|つばさ|かがやき|くろしお|N700|500系|0系|寝台', None, None),
    '花': (r'(?<!嫁)花(?!嫁)|ローズ|薔薇|バラ|ブーケ|ボタニーク|蓮|ハマナス|クローバー', r'五等分の花嫁', None),
    '音楽': (r'ビートルズ|BEATLES|ジョン・レノン|マイケル・ジャクソン|デヴィッド・ボウイ|フェンダー', None, None),
    '干支': (r'干支|未年|午年|巳年|辰年|月うさぎ|吉祥福未', None, None),
    'クルマ': (r'頭文字D|ワイルド・スピード|ランチア|サーキットの狼|RX-7|ダッジ', None, None),
    '皇室': (r'天皇|皇后', None, None),
    'うさぎ': (r'うさぎ', None, None),
    '桜': (r'桜|櫻', None, None),
    '鳥': (r'ふくろう|シマエナガ|鳳凰|瑞鳥|翡翠', None, None),
    '龍': (r'龍', None, None),
    '名所・世界遺産': (r'名城|世界遺産|サグラダ|奥入瀬|東海道', None, None),
    'ねこ': (r'猫|子猫|Ship\'s Cat|かぎしっぽ', None, None),
    '仏教・仏像': (r'観音|菩薩|地蔵|曼荼羅', None, None),
    'スポーツ': (r'大谷翔平|イチロー|MLB|ドジャース|山本由伸|佐々木朗希|村上宗隆|岡本和真|キャプテン翼|ハイキュー', None, None),
    'パンダ': (r'パンダ', None, None),
    # 商品タイプ形状
    '腕時計': (r'ウオッチ|ウォッチ|腕時計|腕巻時計|クロノグラフ|Watch|シチズン', r'Jewelry', None),
    '財布': (r'財布|ウォレット', None, None),
    'バッグ': (r'バッグ|リュック|トート|ショルダー|ポシェット|ホルスター', None, None),
    'コイン・貨幣': (r'金貨|銀貨|貨幣|コインコレクション|小判', r'ペンダント', None),
    'ネックレス・ペンダント': (r'ペンダント|ネックレス', None, None),
    'アパレル': (r'ワンピース|コート|ブルゾン|チュニック|カーディガン|ジレ|ブラウス|アンサンブル|シャツ|スウィングトップ|ハット|ポンチョ', None, '!プレミコ'),
    'グラス': (r'グラス', None, None),
    'シューズ': (r'シューズ|スニーカー|パンプス|ブーツ|靴|ローファー|サンダル', None, None),
    '絵画・版画': (r'版画|複製画|肉筆画|絹本|複製原画|キャラクター大行進|手塚ファミリー|あしたのジョー 死闘|命をつなぐ', None, None),
    'オルゴール': (r'オルゴール', None, None),
    'カードケース・スマホケース': (r'カードケース|スマホケース|名刺入れ', None, None),
    '切手': (r'切手', None, None),
    'リング': (r'リング', r'ダブルリングネックレス', None),
    '彫刻・置物': (r'ブロンズ|一木造り|昇龍|合掌地蔵|飾りコレクション', None, None),
    '掛時計・置時計': (r'カッコウ時計|掛時計', None, None),
    'ブレスレット': (r'ブレスレット', None, None),
    '懐中時計': (r'懐中時計', None, None),
}


def match(tag, name, src):
    pat, ex, cond = RULES[tag]
    if cond == 'プレミコ' and 'プレミコ' not in src:
        return False
    if cond == '!プレミコ' and 'プレミコ' in src:
        return False
    if ex and re.search(ex, name):
        return False
    return bool(re.search(pat, name))


tags = []
with open('tag_candidates.tsv', encoding='utf-8') as f:
    next(f)
    for line in f:
        cols = line.rstrip('\n').split('\t')
        if len(cols) >= 2 and cols[1]:
            tags.append((cols[0], cols[1]))
for g, t in tags:
    if t not in RULES:
        print(f'[注意] 判定ルールのないタグ: {g} / {t}')

products = []
with open('product_list.tsv', encoding='utf-8') as f:
    next(f)
    for line in f:
        no, name, src = line.rstrip('\n').split('\t')
        products.append((no, name, src))

with open('tag_master.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f)
    w.writerow(['グループ', 'タグ'])
    w.writerows(tags)

count = {t: 0 for _, t in tags}
untagged = []
with open('product_tags.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f)
    w.writerow(['商品番号', 'グループ', 'タグ'])
    for no, name, src in products:
        hit = [(g, t) for g, t in tags if t in RULES and match(t, name, src)]
        for g, t in hit:
            w.writerow([no, g, t])
            count[t] += 1
        if not hit:
            untagged.append((no, name))

print(f'ファイルA: {len(tags)}タグ / ファイルB: {sum(count.values())}行（{len(products)}商品）')
for g, t in tags:
    print(f'  {count[t]:4d}  {g} / {t}')
print(f'タグなし: {len(untagged)}件')
for no, name in untagged:
    print('  ', no, name)
