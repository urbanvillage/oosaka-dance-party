# 大阪ダンスパーティー情報

大阪府内の社交ダンスパーティー日程サイトです。

## 公開のしかた（GitHub Pages）

1. GitHubで新しいリポジトリを作り、このフォルダの中のファイルをすべてアップロードします（フォルダはありません）。
   自動更新の設定は `.github/workflows/update.yml` にあります（2026-12-25 設定済み）。
2. Settings → Pages で、Branch を `main`、フォルダを `/ (root)` にして保存します。
3. Actions タブで「Update site」を手動で一度実行し、動くことを確かめます。

## 公開前に設定すること（config.json）

| 項目 | 内容 |
| --- | --- |
| `site_url` | 公開後のURL |
| `contact_email` | 問い合わせ先のメールアドレス（兵庫版と同じものを設定済み） |
| `ga_id` | GoogleアナリティクスのID（設定済み。空にすると計測しない） |
| `form_url` | 掲載申請フォームのURL（大阪府版を設定済み） |

書き換えたら `python3 build.py` を実行します。パソコンにPythonがない場合は、Actions の「Update site」を手動実行すると反映されます。

## 日程の更新

- 毎日0:43に `update.py` が情報源を読み取り、日程を更新します。終わった日程は画面からも自動で消えます。
- 手で追加するときは `parties.json` に1行足し、`"src":"manual"` を付けます。

      {"venue":"kita","date":"2027-02-20","time":"13:00〜16:30","org":"主催名","fee":1000,"note":"","src":"manual"}

- 会場は `venues.json`、教室は `studios.json`、定期開催は `regular.json`を編集します。
- 競技会は兵庫版の「関西の社交ダンス競技会日程 2027年」へリンクしています。URLは `build.py` の `COMP` です。
- 祝日は `app.js` の `HOL` にあります（2027年5月分まで）。
- 「社交ダンスが初めての方へ」の本文は `beginner_body.txt` を編集します。
- HTMLは自動生成されるため、直接編集せず `build.py` か各 `.json` を直してください。
