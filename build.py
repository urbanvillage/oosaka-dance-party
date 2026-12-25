#!/usr/bin/env python3
"""jsonファイルの中身から全ページを作り直します。  使い方: python3 build.py
   python3 build.py --single 出力先.html  … 全ページを1ファイルにまとめたプレビュー版"""
import base64, json, re, sys, html
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import quote
R = Path(__file__).resolve().parent
J = lambda n: json.loads((R / n).read_text("utf-8"))
C, P, V, REG, ST = J("config.json"), J("parties.json"), J("venues.json"), J("regular.json"), J("studios.json")
today = datetime.now(timezone(timedelta(hours=9))).date().isoformat()
P = sorted((p for p in P if p["date"] >= today), key=lambda p: (p["date"], p["time"], p["venue"]))
HY = "https://urbanvillage.github.io/hyogo-dance-party.github.io/"  # 広告・掲載依頼の窓口は兵庫版と共通
LINE = "https://lin.ee/QPf4NZr"  # LINE公式アカウント（大阪版）。変更時は line-qr.png も差し替える
PROM = "https://urbanvillage.github.io/promenade/"  # 社交ダンスの靴・衣装・小物の選び方
COMP = "https://urbanvillage.github.io/hyogo-dance-party.github.io/competitions.html"  # 関西の社交ダンス競技会日程 2027年（兵庫版）
VM = {v["id"]: v for v in V}
AREA = {"city": "大阪市内", "hokusetsu": "北摂", "kawachi": "河内", "sakai": "堺・泉州"}
AREA_L = {"city": "大阪市内", "hokusetsu": "北摂（豊中・吹田・高槻等）", "kawachi": "河内（東大阪・枚方・八尾等）", "sakai": "堺・泉州（堺・岸和田等）"}
SRC = {"city": "https://tatsumi-n.private.coocan.jp/PartySch.htm", "pref": "https://tatsumi-n.private.coocan.jp/PartySch0.html"}
e = lambda s: html.escape(str(s or ""), quote=True)
D = date.fromisoformat
W = "月火水木金土日"
def wd(d):
    i = D(d).weekday(); return f'<span class="{"sun" if i == 6 else "sat" if i == 5 else ""}">{W[i]}</span>'
def md(d): x = D(d); return f"{x.month}/{x.day}（{wd(d)}）"
def jd(d): x = D(d); return f"{x.year}年{x.month}月{x.day}日"
ext = lambda u, t: f'<a href="{e(u)}" target="_blank" rel="noopener">{t}</a>'
gmap = lambda v: ext("https://www.google.com/maps/search/?api=1&query=" + quote(v["name"].split(" ")[0] + " " + v["city"]), "地図を見る")
tel = lambda n: f'<a href="tel:{e(n)}">{e(n)}</a>'
SPECIAL = ("新春", "クリスマス", "年忘れ", "お見合い", "周年", "記念")
def tags(p):
    o = f'<span class="tag">{AREA[VM[p["venue"]]["area"]]}</span>'
    for n in p["note"].split("・"):
        if n and not n.startswith("情報源"):
            o += f'<span class="tag {"pr" if n == "自由練習" else "sp"}">{e(n)}</span>'
    return o
