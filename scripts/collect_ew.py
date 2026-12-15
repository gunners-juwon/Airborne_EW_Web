#!/usr/bin/env python3
"""공중 전자전 동향 자동 수집기 (키워드 분류, AI 요약 없음).

- 수집원: scripts/ew_feed_config.json 의 RSS 목록과 Google 뉴스 RSS 검색어
- 판정: 전자전 용어 + 공중체계 용어가 함께 있거나, 공중 전자전 고유 용어(EA-18G, EPAWSS 등)가 있으면 채택
- 분류: SOJ / EJ / 자체보호 / EMSO·공중 기타, 지역, 출처 구분(정부 발표·언론)
- 출력: site/data/ew-feed/feed.json (최근 keep_days일), site/data/ew-feed/YYYY-MM.json (월별 누적), status.json
- 표준 라이브러리만 사용. 결과는 모두 '미검증'이며 원문 확인 후 아카이브로 옮긴다.

사용: python3 scripts/collect_ew.py [--days 3] [--offline 샘플폴더]
"""
import argparse, time, email.utils, hashlib, html, json, os, re, sys, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = os.path.join(ROOT, "scripts", "ew_feed_config.json")
OUT = os.path.join(ROOT, "site", "data", "ew-feed")
KST = timezone(timedelta(hours=9))
UA = "Mozilla/5.0 (compatible; airborne-ew-feed/1.0; +https://gunners-juwon.github.io/Airborne_EW_Web/)"


def load(p, default):
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def save(p, obj):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
        f.write("\n")
    os.replace(tmp, p)


# ---------- 용어 일치 ----------
_cache = {}


def pat(term):
    t = term.strip()
    if t in _cache:
        return _cache[t]
    if re.search(r"[가-힣]", t):
        p = re.compile(re.escape(t))
    else:
        # 영문은 단어 경계 + 복수형 허용, 대소문자 무시 (약어 EW/SEAD 등은 대문자만)
        tail = r"(?:s|es)?(?![A-Za-z])" if t[-1].isalpha() else r"(?![A-Za-z])"
        flags = 0 if (t.isupper() and len(t) <= 5) else re.I
        p = re.compile(r"(?<![A-Za-z0-9])" + re.escape(t) + tail, flags)
    _cache[t] = p
    return p


def hits(text, terms):
    return [t for t in terms if pat(t).search(text)]


