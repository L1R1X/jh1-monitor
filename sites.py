# -*- coding: utf-8 -*-
"""JH full catalog - все товары fishing-shop-jh.com"""
import re, time, urllib.request, html

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
JH_URL = "https://fishing-shop-jh.com"
JH_NAME = "JH"
_TAG_RE = re.compile(r"<[^>]+>")

_JH_LI_RE = re.compile(r'<li[^>]*productlist_list[^>]*>(.*?)</li>', re.S)
_JH_PID_RE = re.compile(r'\?pid=(\d+)')
_JH_NAME_RE = re.compile(r'class="item_name[^"]*">(.*?)</span>', re.S)
_JH_PRICE_RE = re.compile(r'class="item_price[^"]*">(.*?)</span>', re.S)
_JH_SOLD_RE = re.compile(r'(SOLD\s*OUT|売り切れ|完売)', re.I)

def _get(url, timeout=40):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*", "Accept-Language": "ja,en;q=0.8"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()

def _jh_cards(html, tag=""):
    items=[]
    for block in _JH_LI_RE.findall(html):
        m=_JH_PID_RE.search(block)
        if not m: continue
        pid=m.group(1)
        nm=_JH_NAME_RE.search(block)
        title=_TAG_RE.sub("", nm.group(1)) if nm else ""
        title=re.sub(r"\s+", " ", title).strip()
        if not title: continue
        pm=_JH_PRICE_RE.search(block)
        price=re.sub(r"\s+", " ", _TAG_RE.sub("", pm.group(1))).strip() if pm else ""
        sold=bool(_JH_SOLD_RE.search(block))
        items.append({"uid": f"jh{pid}", "name": title, "price": None if not price else price.replace("円"," ¥"), "link": f"{JH_URL}/?pid={pid}", "shop": JH_NAME, "extra": "распродано" if sold else "", "prefiltered": True, "tag": tag})
    return items

def fetch_jh():
    """Весь каталог JH - все товары по новизне (по 60 на страницу)"""
    items, seen = [], set()
    for page in range(1, 200):
        url = f"{JH_URL}/?mode=srh&sort=n"
        if page>1: url += f"&page={page}"
        raw=_get(url)
        try: html=raw.decode("euc_jisx0213")
        except: html=raw.decode("euc_jp", "replace")
        chunk=_jh_cards(html)
        if not chunk: break
        fresh=[c for c in chunk if c["uid"] not in seen]
        if not fresh: break
        seen.update(c["uid"] for c in fresh)
        items.extend(fresh)
        # GitHub Actions timeout 7m - не гоним весь 10к за раз, но 200 страниц ~ 30 сек
        if page % 20 == 0:
            time.sleep(1)
    return items

SOURCES = [("JH", fetch_jh)]
