"""Batch download subtitle zips from baiscope.lk.
Usage: python subdl.py "Panchayat" -s 4 -e 1-8   (or run with no arguments to be asked)
"""
import argparse, re, sys, time, zipfile
from datetime import datetime
from pathlib import Path
from playwright.sync_api import sync_playwright

def parse_episodes(text):
    eps = set()
    for part in text.replace(" ", "").split(","):
        a, _, b = part.partition("-")
        eps.update(range(int(a), int(b or a) + 1))
    return sorted(eps)

def button(page, pattern):
    loc = page.locator("a:visible, button:visible").filter(has_text=re.compile(pattern, re.I)).first
    loc.wait_for(timeout=30000)
    return loc

def download(page, url, out, tag):
    resp = page.goto(url, wait_until="domcontentloaded", timeout=60000)
    if resp.status >= 400:
        raise RuntimeError(f"episode page not found (HTTP {resp.status}): {url}")
    button(page, r"download\s+subtitles").click()
    final = button(page, r"download\s+.*\.zip")
    if tag.lower() not in final.inner_text().lower():
        raise RuntimeError(f"wrong file offered: {final.inner_text().strip()}")
    with page.expect_download(timeout=90000) as info:
        final.click()
    path = out / info.value.suggested_filename
    info.value.save_as(path)
    if not zipfile.is_zipfile(path):
        path.unlink()
        raise RuntimeError("downloaded file is not a valid zip")
    return path

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("series", nargs="?")
    ap.add_argument("-s", "--season", type=int)
    ap.add_argument("-e", "--episodes", help="e.g. 1-8 or 2,5,7")
    ap.add_argument("--site", default="https://www.baiscope.lk")
    ap.add_argument("--out", default="subtitles")
    ap.add_argument("--browser", default="msedge", help="msedge, chrome or chromium")
    ap.add_argument("--headless", action="store_true")
    a = ap.parse_args()
    series = a.series or input("Series name: ")
    season = a.season or int(input("Season number: "))
    episodes = parse_episodes(a.episodes or input("Episodes (e.g. 1-8): "))

    slug = re.sub(r"[^a-z0-9]+", "-", series.lower().replace("'", "")).strip("-")
    out = Path(a.out) / f"{slug}-s{season:02}"
    out.mkdir(parents=True, exist_ok=True)
    results = []

    with sync_playwright() as p:
        channel = None if a.browser == "chromium" else a.browser
        browser = p.chromium.launch(channel=channel, headless=a.headless)
        page = browser.new_context(accept_downloads=True).new_page()
        for ep in episodes:
            tag = f"S{season:02}E{ep:02}"
            url = f"{a.site.rstrip('/')}/tv/{slug}-s{season:02}-e{ep:02}-sinhala-subtitles"
            have = [f for f in out.glob("*.zip") if tag.lower() in f.name.lower()]
            if have:
                results.append((tag, "OK", f"already had {have[0].name}"))
                continue
            for attempt in (1, 2):
                try:
                    results.append((tag, "OK", download(page, url, out, tag).name))
                    break
                except Exception as err:
                    if attempt == 2:
                        results.append((tag, "FAILED", str(err).splitlines()[0]))
                    time.sleep(3)
            print(*results[-1])
            time.sleep(3)  # be gentle with the site
        browser.close()

    ok = sum(r[1] == "OK" for r in results)
    report = [f"{series} S{season:02} - {datetime.now():%Y-%m-%d %H:%M}"]
    report += [f"{t}  {s:6}  {d}" for t, s, d in results]
    report.append(f"{ok}/{len(results)} downloaded - {'COMPLETE' if ok == len(results) else 'INCOMPLETE'}")
    text = "\n".join(report)
    (out / "report.log").write_text(text + "\n", encoding="utf-8")
    print("\n" + text)
    sys.exit(0 if ok == len(results) else 1)

if __name__ == "__main__":
    main()