def card(p):
    v = VM[p["venue"]]; x = D(p["date"])
    chk = "<br>※情報源の日付と曜日が食い違っています。必ず事前にご確認ください" if "情報源の曜日" in p["note"] else ""
    return f'''<article class="card" data-d="{p["date"]}" data-area="{v["area"]}"><div class="dt">{x.month}月<b>{x.day}</b>{wd(p["date"])}</div>
<div>{tags(p)}<h3>{e(p["org"])}</h3><p class="meta"><span>{p["time"]}</span><span><a href="venues.html#v-{v["id"]}">{e(v["name"])}</a>（{e(v["city"])}）</span>{chk}</p></div>
<div class="fee"><b>{p["fee"]:,}</b>円</div></article>'''
def fbtn(i, opts): return f'<div class="row" id="{i}">' + "".join(f'<button type="button" class="f" data-v="{k}" aria-pressed="{"true" if n == 0 else "false"}">{t}</button>' for n, (k, t) in enumerate(opts)) + "</div>"
areas = [("all", "すべて")] + list(AREA.items())
CAL = '<div class="calh"><button type="button" aria-label="前の月">‹</button><span></span><button type="button" aria-label="次の月">›</button></div>'
hero = lambda en, h, p, x="": f'<div class="hero"><div class="in"><p class="en">{en}</p><h1>{h}</h1><p>{p}</p>{x}</div></div>'
nv = len({p["venue"] for p in P})
sp = [p for p in P if any(k in p["note"] for k in SPECIAL) or "パーティー" in p["org"]][:6]
src_note = f'日程の情報源：乾さんのHP「ダンスパーティー情報」{ext(SRC["city"], "大阪市内版")}・{ext(SRC["pref"], "大阪府版")}'

index = hero("Osaka Social Dance Party Information", "大阪府内の社交ダンス<br>パーティー情報", "大阪市内・北摂・河内・堺泉州で開かれる社交ダンスパーティーの日程をまとめています。日付、地域、会場から探せます。",
 f'<div class="cta"><a class="btn" href="#party-list">パーティーを探す</a><a class="btn line" href="submit.html">掲載を申請する</a></div><p class="up">最終更新：{jd(C["updated"])}　{nv}会場・{len(P)}件を掲載</p>') + f'''
{'<div class="pick"><div class="in"><b>特別パーティー</b>' + "".join(f'<a data-d="{p["date"]}" href="venues.html#v-{p["venue"]}">{D(p["date"]).month}/{D(p["date"]).day} {e(p["org"])} {e(p["note"].split("・")[0] if not p["note"].startswith("前売") else "")}</a>' for p in sp) + "</div></div>" if sp else ""}
<div class="wrap two"><main><section id="party-list"><h2>パーティー一覧</h2><div class="filters">{fbtn("f-area", areas)}{fbtn("f-day", [("all", "全曜日"), ("off", "土日祝"), ("week", "平日")])}
<div class="row"><input class="q" id="q" type="search" placeholder="会場・主催・区や市の名前で検索" aria-label="検索"><button type="button" class="f" id="clear" hidden>日付の指定を解除</button><span class="count" id="count" aria-live="polite">{len(P)}件</span></div></div>
<div class="cards" id="list">{"".join(map(card, P))}</div><p class="empty" id="none" hidden>条件に合うパーティーがありません。地域や曜日を変えてお試しください。</p>
<div class="center"><button type="button" class="btn white" id="more" hidden>さらに30件を表示</button></div></section>
<section><h2>定期開催のパーティー</h2><div class="grid">{"".join(f'<div class="box"><span class="tag">{AREA[r["area"]]}</span><h3>{e(r["name"])}</h3><p>{e(r["when"])}　{e(r["time"])}<br>{e(r["place"])}<br>会費：{e(r["fee"])}{"<br>" + e(r["note"]) if r["note"] else ""}</p><a href="{e(r["link"])}"{"" if r["link"].startswith("venues") else ' target="_blank" rel="noopener"'}>{"日程を見る" if r["link"].startswith("venues") else "公式ページを見る"}</a></div>' for r in REG)}</div></section></main>
<aside class="side"><div class="box" id="mini"><h2>日付から探す</h2>{CAL}<div class="cal"></div></div>
<div class="box"><h2>地域から探す</h2><div class="areas">{"".join(f'<button type="button" data-v="{k}">{t}<span></span></button>' for k, t in AREA_L.items())}</div></div>
<div class="box note"><h2>お出かけ前に</h2><p>日程や会費は変わることがあります。会員限定の会もあるため、参加できるかを主催者や会場にご確認ください。</p></div>
<div class="box center line"><h2>LINE友だち追加</h2><p>新着パーティー情報を<br>LINEでお届けします</p><img src="line-qr.png" width="150" height="150" alt="LINE友だち追加のQRコード"><a class="btn lineb" href="{LINE}" target="_blank" rel="noopener">友だち追加</a></div>
<a class="adc" href="{HY}business.html" target="_blank" rel="noopener"><span class="adh"><i>Your Dance Studio</i><small>広告枠</small></span><b>この場所に、<br>あなたの教室を掲載しませんか？</b><span>パーティーを探しに、ダンス好きの方が訪れるページです。カードの作成は無料です。</span><span class="ck">月額 <strong>3,300円</strong>（税込）</span><span class="ck">契約期間の縛りなし</span><em class="btn">掲載について詳しく見る →</em></a>
<div class="box hp"><div class="hph"><i>Website Request</i><h2>ホームページ作成<br>・リンク掲載依頼</h2></div><p>ダンス教室・スタジオ・ショップ向けに、ホームページ作成とリンク掲載を受け付けています。</p><a class="k" href="{HY}business.html" target="_blank" rel="noopener">掲載について詳しく見る →</a><a class="g" href="{HY}request.html" target="_blank" rel="noopener">HP作成を依頼する →</a><a href="{HY}request.html" target="_blank" rel="noopener">リンク掲載を依頼する →</a></div>
<a class="pm" href="{PROM}" target="_blank" rel="noopener"><img src="promenade.jpg" width="640" height="336" alt="PROMENADE（プロムナード） 社交ダンスの靴・衣装・小物の選び方"><span>種目と場面を選ぶだけで、必要な靴・衣装・小物のリストが作れます。</span><b>PROMENADEを見る →</b></a>
<div class="box dark center"><p>パーティーを開催しますか？<br>無料で掲載申請できます</p><a class="btn" href="submit.html">＋ 掲載を申請する</a></div></aside></div>'''

