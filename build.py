# -*- coding: utf-8 -*-
"""
בונה את האתר הסטטי לתיקייה docs/.
הרצה: python3 build.py
כדי לשנות קישורי שותפים: ערכו את LINKS למטה והריצו שוב.
כדי להוסיף מאמר: הוסיפו קובץ לתיקיית articles/ (ראו דוגמאות) והריצו שוב.
"""
import os, re, json, html, datetime, glob

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "docs")  # GitHub Pages מגיש מתיקייה זו

# ===== הגדרות האתר: לשנות לפני העלאה =====
SITE = {
    "name": "AI בעברית",
    "tagline": "סקירות והשוואות של כלי בינה מלאכותית, בעברית ובגובה העיניים",
    "url": "https://shayko14-eng.github.io/ai-beivrit/",  # להחליף כשיהיה דומיין
    "owner": "צוות AI בעברית",
    "email": "",  # מייל ליצירת קשר (ריק = הודעה זמנית)
    "updated": datetime.date.today().isoformat(),
}

# ===== קישורי שותפים =====
# עד שתאושרו לתוכנית, הקישור מוביל לאתר הרשמי (האתר עובד גם בלי עמלה).
# אחרי האישור: מדביקים כאן את הקישור האישי שקיבלתם ומריצים build.py שוב.
LINKS = json.load(open(os.path.join(HERE, "links.json"), encoding="utf-8"))

# ===== תבנית =====
def page(title, description, body, path, article=False):
    canonical = SITE["url"].rstrip("/") + "/" + path.lstrip("/")
    depth = path.count("/")
    root = "../" * depth if depth > 0 else "./"
    disclosure = ""
    if article:
        disclosure = f'''<aside class="disclosure">גילוי נאות: חלק מהקישורים בעמוד הם קישורי שותפים. אם תרכשו דרכם, ייתכן שנקבל עמלה, בלי עלות נוספת עבורכם. <a href="{root}disclosure/">פרטים</a></aside>'''
    return f'''<!DOCTYPE html>
<html lang="he" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<link rel="canonical" href="{canonical}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(description)}">
<meta property="og:type" content="{'article' if article else 'website'}">
<meta property="og:locale" content="he_IL">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Heebo:wght@400;600;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{root}style.css">
</head>
<body>
<a class="skip" href="#main">דלג לתוכן</a>
<header class="top">
  <div class="wrap">
    <a class="logo" href="{root}">{SITE["name"]}</a>
    <nav aria-label="ניווט ראשי">
      <a href="{root}">ראשי</a>
      <a href="{root}#articles">מדריכים</a>
      <a href="{root}shop/">חנות המלצות</a>
      <a href="{root}about/">אודות</a>
    </nav>
  </div>
</header>
<main id="main" class="wrap">
{disclosure}
{body}
</main>
<footer class="bottom">
  <div class="wrap">
    <p>האתר מכיל קישורי שותפים. ההמלצות שלנו נכתבות באופן עצמאי.</p>
    <p>
      <a href="{root}disclosure/">גילוי נאות</a> ·
      <a href="{root}privacy/">מדיניות פרטיות</a> ·
      <a href="{root}terms/">תנאי שימוש</a> ·
      <a href="{root}accessibility/">הצהרת נגישות</a> ·
      <a href="{root}about/">אודות ויצירת קשר</a>
    </p>
    <p class="muted">© {datetime.date.today().year} {SITE["name"]}</p>
  </div>
</footer>
</body>
</html>
'''

def write(path, content):
    full = os.path.join(OUT, path)
    if path.endswith("/"):
        full = os.path.join(full, "index.html")
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)

def fill_links(text, root):
    # {{go:jasper|טקסט הכפתור}}  -> כפתור שותפים
    def btn(m):
        key, label = m.group(1), m.group(2)
        if key not in LINKS:
            raise SystemExit(f"קישור לא מוגדר ב-links.json: {key}")
        return f'<a class="cta" href="{root}go/{key}/" rel="sponsored nofollow" target="_blank">{label}</a>'
    text = re.sub(r"\{\{go:([a-z0-9_-]+)\|([^}]+)\}\}", btn, text)
    # [[go:jasper|טקסט]] -> קישור רגיל
    def lnk(m):
        return f'<a href="{root}go/{m.group(1)}/" rel="sponsored nofollow" target="_blank">{m.group(2)}</a>'
    return re.sub(r"\[\[go:([a-z0-9_-]+)\|([^\]]+)\]\]", lnk, text)

