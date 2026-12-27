# 日めくりカレンダー 2027（LINE配信）

毎朝7時（日本時間）に、その日の日めくり画像を LINE 公式アカウントの友だち全員に送ります。
毎月1日は、月の表紙もいっしょに送ります（1回の配信にまとめるので1通として数えられます）。

- `himekuri/images/d/MMDD.jpg` … 日付ごとの画像（365枚）、`himekuri/images/d/p/` はプレビュー用の小さい画像
- `himekuri/images/c/MM.jpg` … 月の表紙（12枚）、`himekuri/images/c/p/` はプレビュー用
- `himekuri/send.py` … 送信の処理
- `.github/workflows/himekuri-line.yml` … 毎朝の自動実行の設定

## 必要な設定

リポジトリの Settings → Secrets and variables → Actions に、次の名前で登録します。

- `LINE_CHANNEL_ACCESS_TOKEN` … LINE Developers で発行したチャネルアクセストークン（長期）

## テスト

Actions → 日めくり配信 → Run workflow で、日付（例 `0101`）を入れて実行できます。
`dry_run` が `true` のままなら、送らずに内容だけ確認します。`false` にすると実際に送ります（通数に数えられます）。