# ---------- 수집 ----------
def fetch(url, timeout=25):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/rss+xml, application/xml, text/xml, */*"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def gnews_url(q, lang, days):
    q = f"{q} when:{max(1, min(days, 30))}d"
    if lang == "ko":
        return "https://news.google.com/rss/search?" + urllib.parse.urlencode({"q": q, "hl": "ko", "gl": "KR", "ceid": "KR:ko"})
    return "https://news.google.com/rss/search?" + urllib.parse.urlencode({"q": q, "hl": "en-US", "gl": "US", "ceid": "US:en"})


def clean(s):
    s = html.unescape(re.sub(r"<[^>]+>", " ", s or ""))
    return re.sub(r"\s+", " ", s).strip()


def local(tag):
    return tag.rsplit("}", 1)[-1]


def parse_date(s):
    if not s:
        return None
    try:
        d = email.utils.parsedate_to_datetime(s)
    except (TypeError, ValueError):
        d = None
    if d is None:
        try:
            d = datetime.fromisoformat(s.strip().replace("Z", "+00:00"))
        except ValueError:
            return None
    if d.tzinfo is None:
        d = d.replace(tzinfo=timezone.utc)
    return d.astimezone(KST)


def parse_feed(raw):
    """RSS 2.0 / Atom 공용. [{title, link, date, desc, source}]"""
    root = ET.fromstring(raw)
    out = []
    for el in root.iter():
        if local(el.tag) not in ("item", "entry"):
            continue
        it = {"title": "", "link": "", "date": None, "desc": "", "source": ""}
        for c in el:
            n = local(c.tag)
            if n == "title":
                it["title"] = clean(c.text)
            elif n == "link":
                it["link"] = (c.text or c.get("href") or "").strip() or it["link"]
            elif n in ("pubDate", "published", "updated", "date") and not it["date"]:
                it["date"] = parse_date(c.text)
            elif n in ("description", "summary", "content") and not it["desc"]:
                it["desc"] = clean(c.text)[:600]
            elif n == "source":
                it["source"] = clean(c.text)
        if it["title"] and it["link"]:
            out.append(it)
    return out


# ---------- 판정·분류 ----------
def classify(cfg, title, desc):
    text = f"{title} {desc}"
    if hits(text, cfg["exclude_terms"]):
        return None
    strong = hits(text, cfg["strong_terms"])
    ew = hits(text, cfg["ew_terms"])
    air = hits(text, cfg["air_terms"])
    title_ew = hits(title, cfg["ew_terms"] + cfg["strong_terms"])
    if not (strong or (ew and air)):
        return None
    score = 3 * len(set(strong)) + len(set(ew)) + 0.5 * len(set(air)) + (2 if title_ew else 0)
    if score < 3:
        return None
    cats = [k for k, v in cfg["categories"].items() if hits(text, v["terms"])] or ["emso"]
    regs = [k for k, v in cfg["regions"].items() if hits(text, v["terms"])]
    keys = sorted(set(strong + ew))[:6]
    return {"score": round(score, 1), "cat": cats, "region": regs, "keys": keys}


def norm_title(t):
    t = re.sub(r"\s+-\s+[^-]{2,40}$", "", t)  # Google 뉴스 제목 끝 ' - 매체명' 제거
    return re.sub(r"[^0-9a-z가-힣]", "", t.lower())


def excerpt(desc, title):
    """제목을 되풀이하는 설명(Google 뉴스 등)은 버린다."""
    if not desc:
        return ""
    nd, nt = norm_title(desc), norm_title(title)
    if not nd or nd in nt or nt in nd or nd[:30] == nt[:30]:
        return ""
    return desc[:220]


def make_item(cfg, raw, src_name, kind, lang):
    r = classify(cfg, raw["title"], raw["desc"])
    if not r:
        return None
    title = raw["title"]
    src = src_name
    if raw.get("source"):  # Google 뉴스: 실제 매체명
        src = raw["source"]
        title = re.sub(r"\s+-\s+" + re.escape(raw["source"]) + r"$", "", title)
    host = urllib.parse.urlparse(raw["link"]).netloc
    gov_hosts = ("korea.kr", "af.mil", "navy.mil", "defense.gov", "army.mil", "gov.uk", "mod.go.jp", "dapa.go.kr", "mnd.go.kr", "defence.gov.au", "nato.int", "bundeswehr.de")
    if kind != "gov" and any(h in host for h in gov_hosts):
        kind = "gov"
    if kind != "gov" and re.search(r"(정책브리핑|국방부|방위사업청|합동참모본부|U\.S\. Air Force|Department of Defense|Ministry of Defen[cs]e)$", src):
        kind = "gov"
    d = raw["date"] or datetime.now(KST)
    nid = hashlib.sha1(norm_title(title).encode()).hexdigest()[:12]
    return {
        "id": nid, "date": d.strftime("%Y-%m-%d"), "time": d.strftime("%H:%M"),
        "title": title, "url": raw["link"], "src": src, "kind": kind, "lang": lang,
        "excerpt": excerpt(raw["desc"], title),
        **r,
    }


def collect(cfg, days, offline=None):
    status, items = [], []
    since = datetime.now(KST) - timedelta(days=days)
    jobs = [(s["id"], s["name"], s["url"], s["kind"], s["lang"]) for s in cfg["rss"]]
    jobs += [(f"gnews-{i:02d}", "Google 뉴스 검색", gnews_url(g["q"], g["lang"], days), g.get("kind", "media"), g["lang"]) for i, g in enumerate(cfg["gnews"])]
    for sid, name, url, kind, lang in jobs:
        st = {"id": sid, "name": name, "ok": False, "n": 0, "kept": 0}
        try:
            if offline:
                p = os.path.join(offline, sid + ".xml")
                if not os.path.exists(p):
                    continue
                raw = open(p, "rb").read()
            else:
                if sid.startswith("gnews-"):
                    time.sleep(2)  # 검색 RSS 연속 요청 제한(429) 완화
                raw = fetch(url)
                if b"<html" in raw[:300].lower() and sid.startswith("gnews-"):
                    raise ValueError("HTML 응답")
            feed = parse_feed(raw)
            st.update(ok=True, n=len(feed))
            for r in feed:
                if r["date"] and r["date"] < since:
                    continue
                it = make_item(cfg, r, name, kind, lang)
                if it:
                    items.append(it)
                    st["kept"] += 1
        except Exception as e:  # 수집원 하나가 실패해도 계속
            st["err"] = f"{type(e).__name__}: {str(e)[:120]}"
        status.append(st)
    return items, status


def _get_json(url, timeout=15):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def _tr_gtx(text):
    q = urllib.parse.urlencode({"client": "gtx", "sl": "en", "tl": "ko", "dt": "t", "q": text})
    d = _get_json("https://translate.googleapis.com/translate_a/single?" + q)
    return "".join(seg[0] for seg in (d[0] or []) if seg and seg[0])


def _tr_dict(text):
    q = urllib.parse.urlencode({"client": "dict-chrome-ex", "sl": "en", "tl": "ko", "q": text})
    d = _get_json("https://clients5.google.com/translate_a/t?" + q)
    x = d[0] if isinstance(d, list) else d
    return x[0] if isinstance(x, list) else x


def _tr_mymemory(text):
    q = urllib.parse.urlencode({"q": text, "langpair": "en|ko"})
    d = _get_json("https://api.mymemory.translated.net/get?" + q)
    if str(d.get("responseStatus")) != "200":
        raise RuntimeError(d.get("responseDetails", "mymemory error"))
    return d["responseData"]["translatedText"]


# 무료 번역 주소 — 앞의 것이 막히면(429 등) 다음 것으로 넘어감
ENGINES = [("google", _tr_gtx), ("google-dict", _tr_dict), ("mymemory", _tr_mymemory)]
TR_USED = {}


def translate_ko(text):
    """영문 제목 → 한글. 모든 주소가 실패하면 예외 — 화면에는 영문만 보임."""
    last = None
    while ENGINES:
        name, fn = ENGINES[0]
        try:
            out = html.unescape((fn(text) or "").strip())
            if out:
                TR_USED[name] = TR_USED.get(name, 0) + 1
                return out
            raise RuntimeError("empty")
        except Exception as e:
            last = e
            print(f"  번역 주소 전환: {name} 실패({type(e).__name__}: {str(e)[:60]})")
            ENGINES.pop(0)  # 이번 실행에서는 이 주소를 다시 쓰지 않음
    raise RuntimeError(f"모든 번역 주소 실패: {last}")


def add_ko(items, limit=150, pause=0.6):
    """한글 제목이 없는 영문 항목만 번역. 연속 3회 실패하면 이번 실행은 멈춤(다음 날 재시도)."""
    done = fail = 0
    for x in items:
        if done >= limit or fail >= 3:
            break
        if x.get("lang") != "en" or x.get("title_ko"):
            continue
        try:
            if not ENGINES:
                break
            ko = translate_ko(x["title"])
            fail = 0
            if ko and ko != x["title"]:
                x["title_ko"] = ko
                done += 1
        except Exception as e:  # 막히거나 형식이 바뀌어도 수집은 계속
            fail += 1
            print("  번역 실패:", type(e).__name__, str(e)[:80])
        time.sleep(pause)
    return done


def reclass(cfg, lst):
    """설정이 바뀌면 저장된 항목의 분류를 다시 매기고, 제외어에 걸리면 뺀다."""
    out = []
    for x in lst:
        text = f"{x['title']} {x.get('excerpt', '')}"
        if hits(text, cfg["exclude_terms"]):
            continue
        r = classify(cfg, x["title"], x.get("excerpt", ""))
        if r:
            x.update(cat=r["cat"], region=r["region"], keys=r["keys"])
        out.append(x)
    return out


TRANSLATE = True
TR_COUNT = [0]


def merge(cfg, new):
    os.makedirs(OUT, exist_ok=True)
    by_month = {f[:7]: [] for f in os.listdir(OUT) if re.match(r"\d{4}-\d{2}\.json$", f)}  # 기존 월도 재분류
    for it in new:
        by_month.setdefault(it["date"][:7], []).append(it)
    added = 0
    for m, lst in by_month.items():
        p = os.path.join(OUT, f"{m}.json")
        cur = load(p, {"month": m, "items": []})
        seen = {x["id"]: x for x in reclass(cfg, cur["items"])}
        for it in lst:
            if it["id"] in seen:
                old = seen[it["id"]]
                if it["kind"] == "gov" and old["kind"] != "gov":  # 정부 원문을 우선
                    seen[it["id"]] = dict(it, first=old.get("first", old["date"]))
                continue
            seen[it["id"]] = dict(it, first=datetime.now(KST).strftime("%Y-%m-%d"))
            added += 1
        cur["items"] = sorted(seen.values(), key=lambda x: (x["date"], x["time"]), reverse=True)
        if TRANSLATE:
            TR_COUNT[0] += add_ko(cur["items"], limit=max(0, 150 - TR_COUNT[0]))
        save(p, cur)
    # 최근 keep_days 묶음
    cut = (datetime.now(KST) - timedelta(days=cfg["keep_days"])).strftime("%Y-%m")
    months = sorted([f[:7] for f in os.listdir(OUT) if re.match(r"\d{4}-\d{2}\.json$", f)], reverse=True)
    allit = []
    for m in months:
        if m < cut:
            break
        allit += load(os.path.join(OUT, f"{m}.json"), {"items": []})["items"]
    allit = sorted(allit, key=lambda x: (x["date"], x["time"]), reverse=True)[: cfg["max_items"]]
    return allit, months, added


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=3)
    ap.add_argument("--offline", help="수집원 id.xml 샘플 폴더(시험용)")
    ap.add_argument("--no-translate", action="store_true", help="영문 제목 한글 번역 생략")
    a = ap.parse_args()
    global TRANSLATE
    TRANSLATE = not (a.no_translate or a.offline)
    cfg = load(CFG, None)
    if not cfg:
        sys.exit("설정 파일을 읽을 수 없음: " + CFG)
    new, status = collect(cfg, a.days, a.offline)
    # 같은 실행 안의 중복 제거(정부 발표 우선, 점수 높은 순)
    best = {}
    for it in sorted(new, key=lambda x: (x["kind"] != "gov", -x["score"])):
        best.setdefault(it["id"], it)
    items, months, added = merge(cfg, list(best.values()))
    now = datetime.now(KST)
    today = now.strftime("%Y-%m-%d")
    d7 = (now - timedelta(days=7)).strftime("%Y-%m-%d")
    d30 = (now - timedelta(days=30)).strftime("%Y-%m-%d")
    stats = {
        "total": len(items), "last7": sum(x["date"] >= d7 for x in items), "last30": sum(x["date"] >= d30 for x in items),
        "gov": sum(x["kind"] == "gov" for x in items),
        "cat": {k: sum(k in x["cat"] for x in items) for k in cfg["categories"]},
        "region": {k: sum(k in x["region"] for x in items) for k in cfg["regions"]},
    }
    feed = {
        "updated": now.strftime("%Y-%m-%d %H:%M KST"), "today": today, "added": added, "verified": False,
        "note": "키워드 자동 수집 결과(미검증). 원문 확인 후 아카이브에 반영.",
        "labels": {"cat": {k: v["label"] for k, v in cfg["categories"].items()}, "region": {k: v["label"] for k, v in cfg["regions"].items()}},
        "months": months, "stats": stats, "items": items,
    }
    save(os.path.join(OUT, "feed.json"), feed)
    save(os.path.join(OUT, "status.json"), {"updated": feed["updated"], "sources": status})
    ok = sum(s["ok"] for s in status)
    print(f"수집원 {ok}/{len(status)} 성공, 신규 {added}건, 게시 {len(items)}건, 제목 번역 {TR_COUNT[0]}건 {TR_USED}")
    for s in status:
        if not s["ok"]:
            print("  실패:", s["id"], s.get("err", ""))


if __name__ == "__main__":
    main()