calendar = hero("Dance Party Calendar", "開催カレンダー", "日付を選ぶと、その日に大阪府内で開かれるパーティーを表示します。") + f'''<div class="wrap">{fbtn("c-area", areas)}<div class="box" id="bigcal" style="margin-top:14px">{CAL}<div class="cal big"></div></div>
<section><h2 id="dayh" aria-live="polite"></h2><div class="cards" id="day">{"".join(map(card, P))}</div></section></div>'''

def venue(v):
    ps = [p for p in P if p["venue"] == v["id"]]
    t = f'<span>TEL：{tel(v["tel"])}（会場）</span>' if v["tel"] else ""
    c = f'<span>主催者連絡先：{e(v["contact"])}</span>' if v.get("contact") else ""
    u = ext(v["url"], "会場・関連ページ") if v.get("url") else ""
    rows = "".join(f'<tr data-d="{p["date"]}"><td>{md(p["date"])}</td><td>{p["time"]}</td><td>{e(p["org"])}{f"<small>{e(p['note'])}</small>" if p["note"] else ""}</td><td>{p["fee"]:,}円</td></tr>' for p in ps)
    body = f'<div class="months row" style="margin-bottom:8px"></div><table><thead><tr><th>開催日</th><th>時間</th><th>主催・名称</th><th>会費</th></tr></thead><tbody>{rows}</tbody></table>' if ps else "<p>現在掲載中の日程はありません。</p>"
    return f'<section class="venue" id="v-{v["id"]}" style="margin-top:0"><span class="tag">{AREA[v["area"]]}</span><h2>{e(v["name"])}</h2><p class="vm"><span>{e(v["city"])}</span>{t}{c}<span><b class="n">{len(ps)}</b>件</span>{gmap(v)}{u}</p>{body}</section>'
vs = sorted(V, key=lambda v: (not any(p["venue"] == v["id"] for p in P), list(AREA).index(v["area"])))
venues = hero("Schedule by Venue", "会場別パーティー一覧", f"大阪府内{nv}会場・{len(P)}件の日程を会場ごとにまとめました。") + f'''<div class="wrap"><div class="toc">{"".join(f'<a href="venues.html#v-{v["id"]}"><span>{e(v["name"].split(" ")[0])}</span><small></small></a>' for v in vs)}</div>
<div class="box note" style="margin-bottom:24px"><p>電話番号に「会場」とあるものは施設の番号です。パーティーの内容は施設では分からない場合があります。</p><p>{src_note}</p></div>{"".join(map(venue, vs))}</div>'''

