# Subtitle Download Assistant

A semi-automated helper for downloading a season's Sinhala subtitles from baiscope.lk. You click the download buttons; it handles the rest.

Unofficial project, not affiliated with baiscope.lk.

## Features
- Opens each episode page in your default browser
- Shows live progress in the terminal and on a local status page
- Finds the zip in your download folder (including subfolders)
- Checks the zip, moves it into a season folder and writes a report
- Skips episodes you already have

## Requirements
- Python 3.8 or later (no extra packages)
- A web browser
- Windows for the `S` (skip) key

## Setup from scratch (PowerShell)
Check Python (install from python.org if missing, with **Add Python to PATH** ticked):
```
python --version
```
Get the project:
```
git clone https://github.com/SeneshGamage/SubtitleDownloader.git
cd SubtitleDownloader
```
Test one episode, then run the season:
```
python subhelper.py "Panchayat" 4 2
python subhelper.py "Panchayat" 4 1-8
```
Check the result:
```
dir subtitles\panchayat-s04
type subtitles\panchayat-s04\report.log
```
Find a zip that wasn't picked up:
```
Get-ChildItem $HOME -Recurse -Filter "*S04E02*.zip" -ErrorAction SilentlyContinue | Select-Object FullName
```

## Publishing to GitHub
First time, from the folder with `subhelper.py` and `README.md`, using an empty GitHub repo:
```
".venv/`nsubtitles/`n__pycache__/" | Out-File -Encoding ascii .gitignore
git init
git add subhelper.py README.md .gitignore
git commit -m "Add subtitle download assistant"
git branch -M main
git remote add origin https://github.com/SeneshGamage/SubtitleDownloader.git
git push -u origin main
```
Later updates:
```
git add subhelper.py README.md
git commit -m "Update helper and README"
git push
```

## Usage
```
python subhelper.py "<series>" <season> <episodes> [download_folder]
```

Examples:
```
python subhelper.py "Panchayat" 4 1-8
python subhelper.py "Panchayat" 4 2,5,7
python subhelper.py "Panchayat" 4 3 "D:\MyDownloads"
```

For each episode:
1. Click **Download Subtitles**.
2. Click the **.zip** button.
3. Click **Save** if your browser asks.

Press `S` to skip an episode or `Ctrl+C` to stop.

## Output
```
subtitles/
  panchayat-s04/
    Panchayat-S04E01.zip
    status.html
    report.log
```

## Troubleshooting
| Problem | Fix |
|---|---|
| Keeps waiting after download | Check where the file was saved and pass that folder as the last argument |
| Episode page not found | The series may use a different address on the site |
| `Download folder not found` | Pass the correct folder path |

## Limitations
- Not fully automatic: the site's bot protection is respected, not bypassed
- Works only with baiscope.lk page addresses
- Zip names must contain the series name and episode code, such as `S04E02`

## Credits
Subtitles belong to their translators and baiscope.lk. Don't redistribute them.
