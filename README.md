# 文豪の年譜

坪内逍遥から三島由紀夫まで、22 人の文豪の一生を、地図と写真でたどるサイトです。

**サイト：https://on6848.github.io/bungo-nenpu/**

![夏目漱石のページ](docs/soseki.png)

## 見られるもの

| 場所 | 内容 |
|---|---|
| 入口 | 22 人の生没年を並べた年表と、同じ町に住んだ文豪の一覧 |
| 人物のページの上 | 住まい・学校と仕事・会と雑誌・作品・交流を、1 本の時間軸に並べた一覧。押すと、その年へ移る |
| 年譜 | 1 年ごとの出来事と、ゆかりの写真。各項目に出典がある |
| 地図 | 住んだ場所の全て。年譜で読んでいる項目の場所を紺で塗る |
| この町に住んだ文豪 | 同じ町に住んだほかの文豪と、その年 |

「出典未確認」の印がある項目は、出典を確かめていない記録です。

![入口のページ](docs/index.png)

## 作り方

```mermaid
flowchart LR
  A[居住地と関係のデータ<br>bungo-relations-data] --> D[build.py]
  B[写真の説明と年<br>caps.txt] --> C[photo.py] --> E[photos.json と img/] --> D
  D --> F[index.html と p/ の 22 ページ]
```

```sh
git clone https://github.com/on6848/bungo-relations-data ~/bungo-relations-data
python3 build.py test   # 自己検査
python3 build.py        # 23 ページを作る
```

## 出典と利用条件

| 対象 | 出典 | 利用条件 |
|---|---|---|
| 居住地・関係・作品 | [bungo-relations-data](https://github.com/on6848/bungo-relations-data) | CC BY 4.0 |
| 肖像 20 人 | [国立国会図書館「近代日本人の肖像」](https://www.ndl.go.jp/portrait/) | 保護期間満了 |
| 肖像 2 人（永井荷風・三島由紀夫）、年譜の写真 | Wikimedia Commons | 写真ごとに作者と利用条件を表示（`photos.json` に全件） |
| 地図 | [国土地理院タイル](https://maps.gsi.go.jp/development/ichiran.html) | 出典を表示して利用 |
| 地図の表示 | [Leaflet](https://leafletjs.com/) 1.9.4 | BSD-2-Clause |

肖像は切り抜いて白黒にし、年譜の写真は縮小しました。写真には、コードと別の利用条件が適用されます。

## リンク

- [文豪の年譜](https://on6848.github.io/bungo-nenpu/)
- [文豪 22 人の居住地と関係のデータ](https://github.com/on6848/bungo-relations-data)