KIND = {"教室": "ダンス教室", "サークル": "サークル・団体", "ホール": "ダンスホール・練習場"}
AREA_S = {"city": ("Osaka City", "北区・福島区・中央区・浪速区・阿倍野区"), "hokusetsu": ("Hokusetsu", "豊中・茨木・高槻"), "kawachi": ("Kawachi", "東大阪・八尾・枚方・寝屋川"), "sakai": ("Sakai / Senshu", "堺・岸和田・熊取")}
def studio(s):
    n, k, a, ad, t, u, m, ok = s
    return f'''<tr data-area="{a}" data-kind="{k}"><td><b>{e(n)}</b> <span class="kd">{KIND[k]}</span>{"" if ok else "<small>（情報未確認）</small>"}</td><td>{e(ad)}{f"<small>{e(m)}</small>" if m else ""}</td><td>{tel(t) if t else ""}{ext(u, "ホームページ" if ok else "紹介ページ")}</td></tr>'''
SLOT = f'<a class="ad" href="{HY}business.html" target="_blank" rel="noopener"><i>Advertising Space</i><b>掲載教室 広告枠</b><span>あなたの教室・スタジオを<br>この枠でご紹介しませんか？</span><em>広告掲載のお問い合わせ →</em></a>'
ADS = {"city": 3}  # エリアごとの広告募集枠の数
def sgroup(a):
    rows = sorted((s for s in ST if s[2] == a), key=lambda s: not s[7])
    return f'''<section class="sg"><div class="sgh"><h2>{AREA[a]} <i>{AREA_S[a][0]}</i></h2><span>{AREA_S[a][1]}</span></div>{f"""<div class="ads">{SLOT * ADS[a]}</div>""" if a in ADS else ""}<table class="sl"><thead><tr><th>名称</th><th>所在地</th><th>連絡先</th></tr></thead><tbody>{"".join(map(studio, rows))}</tbody></table></section>'''
ns = lambda i, k: sum(s[i] == k for s in ST)
studios = hero("Studios and Circles", "大阪府の教室・サークル", "社交ダンスを習える教室、サークル、練習に使えるダンスホールをエリア別にまとめました。") + f'''<div class="wrap">
<div class="box note"><h3>ご利用にあたって</h3><ul><li>公式サイトや紹介サイトなど、ウェブ上の公開情報をもとに作成しています（2026年12月時点）。内容、料金、所在地は変わっている場合があります。</li><li>「（情報未確認）」と記した掲載先は、最新の活動状況を確認できていません。リンク先や電話で事前にご確認ください。</li><li>サークルには、見学や入会の前に問い合わせが必要なものがあります。</li></ul></div>
<div class="sf"><div class="row"><span class="fl">エリア</span>{fbtn("s-area", [("all", f"すべて {len(ST)}")] + [(k, f"{t} {ns(2, k)}") for k, t in AREA.items()])}</div><div class="row"><span class="fl">種類</span>{fbtn("s-kind", [("all", "すべて")] + list(KIND.items()))}</div><div class="row"><input class="q" id="s-q" type="search" placeholder="名称・市区町村・住所で検索（例：梅田、堺市）" aria-label="教室・サークルを検索"><span class="count" id="s-count" aria-live="polite">{len(ST)}件</span></div></div>
<div id="studios">{"".join(map(sgroup, AREA))}</div><p class="empty" id="s-none" hidden>条件に合う教室・サークルがありません。</p>
<div class="grid gap" style="grid-template-columns:repeat(auto-fit,minmax(min(100%,310px),1fr))"><div class="box dark"><h2>教室・サークルの掲載を受け付けています</h2><p>このページへの掲載、修正、削除のご依頼は無料です。レッスン日や体験の有無、連絡先などをお知らせください。</p><a class="btn" href="{HY}request.html" target="_blank" rel="noopener">掲載・修正を依頼する →</a></div><div class="box"><h2>サークルの主催者の皆さまへ</h2><p>連絡先が載っていないため、参加したい方がお問い合わせできないサークルがあります。お手数ですが、情報登録掲載ページから連絡先をお知らせください。</p><p><a class="btn" href="submit.html">情報登録掲載ページへ →</a></p></div></div></div>'''

