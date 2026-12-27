"""日めくりカレンダー 2027 を LINE 公式アカウントから毎日配信するスクリプト。

GitHub Actions から毎朝実行される。
- 日本時間の「今日」の画像（images/d/MMDD.jpg）を友だち全員に送る
- 毎月1日は、その月の表紙（images/c/MM.jpg）も同じ1回の配信に入れる（1通として数えられる）
- 2027年以外の日は何も送らない
- 同じ日に二重に送らないよう、日付ごとに決まった再送キーを付ける

必要な設定（GitHub の Secrets）:
  LINE_CHANNEL_ACCESS_TOKEN  … LINE Developers で発行したチャネルアクセストークン
"""
import json
import os
import sys
import urllib.error
import urllib.request
import uuid
from datetime import datetime, timedelta, timezone

YEAR = 2027
JST = timezone(timedelta(hours=9))
API = "https://api.line.me/v2/bot/message/broadcast"


def image_base_url() -> str:
    # 画像は Cloudflare Pages で公開されているサイトの himekuri/images に置く
    return os.environ.get("IMAGE_BASE", "https://nami-official-site.pages.dev/himekuri/images").rstrip("/")


def target_date() -> datetime:
    # 手動実行のときだけ、MMDD を指定してその日の分を送れる（テスト用）
    manual = os.environ.get("TARGET_MMDD", "").strip()
    if manual:
        return datetime(YEAR, int(manual[:2]), int(manual[2:]), tzinfo=JST)
    return datetime.now(JST)


def image_message(base: str, kind: str, name: str) -> dict:
    return {
        "type": "image",
        "originalContentUrl": f"{base}/{kind}/{name}.jpg",
        "previewImageUrl": f"{base}/{kind}/p/{name}.jpg",
    }


def main() -> None:
    day = target_date()
    if day.year != YEAR:
        print(f"{day:%Y-%m-%d} は {YEAR} 年ではないので送りません。")
        return

    base = image_base_url()
    mmdd = f"{day:%m%d}"
    messages = []
    if day.day == 1:
        messages.append(image_message(base, "c", f"{day:%m}"))  # 月の表紙
    messages.append(image_message(base, "d", mmdd))               # その日の画像

    dry_run = os.environ.get("DRY_RUN", "").lower() in ("1", "true", "yes")
    print(f"{day:%Y-%m-%d} の配信内容:")
    for m in messages:
        print("  ", m["originalContentUrl"])
    if dry_run:
        print("DRY_RUN のため、実際には送っていません。")
        return

    token = os.environ.get("LINE_CHANNEL_ACCESS_TOKEN", "")
    if not token:
        sys.exit("LINE_CHANNEL_ACCESS_TOKEN が設定されていません（GitHub の Secrets に登録してください）")

    # 同じ日付には同じキーを使う → GitHub が二重に動いても LINE 側で1回分として扱われる
    retry_key = str(uuid.uuid5(uuid.NAMESPACE_URL, f"himekuri-{YEAR}-{mmdd}-{os.environ.get('TARGET_MMDD','')}"))
    req = urllib.request.Request(
        API,
        data=json.dumps({"messages": messages}).encode(),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {token}",
            "X-Line-Retry-Key": retry_key,
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as res:
            print("送信しました。", res.status)
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")
        if e.code == 409:
            print("今日の分はすでに送信済みでした（二重送信を防ぎました）。")
            return
        sys.exit(f"送信に失敗しました: {e.code} {body}")


if __name__ == "__main__":
    main()
