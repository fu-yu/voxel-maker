#!/usr/bin/env python3
"""docs/public/ の本文だけの HTML から、単体で開ける guide.html と、SUB_PAGES のページ (minecraft.html など) を作る。

使い方: python3 tools/build_guide.py
"""
import datetime
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HEAD = """<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="description" content="ボクセル工房の使い方の説明です。文字・画像・風景をブロックの立体にする手順と、できること・できないことをまとめています。">
<link rel="canonical" href="https://fu-yu.github.io/voxel-maker/guide.html">
<link rel="icon" href="docs/public/images/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="docs/public/images/apple-touch-icon.png">
<meta property="og:type" content="website">
<meta property="og:site_name" content="ボクセル工房">
<meta property="og:locale" content="ja_JP">
<meta property="og:title" content="ボクセル工房のてびき — 使い方とできること">
<meta property="og:description" content="ボクセル工房の使い方の説明です。文字・画像・風景をブロックの立体にする手順と、できること・できないことをまとめています。">
<meta property="og:url" content="https://fu-yu.github.io/voxel-maker/guide.html">
<meta property="og:image" content="https://fu-yu.github.io/voxel-maker/docs/public/images/og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="ブロックを積んで作った、山と湖と木のある小さな風景。左に「ボクセル工房」の文字">
<meta name="twitter:card" content="summary_large_image">
<script async src="https://www.googletagmanager.com/gtag/js?id=G-95MYCKFBXJ"></script>
<script>
window.dataLayer = window.dataLayer || [];
function gtag(){dataLayer.push(arguments);}
gtag('js', new Date());
gtag('config', 'G-95MYCKFBXJ');
</script>
<style>body{margin:0}img{max-width:100%}[hidden]{display:none!important}</style>
"""
OPEN_APP = '<p class="open"><a href="./">ボクセル工房を開く</a></p>'
OPEN_CSS = ".open a{display:inline-block;font-weight:700;color:var(--bg);background:var(--fg);padding:8px 18px;text-decoration:none}.open a:focus-visible{outline:3px solid var(--orange);outline-offset:2px}"


BASE_URL = "https://fu-yu.github.io/voxel-maker/"
GUIDE_URL = BASE_URL + "guide.html"


def public_path(name: str) -> str:
    """ページの正式なアドレス (BASE_URL から先)。フォルダの入口の index.html は、フォルダ名で終わる形にそろえる。"""
    return name[: -len("index.html")] if name == "index.html" or name.endswith("/index.html") else name


GUIDE_DESC = "ボクセル工房の使い方の説明です。文字・画像・風景をブロックの立体にする手順と、できること・できないことをまとめています。"
GUIDE_TITLE = "ボクセル工房のてびき — 使い方とできること"
# 本文だけのページ: (ファイル名, 説明文, 共有したときの題)
SUB_PAGES = [
    ("minecraft.html", "ボクセル工房で作った立体を、マインクラフト (Java版) のワールドに置く手順です。保存したファイルを入れて、コマンドを1つ打ちます。", "マインクラフトに置く — ボクセル工房"),
    ("tried/index.html", "ボクセル工房で作った立体を、本物のマインクラフトに置いて確かめた記録です。うまくいったことも、見つけた問題も書いています。", "マインクラフトで試してみた — ボクセル工房"),
    ("tried/scene.html", "ボクセル工房で作った「山と湖・夏」の風景を、マインクラフトに置いて上から・横から・角から・夕方の見え方を確かめた記録です。", "1. 風景を置いてみた — ボクセル工房"),
    ("tried/text.html", "ボクセル工房で作った文字の立体を、マインクラフトに置いて向きと色の出方を確かめた記録です。", "2. 文字を置いてみた — ボクセル工房"),
    ("tried/slow.html", "ボクセル工房で作った大きな風景を、建てる係 (アレイ) つきで下の段から少しずつ置いた記録です。", "3. 少しずつ置いてみた — ボクセル工房"),
    ("tried/break.html", "ボクセル工房で置いた大きな風景を、壊す係つきで上の段から爆発させながら少しずつ消した記録です。", "4. 少しずつ壊してみた — ボクセル工房"),
    ("tried/autumn.html", "ボクセル工房で作った「山と湖・秋」の風景をマインクラフトに置き、石の山のように見えた秋の葉を、ポプラの葉に替えて葉らしく見せた記録です。", "5. 秋の風景を置いてみた — ボクセル工房"),
    ("tried/spring.html", "ボクセル工房で作った「春」の風景をマインクラフトに置き、サクラの枝を、ゲームのサクラと同じ階段の形に直した記録です。", "6. 春のサクラを置いてみた — ボクセル工房"),
    ("tried/trees.html", "ボクセル工房で作った風景の木を、オーク・シラカバ・トウヒ・ポプラなど、マインクラフトの木と同じ形と大きさにして置いた記録です。", "7. ゲームと同じ形の木を置いてみた — ボクセル工房"),
    ("tried/water.html", "ボクセル工房で作った風景の高い山のてっぺんに水を置き、マインクラフトで滝になって湖へ流れる様子や、くぼみにできた池を確かめた記録です。", "8. 山の上から水を流してみた — ボクセル工房"),
    ("tried/farm.html", "ボクセル工房とは別に、マインクラフトの中で組み立てた自動の畑と工房の記録です。水で収穫し、ふかし芋とパンを作り、銅のゴーレムが倉庫へ運びます。", "9. 自動畑と工房を作ってみた — ボクセル工房"),
]