beginner = hero("Beginner's Guide", "はじめての社交ダンスパーティー", "初めて参加する方に向けて、会の選び方、当日の流れ、マナーをまとめました。") + '''<div class="wrap">
<section><h2>最初の一回は、昼の定期パーティーが行きやすい</h2><p>大阪では、区民センターやスポーツセンターで昼に開かれる会が中心です。掲載中の会費は500円から1,200円ほどが多く、服装も普段着に近い会がほとんどです。ワルツ、ブルース、ジルバ、ルンバの基本を習ってから行くと、踊れる曲が増えます。まだ習っていない方は<a href="studios.html">教室・サークル</a>からどうぞ。</p></section>
<section><h2>参加前に主催者へ聞くこと</h2><div class="box"><ul><li>会員でなくても参加できるか</li><li>予約や前売券が必要か</li><li>初心者でも楽しめるか、ミキシングの時間があるか</li><li>床を傷めないための靴の決まり（ヒールカバーなど）があるか</li><li>日時と会費に変更がないか</li></ul></div></section>
<section><h2>当日の流れ</h2><div class="box"><ol class="steps"><li>受付で会費を払います。小銭を用意しておくとスムーズです。</li><li>更衣室などでダンスシューズに履き替えます。</li><li>曲に合わせて自由に踊ります。相手は曲ごとに替わるのが一般的です。</li><li>ミキシングでは、順番に相手を替えながら全員で踊ります。一人で来た方も踊りやすい時間です。</li><li>途中の入退場は自由な会が多いので、疲れたら無理せず休みましょう。</li></ol></div></section>
<section><h2>気持ちよく踊るためのマナー</h2><div class="box"><ul><li>誘うときは「一曲お願いします」、終わったら「ありがとうございました」とひと言添えます。</li><li>断られても気にせず、別の方を誘いましょう。断る側は「少し休みます」とやわらかく伝えます。</li><li>ワルツやタンゴなど移動する種目は、フロアを反時計回りに進みます。</li><li>パーティー中に相手へ指導するのは控えましょう。</li><li>汗拭きや替えのシャツを用意し、香水は控えめにします。</li></ul></div></section>
<section><h2>服装と靴</h2><div class="box"><p>女性は動きやすいスカートやワンピース、男性は襟付きシャツにスラックスが無難です。靴は裏が革やスエードのダンスシューズが踊りやすく、ゴム底は滑りにくいためひざに負担がかかります。</p></div></section>
<section><h2>一覧でよく見る言葉</h2><div class="box"><dl><dt>ミキシング</dt><dd>参加者が順番に相手を替えて踊る時間。「ふれあい」と呼ぶ会もあります。</dd><dt>自由練習</dt><dd>パーティーではなく、フロアを使って各自で練習する時間です。</dd><dt>前売</dt><dd>事前に券を買うと安くなる、または前売券だけで入場する会です。</dd><dt>要予約</dt><dd>当日いきなり行っても入れないことがあります。先に主催者へ連絡しましょう。</dd></dl></div></section></div>'''

