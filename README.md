# 日本近現代文豪年譜

坪内逍遥から三島由紀夫まで、<!--n-->22<!--/n--> 人の文豪の一生を、地図と写真でたどるサイトです。掲載する人は順に追加しています。

**公開ページとリンク**

<!-- readme-links:start -->
- サイト：[日本近現代文豪年譜](https://on6848.github.io/bungo-nenpu/)
- サイト：[https://on6848.github.io/bungo-nenpu/](https://on6848.github.io/bungo-nenpu/)
<!-- readme-links:end -->

**サイト：https://on6848.github.io/bungo-nenpu/**

![夏目漱石のページ](docs/soseki.png)

## 見られるもの

| 場所 | 内容 |
|---|---|
| 入口の「文学の潮流」 | 写実主義から第三の新人まで 19 の潮流の時期。押すと、その期間の帯と、出典が名を挙げる文豪を示す。戦争の期間（赤茶の帯）、関東大震災、占領期を同じ時間軸に重ねて示す |
| 入口の「文豪」の絞り込み | 名前かよみがなを入れると、当てはまる人だけを一覧に残す |
| 入口の「文豪」 | 全員の生没年を、潮流と同じ時間軸に並べた年表 |
| 入口の「同じ場所で過ごした文豪」 | 東京の 17 の町（3 人以上）と、全国の都市（2 人以上）。地図の位置と、住んだ文豪の肖像・年を線で結ぶ |
| 人物のページの上 | 住まい・学校と仕事・会と雑誌・作品・交流を、1 本の時間軸に並べた一覧。押すと、その年へ移る |
| 年譜 | 生地から順に、日付、出来事の順で書いた 1 本の縦の年表。見出しは、移住・転居・戻る・留学・疎開・療養・帰省・旅行・滞在を分けて書く。日付は、出典にある最も細かい単位（日、月、季節、年）で書く |
| 作品の舞台 | 主な作品の舞台の土地と、作者がそこに住んだか訪れたか |
| 地図 | 住んだ場所の全て。場所はピンで示し（塗り＝住んだ場所、白抜き＝旅先）、年譜の番号と地図の番号は同じ場所を指す |
| 同じ場所で過ごした文豪 | 同じ町に住んだほかの文豪を、「（本人の名前）と同じ時期」「より前」「以降」に分けて示す |

![太宰治の年譜](docs/dazai.png)

![同じ場所で過ごした文豪の地図](docs/town.png)

「出典未確認」の印がある項目は、出典を確かめていない記録です。

![入口のページ](docs/index.png)

## 作り方

```mermaid
flowchart LR
  A[居住地と関係のデータ<br>bungo-relations-data] --> D[build.py]
  B[写真の説明と年<br>caps.txt] --> C[photo.py] --> E[photos.json と img/] --> D
  S[作品の舞台<br>settings.json] --> D
  D --> F[index.html と p/ の人物ページ]
```

```sh
git clone https://github.com/on6848/bungo-relations-data ~/bungo-relations-data
python3 build.py test   # 自己検査
python3 build.py        # 入口と人物のページを作り、この README の人数を書き換える
```

## 出典と利用条件

| 対象 | 出典 | 利用条件 |
|---|---|---|
| 居住地・関係・作品 | [bungo-relations-data](https://github.com/on6848/bungo-relations-data) | CC BY 4.0 |
| 肖像（下の 2 人を除く） | [国立国会図書館「近代日本人の肖像」](https://www.ndl.go.jp/portrait/) | 保護期間満了 |
| 肖像 2 人（永井荷風・三島由紀夫）、年譜の写真 | Wikimedia Commons | 写真ごとに作者と利用条件を表示（`photos.json` に全件） |
| 潮流の時期 | [コトバンク](https://kotobank.jp/)、Wikipedia「日本の近現代文学史」（項目ごとに画面に表示） | 時期の事実のみを使用 |
| 地図 | [国土地理院タイル](https://maps.gsi.go.jp/development/ichiran.html) | 出典を表示して利用 |
| 地図の表示 | [Leaflet](https://leafletjs.com/) 1.9.4 | BSD-2-Clause |

肖像は切り抜いて白黒にし、年譜の写真は縮小しました。写真には、コードと別の利用条件が適用されます。

- [日本近現代文豪年譜](https://on6848.github.io/bungo-nenpu/)
- [文豪の居住地と関係のデータ](https://github.com/on6848/bungo-relations-data)