# すべてのページの一覧。ここに足すと、どのページの「ページの一覧」にも出る: (ファイル名, 名前, ひとことの説明)
SITE_PAGES = [
    ("./", "ボクセル工房", "文字・画像・風景を、ブロックの立体にする道具です。"),
    ("guide.html", "てびき", "使い方と、できること・できないことの説明です。"),
    ("minecraft.html", "マインクラフトに置く", "作った立体を、マインクラフトのワールドに置く手順です。"),
    ("tried/", "マインクラフトで試してみた", "本物のマインクラフトに置いて確かめた、写真つきの記録です。"),
]
NAV_CSS = (
    ".sitenav{display:flex;flex-wrap:wrap;gap:8px;font-size:14px;margin:0}"
    ".sitenav a{padding:3px 10px;border:1px solid var(--line);background:var(--surface);color:var(--fg);text-decoration:none;font-weight:700}"
    ".sitenav a[aria-current]{background:var(--fg);border-color:var(--fg);color:var(--bg)}"
    ".sitenav a:focus-visible,.siteindex a:focus-visible{outline:3px solid var(--orange);outline-offset:2px}"
    ".siteindex ul{list-style:none;padding:0;gap:10px}"
    ".siteindex li{background:var(--surface);border:1px solid var(--line);padding:12px 16px;display:flex;flex-direction:column;gap:2px}"
    ".siteindex li a{font-weight:700}.siteindex li span{font-size:14px;color:var(--muted)}"
    ".siteindex .note{font-size:14px;color:var(--muted);margin:10px 0 0}"
)


def add_site_nav(body: str, current: str) -> str:
    """ページの上に短い一覧を、下に説明つきの一覧を入れる。current は今のページのファイル名。"""
    depth = current.count("/")
    prefix = "../" * depth
    here = public_path(current)
    active = "tried/" if here.startswith("tried/") else here
    link = lambda href: ("../" * depth if href == "./" else prefix + href) if depth else href
    top = '<nav class="sitenav" aria-label="ページの一覧">' + "".join(
        f'<a href="{link(href)}"' + (' aria-current="page"' if href == active else "") + f">{name}</a>" for href, name, _ in SITE_PAGES
    ) + "</nav>"
    items = "\n".join(f'    <li><a href="{link(href)}">{name}</a><span>{desc}</span></li>' for href, name, desc in SITE_PAGES if href != here)
    analytics_href = "#analytics" if current == "guide.html" else link("guide.html#analytics")
    notice = f'  <p class="note">このサイトではアクセス解析にGoogleアナリティクスとクッキーを使っています (<a href="{analytics_href}">くわしく</a>)。</p>\n'
    bottom = f'<section class="siteindex">\n  <h2>ページの一覧</h2>\n  <ul>\n{items}\n  </ul>\n{notice}</section>\n\n'
    for marker in ('<div class="page">\n', "<footer>", "</style>"):
        assert body.count(marker) == 1, marker
    body = body.replace('<div class="page">\n', '<div class="page">\n' + top + "\n", 1)
    body = body.replace("<footer>", bottom + "<footer>", 1)
    return body.replace("</style>", NAV_CSS + "\n</style>", 1)


def shared_style() -> str:
    """docs/public/index.html の <style> の中身 (説明ページ共通の見た目)。"""
    body = (ROOT / "docs/public/index.html").read_text(encoding="utf-8")
    return body[body.index("<style>") + len("<style>"):body.index("</style>")]