mail = f'<a href="mailto:{e(C["contact_email"])}">{e(C["contact_email"])}</a>'
about = hero("About This Site", "このサイトについて", "大阪府内の社交ダンスパーティーを、日付や地域からまとめて探せる情報サイトです。") + f'''<div class="wrap"><section><h2>掲載している情報</h2><div class="box"><p>大阪府内で開かれる社交ダンスのパーティーと練習会、教室・サークルを載せています。競技会は{ext(COMP, "関西の社交ダンス競技会日程 2027年")}（兵庫ダンスパーティー情報）をご覧ください。閲覧も掲載も無料です。</p><p>{src_note}。教室は、各ページに記載した公開情報をもとにしています。</p></div></section>
<section><h2>正確さについて</h2><div class="box"><p>日程、会費、会場は予告なく変わることがあります。当サイトは内容の正確さを保証できませんので、参加前に主催者や会場へご確認ください。掲載情報の利用によって生じた損害について、当サイトは責任を負いません。</p></div></section>
<section><h2>個人情報</h2><div class="box"><p>掲載申請でお知らせいただいた申請者の連絡先は、掲載の確認にのみ使い、公開しません。公開するのは「公開用の問い合わせ先」だけです。</p></div></section>
<section id="contact"><h2>お問い合わせ</h2><div class="box"><p>掲載内容の修正・削除のご依頼、掲載申請のご相談、その他のお問い合わせは、メールでご連絡ください。通常3営業日以内（土日祝を除く）にお返事します。</p><p><b>メールアドレス</b><br>{mail}</p><p><b>パーティーの掲載申請</b><br><a href="submit.html">掲載申請ページへ</a></p></div></section></div>'''
submit = hero("Party Submission", "パーティー掲載申請", "大阪府内で開かれる社交ダンスパーティーを募集しています。掲載は無料です。審査のうえ、3営業日以内にご連絡します。") + f'''<div class="wrap two"><main>
<div class="box center" style="margin-top:0;padding:36px 20px"><h2>パーティー情報の入力フォーム</h2><p>下のボタンからGoogleフォームを開き、入力後に「送信」を押してください。</p><p style="margin:20px 0"><a class="btn" href="{e(C["form_url"])}" target="_blank" rel="noopener">掲載申請フォームを開く</a></p><p class="meta">新しいタブで開きます。</p></div>
<section><h2>掲載までの流れ</h2><div class="box"><ol class="steps"><li>フォームにパーティー情報を入力して送信します。</li><li>管理者が3営業日以内に内容を確認します。不備があればメールでご連絡します。</li><li>承認後にサイトへ掲載し、完了をメールでお知らせします。</li></ol></div></section>
<section><h2>よくある質問</h2><div class="box"><dl><dt style="margin-top:0">掲載は有料ですか</dt><dd>無料です。</dd><dt>定期開催のパーティーも申請できますか</dt><dd>はい。毎月・毎週などの定期開催であることを、フォームに書き添えてください。</dd><dt>掲載内容を変更・削除したいときは</dt><dd>下記のメールアドレスへご連絡ください。</dd></dl></div></section></main>
<aside class="side"><div class="box"><h2>掲載基準</h2><ul><li>大阪府内で開かれる社交ダンスパーティーであること</li><li>会場、日時、連絡先がはっきりしていること</li><li>内容が正確であること</li><li>開催日が申請日より後であること</li></ul><p class="meta" style="margin-top:8px">内容によっては掲載をお断りする場合があります。</p></div>
<div class="box"><h2>お問い合わせ</h2><p>フォームが開かないときや、ご不明な点はこちらへ。</p><p style="overflow-wrap:anywhere">{mail}</p></div></aside></div>'''

PG = [("index", "パーティー一覧", index, "大阪府内の社交ダンスパーティー日程一覧。大阪市内・北摂・河内・堺泉州の開催日、時間、会場、会費を地域や日付から探せます。"),
 ("calendar", "カレンダー", calendar, "大阪府内の社交ダンスパーティーを月間カレンダーで確認できます。"),
 ("venues", "会場別一覧", venues, "北区民センター、吹田勤労会館など、大阪府内の会場別に社交ダンスパーティーの日程をまとめています。"),
 ("studios", "教室・サークル", studios, "大阪府の社交ダンス教室、サークル、ダンスホールをエリア別に紹介しています。"),
 ("beginner", "はじめての方へ", beginner, "社交ダンスパーティーに初めて参加する方のためのガイドです。"),
 ("submit", "掲載申請", submit, "大阪府内の社交ダンスパーティーの掲載申請ページです。"),
 ("about", "このサイトについて", about, "大阪ダンスパーティー情報の運営方針と免責事項です。")]
