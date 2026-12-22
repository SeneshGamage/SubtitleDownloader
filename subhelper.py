"""Opens each episode page in your browser; you click download, this collects the zips.
Usage: python subhelper.py "Panchayat" 4 1-8
"""
import re, shutil, sys, time, webbrowser, zipfile
from pathlib import Path

series, season = sys.argv[1], int(sys.argv[2])
episodes = []
for part in sys.argv[3].split(","):
    a, _, b = part.partition("-")
    episodes += range(int(a), int(b or a) + 1)

slug = re.sub(r"[^a-z0-9]+", "-", series.lower().replace("'", "")).strip("-")
out = Path("subtitles") / f"{slug}-s{season:02}"
out.mkdir(parents=True, exist_ok=True)
downloads = Path.home() / "Downloads"

def find(folder, tag):
    return next((f for f in folder.glob("*.zip")
                 if tag.lower() in f.name.lower()
                 and slug in re.sub(r"[^a-z0-9]+", "-", f.name.lower())
                 and zipfile.is_zipfile(f)), None)

report = []
for ep in episodes:
    tag = f"S{season:02}E{ep:02}"
    got = find(out, tag)
    if not got:
        if not find(downloads, tag):
            webbrowser.open(f"https://www.baiscope.lk/tv/{slug}-s{season:02}-e{ep:02}-sinhala-subtitles")
            print(f"{tag}: download it in the browser (waiting up to 3 minutes)")
        for _ in range(180):
            if find(downloads, tag):
                got = Path(shutil.move(str(find(downloads, tag)), str(out)))
                break
            time.sleep(1)
    report.append(f"{tag}  {'OK' if got else 'MISSING'}")
    print(report[-1])

done = sum(line.endswith("OK") for line in report)
report.append(f"{done}/{len(episodes)} - {'COMPLETE' if done == len(episodes) else 'INCOMPLETE'}")
(out / "report.log").write_text("\n".join(report) + "\n", encoding="utf-8")
print(report[-1])