def load_articles():
    arts = []
    for fn in sorted(glob.glob(os.path.join(HERE, "articles", "*.html"))):
        raw = open(fn, encoding="utf-8").read()
        meta, body = raw.split("---", 2)[1:]
        m = {}
        for line in meta.strip().splitlines():
            k, v = line.split(":", 1)
            m[k.strip()] = v.strip()
        m["body"] = body
        arts.append(m)
    arts.sort(key=lambda a: int(a.get("order", 99)))
    return arts

def main():
    import shutil
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    shutil.copy(os.path.join(HERE, "style.css"), os.path.join(OUT, "style.css"))
    open(os.path.join(OUT, ".nojekyll"), "w").close()

    arts = load_articles()
    urls = [""]

    # מאמרים
    for a in arts:
        path = a["slug"] + "/"
        root = "../"
        body = f'''<article class="post">
<h1>{a["title"]}</h1>
<p class="meta">עודכן: {a.get("updated", SITE["updated"])}</p>
{fill_links(a["body"], root)}
</article>'''
        write(path, page(a["title"] + " | " + SITE["name"], a["description"], body, path, article=True))
        urls.append(path)

    # דף הבית
    cards = "\n".join(
        f'<a class="card" href="./{a["slug"]}/"><h3>{a["title"]}</h3><p>{a["description"]}</p><span>לקריאה ←</span></a>'
        for a in arts)
    home = f'''<section class="hero">
<h1>{SITE["tagline"]}</h1>
<p>אנחנו בודקים כלי AI ומסבירים בעברית פשוטה מה כל אחד עושה, למי הוא מתאים, וכמה זמן הוא באמת חוסך. בלי ז׳רגון ובלי הבטחות ריקות.</p>
</section>
<section id="articles">
<h2>מדריכים והשוואות</h2>
<div class="grid">
{cards}
</div>
</section>'''
    write("index.html", page(SITE["name"] + " | " + SITE["tagline"], SITE["tagline"], home, ""))

    # דפים משפטיים ודפי מידע
    for fn in sorted(glob.glob(os.path.join(HERE, "pages", "*.html"))):
        raw = open(fn, encoding="utf-8").read()
        meta, body = raw.split("---", 2)[1:]
        m = dict((l.split(":", 1)[0].strip(), l.split(":", 1)[1].strip()) for l in meta.strip().splitlines())
        if not SITE["email"]:
            body = body.replace('<a href="mailto:{{email}}">{{email}}</a>', "כתובת ליצירת קשר תתווסף בקרוב")
        for k, v in SITE.items():
            body = body.replace("{{" + k + "}}", v)
        path = m["slug"] + "/"
        write(path, page(m["title"] + " | " + SITE["name"], m["description"], f'<article class="post">{body}</article>', path))
        urls.append(path)

    # דפי הפניה לקישורי שותפים (/go/שם/)
    for key, url in LINKS.items():
        u = html.escape(url, quote=True)
        write(f"go/{key}/", f'''<!DOCTYPE html><html lang="he" dir="rtl"><head><meta charset="utf-8">
<meta name="robots" content="noindex,nofollow"><meta http-equiv="refresh" content="0; url={u}">
<title>מעבר לאתר...</title></head><body><p>מעבירים אתכם... <a href="{u}" rel="sponsored nofollow">לחצו כאן אם לא עברתם</a></p>
<script>location.replace({json.dumps(url)});</script></body></html>''')

    # sitemap + robots
    base = SITE["url"].rstrip("/") + "/"
    sm = "\n".join(f"  <url><loc>{base}{u}</loc><lastmod>{SITE['updated']}</lastmod></url>" for u in urls)
    write("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{sm}\n</urlset>\n')
    write("robots.txt", f"User-agent: *\nDisallow: /go/\nSitemap: {base}sitemap.xml\n")
    p404 = page("העמוד לא נמצא | " + SITE["name"], "העמוד לא נמצא", '<h1>העמוד לא נמצא</h1><p><a href="' + SITE["url"] + '">חזרה לדף הבית</a></p>', "")
    write("404.html", p404.replace('href="./', 'href="' + SITE["url"]))
    print(f"נבנו {len(urls)} עמודים ו-{len(LINKS)} קישורי שותפים בתיקייה docs/")

if __name__ == "__main__":
    main()