def build_guide() -> None:
    body = (ROOT / "docs/public/index.html").read_text(encoding="utf-8")
    body = body.replace('src="images/', 'src="docs/public/images/')
    body = body.replace("</style>", OPEN_CSS + "\n</style>", 1)
    marker = '<figure><img src="docs/public/images/cover.jpg"'
    assert marker in body, "表紙の画像が見つかりません"
    body = body.replace(marker, OPEN_APP + "\n  " + marker, 1)
    body = add_site_nav(body, "guide.html")
    style_end = body.index("</style>") + len("</style>")
    out = HEAD + body[:style_end] + "\n</head>\n<body>\n" + body[style_end:] + "</body>\n</html>\n"
    (ROOT / "guide.html").write_text(out, encoding="utf-8")
    print("guide.html を書き出しました")


def build_sub(name: str, desc: str, title: str) -> None:
    """docs/public/<name> (そのページだけの決まり + 本文) に、共通の見た目を足して、単体で開ける <name> を作る。"""
    for part in (GUIDE_URL, GUIDE_DESC, GUIDE_TITLE):
        assert part in HEAD, part
    depth = name.count("/")
    prefix = "../" * depth
    head = HEAD.replace(GUIDE_URL, BASE_URL + public_path(name)).replace(GUIDE_DESC, desc).replace(GUIDE_TITLE, title)
    # アイコンのファイルは、フォルダの中のページからはひとつ上をたどって指す
    head = head.replace('href="docs/public/images/', f'href="{prefix}docs/public/images/')
    body = (ROOT / "docs/public" / name).read_text(encoding="utf-8")
    body = body.replace("<style>", "<style>" + shared_style(), 1)
    if depth:
        body = body.replace('src="../images/', f'src="{prefix}docs/public/images/')
    else:
        body = body.replace('src="images/', 'src="docs/public/images/')
    # 公開ページの中では、同じ場所のページどうしを短いアドレスでつなぐ
    root_rel = prefix if depth else "./"
    body = body.replace('href="https://fu-yu.github.io/voxel-maker/"', f'href="{root_rel}"').replace('href="https://fu-yu.github.io/voxel-maker/', f'href="{prefix}')
    if depth:
        # 同じフォルダの入口は、正式なアドレスと同じく「フォルダ名/」で指す
        folder = name.split("/")[0] + "/"
        body = body.replace(f'href="{prefix}{folder}"', 'href="./"')
    body = add_site_nav(body, name)
    style_end = body.index("</style>") + len("</style>")
    out = head + body[:style_end] + "\n</head>\n<body>\n" + body[style_end:] + "</body>\n</html>\n"
    out_path = ROOT / name
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(out, encoding="utf-8")
    print(name + " を書き出しました")


DATES_FILE = ROOT / "docs/dev/sitemap-dates.json"


def updated_dates(files: list[str]) -> dict[str, str]:
    """ページごとの更新日 (YYYY-MM-DD)。中身が前と変わったページだけ、今日の日付にする。

    公開の自動処理は履歴を 1 つしか取らない (git log では日付がわからない) ので、
    中身の指紋と日付を docs/dev/sitemap-dates.json に残し、リポジトリに入れておく。
    初めて出てくるページは、手元の git の履歴から日付をとる (なければ今日)。
    """
    try:
        saved = json.loads(DATES_FILE.read_text(encoding="utf-8"))
    except FileNotFoundError:
        saved = {}
    today = datetime.date.today().isoformat()
    dates, changed = {}, False
    for f in files:
        digest = hashlib.sha256((ROOT / f).read_bytes()).hexdigest()[:16]
        old = saved.get(f)
        if old and old["hash"] == digest:
            dates[f] = old["date"]
            continue
        if old:
            date = today
        else:
            log = subprocess.run(["git", "log", "-1", "--format=%cs", "--", f], cwd=ROOT, capture_output=True, text=True)
            date = log.stdout.strip() or today
        saved[f] = {"hash": digest, "date": date}
        dates[f] = date
        changed = True
    if changed:
        DATES_FILE.write_text(json.dumps(saved, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return dates


def build_sitemap() -> None:
    """公開するすべてのページのアドレスと更新日を並べた sitemap.xml を作る。"""
    files = ["index.html", "guide.html", *(name for name, _, _ in SUB_PAGES)]
    dates = updated_dates(files)
    items = "\n".join(f"  <url><loc>{BASE_URL + public_path(f)}</loc><lastmod>{dates[f]}</lastmod></url>" for f in files)
    out = f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{items}\n</urlset>\n'
    (ROOT / "sitemap.xml").write_text(out, encoding="utf-8")
    print("sitemap.xml を書き出しました")


def main() -> None:
    build_guide()
    for page in SUB_PAGES:
        build_sub(*page)
    build_sitemap()


if __name__ == "__main__":
    main()
