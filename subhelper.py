"""Guided subtitle downloader: you click, it tracks every step.
Usage: python subhelper.py "Panchayat" 4 1-8 [download_folder]
While waiting: press S to skip an episode, Ctrl+C to stop.
"""
import re, shutil, sys, time, webbrowser, zipfile
from pathlib import Path
try:
    import msvcrt
except ImportError:
    msvcrt = None

series, season = sys.argv[1], int(sys.argv[2])
episodes = []
for part in sys.argv[3].split(","):
    a, _, b = part.partition("-")
    episodes += range(int(a), int(b or a) + 1)
downloads = Path(sys.argv[4]) if len(sys.argv) > 4 else Path.home() / "Downloads"

slug = re.sub(r"[^a-z0-9]+", "-", series.lower().replace("'", "")).strip("-")
out = Path("subtitles") / f"{slug}-s{season:02}"
out.mkdir(parents=True, exist_ok=True)
page = out / "status.html"
state = {f"S{season:02}E{e:02}": "Waiting in queue" for e in episodes}

def show(tag, message, finished=False):
    state[tag] = message
    print(f"[{time.strftime('%H:%M:%S')}] {tag}  {message}")
    rows = "".join(f"<tr><td>{t}</td><td>{m}</td></tr>" for t, m in state.items())
    refresh = "" if finished else '<meta http-equiv="refresh" content="2">'
    done = sum(m.startswith("Done") for m in state.values())
    page.write_text(
        f'<meta charset="utf-8">{refresh}<title>Subtitle progress</title>'
        '<body style="font:18px sans-serif;margin:40px">'
        f"<h2>{slug} season {season}: {done}/{len(state)} done</h2>"
        "<p>Steps: 1. Download Subtitles &rarr; 2. .zip button &rarr; 3. Save</p>"
        f'<table cellpadding="8" border="1">{rows}</table>', encoding="utf-8")

def matches(f, tag):
    name = re.sub(r"[^a-z0-9]+", "-", f.name.lower())
    return slug in name and tag.lower() in name

def find(folder, tag):
    return next((f for f in folder.rglob("*.zip")
                 if matches(f, tag) and zipfile.is_zipfile(f)), None)

def skipped():
    return bool(msvcrt and msvcrt.kbhit() and msvcrt.getwch().lower() == "s")

if not downloads.is_dir():
    sys.exit(f"Download folder not found: {downloads}")
print(f"Watching: {downloads} (and its subfolders)")
show(next(iter(state)), "Starting")
webbrowser.open(page.resolve().as_uri())

for tag in state:
    if find(out, tag):
        show(tag, "Done (already had it)")
        continue
    zip_file = find(downloads, tag)
    if not zip_file:
        show(tag, "Opening episode page")
        webbrowser.open(f"https://www.baiscope.lk/tv/{slug}-s{season:02}-e{tag[-2:]}-sinhala-subtitles")
        show(tag, "Your turn: click Download Subtitles, then the .zip button, then Save")
        start, partial, ticks = time.time(), False, 0
        while not (zip_file := find(downloads, tag)) and not skipped():
            if not partial and any(matches(f, tag) and f.suffix != ".zip" for f in downloads.rglob("*")):
                partial = True
                show(tag, "Download in progress")
            time.sleep(1)
            ticks += 1
            if ticks % 15 == 0:
                print(f"    still waiting ({int(time.time() - start)}s), press S to skip")
    if zip_file:
        show(tag, f"Found {zip_file.name}, moving")
        shutil.move(str(zip_file), str(out / zip_file.name))
        show(tag, "Done")
    else:
        show(tag, "Skipped")

done = sum(m.startswith("Done") for m in state.values())
summary = f"{done}/{len(state)} - {'COMPLETE' if done == len(state) else 'INCOMPLETE'}"
(out / "report.log").write_text("".join(f"{t}  {m}\n" for t, m in state.items()) + summary + "\n", encoding="utf-8")
show(tag, state[tag], finished=True)
print(summary)