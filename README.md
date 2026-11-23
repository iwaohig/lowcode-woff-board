# lowcode-woff-board

LINE WORKS の WOFF (ミニアプリ) の入力フォームを、**サーバーを置かずに Power Automate / Make だけで動かす**サンプルです。
送信内容は、WOFF の SDK で取ったアクセストークンを使って、送った本人の名前で掲示板に投稿します。

| フォルダ | 中身 |
|---|---|
| `powerautomate/form.html` | Power Automate 版の画面。フロー「画面 (GET)」の応答で返す。`__POST_URL__` はフローが送信用フローの URL に置き換える |
| `connector/lineworks-board.swagger.json` | 掲示板 API のカスタムコネクタ (OAuth 2.0) の定義。人がいない投稿に使う場合の参考 |
| `make/forms.html` | Make 版の画面。フォームの中身は Make のデータストアの「定義」から組み立てる |
| `make/forms/*.json` | 定義の例 (`_index` = 一覧、`shodan` = 商談登録、`weekly` = 週報) |
| `make/build_forms_blueprint.py` | Make のシナリオの設計図 (blueprint) を作るスクリプト。`HOOK_ID` と `DATASTORE_ID` を自分の値にして `py build_forms_blueprint.py` |
| `docs/images/` | 記事用の画面写真 |

手順と説明は Qiita の記事にあります。

- サーバーを置かずに LINE WORKS の WOFF で入力フォームを作る (Power Automate だけで掲示板に投稿)
- Make のシナリオ 1 本で LINE WORKS の WOFF フォームを何種類も出す (定義をデータストアに置いて切り替え)

画面の選択肢 (会社名など) は架空のものです。