FONT = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,600;1,500&family=Noto+Sans+JP:wght@400;500;700&family=Noto+Serif+JP:wght@600;700&display=swap">'
def top(cur): return '<header class="top"><div class="in"><a class="logo" href="index.html">大阪<em>Dance</em>Party</a><nav aria-label="メインメニュー">' + "".join(f'<a href="{s}.html"{" class=on aria-current=page" if s == cur else ""}>{t}</a>' for s, t, *_ in PG[:3]) + ext(COMP, "競技会") + "".join(f'<a href="{s}.html"{" class=on aria-current=page" if s == cur else ""}>{t}</a>' for s, t, *_ in PG[3:6]) + "</nav></div></header>"
FOOT = '<footer><div class="in"><span class="logo">大阪<em>Dance</em>Party</span><nav aria-label="フッター">' + "".join(f'<a href="{s}.html">{t}</a>' for s, t, *_ in PG) + ext(COMP, "関西の社交ダンス競技会日程 2027年") + ext("https://urbanvillage.github.io/hyogo-dance-party.github.io/index.html", "兵庫県のパーティー情報") + ext(PROM, "PROMENADE（靴・衣装・小物の選び方）") + f'</nav><p>© 2026 {e(C["site_name"])}</p></div></footer>'
def head(t, d, s=""): return f'<!DOCTYPE html>\n<html lang="ja"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{t}</title><meta name="description" content="{d}">{s}{FONT}'
def main():
    if "--single" in sys.argv:
        t = head(C["site_name"], PG[0][3], '<meta name="claude:search" content="大阪府内の社交ダンスパーティー日程を探せる情報サイト。地域・曜日・日付・会場名で絞り込み、カレンダー、会場別一覧、教室・サークル、初心者ガイド、掲載申請のページがある。黒と金の落ち着いた配色。">')
        t += "<style>" + (R / "style.css").read_text("utf-8") + "</style></head><body>" + top("index") + "".join(f'<div data-page="{s}"{"" if s == "index" else " hidden"}>{b}</div>' for s, _, b, _ in PG) + FOOT
        t = t.replace('src="line-qr.png"', 'src="data:image/png;base64,' + base64.b64encode((R / "line-qr.png").read_bytes()).decode() + '"')
        t = t.replace('src="promenade.jpg"', 'src="data:image/jpeg;base64,' + base64.b64encode((R / "promenade.jpg").read_bytes()).decode() + '"')
        t = re.sub(r'href="(\w+)\.html#([\w-]+)"', r'href="#\2"', t); t = re.sub(r'href="(\w+)\.html"', r'href="#\1"', t)
        t += "<script>" + (R / "app.js").read_text("utf-8") + '''</script><script>{const go=()=>{const h=decodeURIComponent(location.hash.slice(1))||'index',ps=[...document.querySelectorAll('[data-page]')];let pg=ps.find(p=>p.dataset.page===h),el=null;if(!pg){el=document.getElementById(h);pg=el&&el.closest('[data-page]')}if(!pg)pg=ps[0];ps.forEach(p=>p.hidden=p!==pg);document.querySelectorAll('.top nav a').forEach(a=>a.classList.toggle('on',a.getAttribute('href')==='#'+pg.dataset.page));el?el.scrollIntoView({behavior:'instant'}):scrollTo({top:0,behavior:'instant'})};addEventListener('hashchange',go);if(location.hash)go()}</script></body></html>'''
        Path(sys.argv[sys.argv.index("--single") + 1]).write_text(t, "utf-8"); return
    for s, t, b, d in PG:
        title = f'{C["site_name"]} | 大阪府の社交ダンスパーティー日程' if s == "index" else f'{t} | {C["site_name"]}'
        can = f'<link rel="canonical" href="{e(C["site_url"].rstrip("/"))}/{s}.html">' if C["site_url"] else ""
        (R / f"{s}.html").write_text(head(title, d, can) + '<link rel="stylesheet" href="style.css"></head><body>' + top(s) + b + FOOT + '<script src="app.js"></script></body></html>\n', "utf-8")
    print(f"{len(PG)}ページを作成（{nv}会場・{len(P)}件）")
if __name__ == "__main__": main()
