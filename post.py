import csv, os, sys, time, datetime, requests

TOKEN = os.environ["IG_TOKEN"]
IG_ID = os.environ["IG_USER_ID"]
BASE = "https://graph.facebook.com"
JST = datetime.timezone(datetime.timedelta(hours=9))
today = datetime.datetime.now(JST).date().isoformat()


def check(r):
    """エラーなら内容を表示して止める"""
    if not r.ok:
        print("エラー:", r.status_code, r.text)
        sys.exit(1)
    return r.json()


def wait_ready(cid):
    """画像の処理が終わるまで待つ（最大5分）"""
    for _ in range(10):
        res = check(requests.get(f"{BASE}/{cid}", params={
            "fields": "status_code", "access_token": TOKEN}, timeout=30))
        status = res.get("status_code")
        if status == "FINISHED":
            return
        if status in ("ERROR", "EXPIRED"):
            print("コンテナ作成に失敗:", res)
            sys.exit(1)
        time.sleep(30)
    print("時間内に処理が終わりませんでした")
    sys.exit(1)


count = 0
with open("posts.csv", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        if row["date"].strip() != today:
            continue
        print("投稿します:", row["image_url"])
        res = check(requests.post(f"{BASE}/{IG_ID}/media", data={
            "image_url": row["image_url"].strip(),
            "caption": row["caption"],
            "access_token": TOKEN}, timeout=60))
        wait_ready(res["id"])
        res = check(requests.post(f"{BASE}/{IG_ID}/media_publish", data={
            "creation_id": res["id"], "access_token": TOKEN}, timeout=60))
        print("投稿成功！ メディアID:", res["id"])
        count += 1

if count == 0:
    print(f"{today} の投稿予定はありません")
