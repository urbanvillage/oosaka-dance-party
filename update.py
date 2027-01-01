#!/usr/bin/env python3
"""乾さんのHP（大阪市内版・大阪府版）を読み取り、parties.json を更新して全ページを作り直します。
・"src":"manual" を付けた日程は手入力とみなし、開催日が過ぎるまで残します
・読み取り件数が前回の半分を下回ったときは更新せず、エラーで知らせます
使い方: python3 update.py     テスト: python3 update.py --fixtures フォルダ --today 2026-12-24 --dry"""
import argparse, html, json, os, re, subprocess, sys, unicodedata
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
R = Path(__file__).resolve().parent
URL = {"city": "https://tatsumi-n.private.coocan.jp/PartySch.htm", "pref": "https://tatsumi-n.private.coocan.jp/PartySch0.html"}
DOW = "月火水木金土日"
# 情報源の曜日が書き間違いで、日付のほうが正しいと判断した日程（会場ID, 日付）。注意書きを付けない
DATE_OK = {("chuo", "2027-01-13"), ("chuo", "2027-01-27")}   # KDK。情報源は「木」、正しくは水曜
ROW = re.compile(r"^[・･]?\s*(\d{1,2})月\s*(\d{1,2})日\s*(?:\(([月火水木金土日祝・]+)\))?\s*(\d{1,2}:\d{2})\s*[~〜\-]\s*(\d{1,2}:\d{2})\s*[LS]?\s*[\\¥]\s*([\d,]+)円?\s*(.*)$")

def lines(b):
    try: t = b.decode("utf-8")
    except UnicodeDecodeError: t = b.decode("cp932", "replace")
    t = re.sub(r"(?s)<!--.*?-->|<(script|style|title)\b.*?</\1>", "", t)
    t = re.sub(r"[\r\n]+", "", t)
    t = re.sub(r"(?i)<br\s*/?>|</?(p|div|tr|li|ul|dl|dt|dd|h\d|table)\b[^>]*>", "\n", t)
    t = unicodedata.normalize("NFKC", html.unescape(re.sub(r"<[^>]+>", "", t))).replace("∼", "~")
    return [x.strip() for x in t.split("\n") if x.strip()]

def parse(b, page, venues, today, old):
    out, warn, vid = [], [], None
    for l in lines(b):
        h = re.match(r"^[(（]\s*(\d+)\s*[)）]\s*(.+)$", l)
        if h:
            vid = next((v["id"] for v in venues if v["page"] == page and unicodedata.normalize("NFKC", v["key"]) in h[2]), None); continue
        m = ROW.match(l)
        if not m:
            if re.search(r"\d+月\s*\d+日.*\d:\d\d", l): warn.append(f"読み取れない行: {l}")
            continue
        if not vid: warn.append(f"会場が分からない行: {l}"); continue
        c = []
        for y in (today.year - 1, today.year, today.year + 1):
            try: c.append(date(y, int(m[1]), int(m[2])))
            except ValueError: pass
        c = [d for d in c if -180 <= (d - today).days <= 300]
        if not c: warn.append(f"日付を決められない行: {l}"); continue
        # 年の記載がないため、曜日の合う年を優先し、次に今日に近い年とする
        d = min(c, key=lambda x: (bool(m[3]) and DOW[x.weekday()] not in m[3], abs((x - today).days)))
        if d < today: continue
        name = m[7].strip()
        notes = [x.strip() for x in re.findall(r"\(([^)]*)\)", name)]
        base = re.sub(r"\([^)]*\)", "", name).strip()
        if "要予約" in base: base = base.replace("要予約", "").strip(); notes.append("要予約")
        full = {"KDK": "KDK（関西ダンス交流会）"}
        if base in full: base, notes = full[base], [n for n in notes if "交流会" not in n]
        base = {"カーネション": "カーネーション"}.get(base, base)
        ren = {"新春P": "新春パーティー", "X'mas": "クリスマス", "X’mas": "クリスマス", "お見合いP": "お見合いパーティー", "パーティ": ""}
        notes = [x for x in (re.sub(r"前売\s*[\\¥]?\s*(\d)(\d{3})$", r"前売\1,\2円", ren.get(n, n)) for n in notes) if x]
        if m[3] and DOW[d.weekday()] not in m[3] and (vid, d.isoformat()) not in DATE_OK:
            warn.append(f"日付と曜日が合わない: {l}"); notes.append(f"情報源の曜日表記は「{m[3]}」")
        if not base: warn.append(f"主催名がない: {l}"); continue
        o = next((p for p in old if (p["venue"], p["date"]) == (vid, d.isoformat()) and unicodedata.normalize("NFKC", p["org"]).startswith(base)), None)
        out.append({"venue": vid, "date": d.isoformat(), "time": f"{m[4]}〜{m[5]}", "org": o["org"] if o else base, "fee": int(m[6].replace(",", "")), "note": "・".join(dict.fromkeys(notes))})
    return out, warn

def main():
    a = argparse.ArgumentParser(); a.add_argument("--fixtures"); a.add_argument("--today"); a.add_argument("--dry", action="store_true"); a = a.parse_args()
    today = date.fromisoformat(a.today) if a.today else datetime.now(timezone(timedelta(hours=9))).date()
    # 再試行の回：今日すでに情報源を読めていれば何もしない
    if os.getenv("RUN_KIND") == "retry" and json.loads((R / "config.json").read_text("utf-8")).get("updated") == today.isoformat():
        print("今日の更新は成功しているため、再試行は不要です"); return
    f = R / "parties.json"; venues = json.loads((R / "venues.json").read_text("utf-8"))
    old = [p for p in json.loads(f.read_text("utf-8")) if p["date"] >= today.isoformat()]
    new, failed = [p for p in old if p.get("src") == "manual"], False
    for page, url in URL.items():
        ids = {v["id"] for v in venues if v["page"] == page}
        prev = [p for p in old if p["venue"] in ids and p.get("src") != "manual"]
        try:
            if a.fixtures: b = (Path(a.fixtures) / url.rsplit("/", 1)[1]).read_bytes()
            else:
                import requests
                r = requests.get(url, timeout=30, headers={"User-Agent": "Mozilla/5.0 (compatible; OsakaDanceBot/1.0)"}); r.raise_for_status(); b = r.content
            got, warn = parse(b, page, venues, today, prev)
            for w in warn: print("要確認:", w)
            if len(got) < max(5, len(prev) * .5): raise RuntimeError(f"件数が少なすぎます（{len(got)}件、前回{len(prev)}件）")
            k = lambda p: (p["venue"], p["date"], p["org"])
            A, B = {k(p) for p in prev}, {k(p) for p in got}
            for x in sorted(B - A): print("追加:", *x)
            for x in sorted(A - B): print("削除:", *x)
            new += got
        except Exception as x:
            print(f"エラー: {url} {x}（前回の内容を残します）"); new += prev; failed = True
    new.sort(key=lambda p: (p["date"], p["time"], p["venue"]))
    if a.dry: print(len(new), "件"); return
    f.write_text("[\n" + ",\n".join(json.dumps(p, ensure_ascii=False) for p in new) + "\n]\n", "utf-8")
    if not failed:
        c = R / "config.json"; j = json.loads(c.read_text("utf-8")); j["updated"] = today.isoformat(); c.write_text(json.dumps(j, ensure_ascii=False, indent=1) + "\n", "utf-8")
    subprocess.run([sys.executable, str(R / "build.py")], check=True)
    if failed: (R / ".update_failed").write_text("1")
if __name__ == "__main__": main()
