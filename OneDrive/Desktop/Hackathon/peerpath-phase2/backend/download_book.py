"""Download NCERT Class 7 Science (Curiosity) from the official site into data/chapters."""
import time
import urllib.request

from app import config

config.CHAPTER_DIR.mkdir(parents=True, exist_ok=True)
failed = []
for number in range(1, 13):
    name = f"gecu1{number:02d}.pdf"
    target = config.CHAPTER_DIR / name
    if target.exists():
        print(name, "already there")
        continue
    request = urllib.request.Request(
        f"https://ncert.nic.in/textbook/pdf/{name}", headers={"User-Agent": "Mozilla/5.0"}
    )
    try:
        with urllib.request.urlopen(request, timeout=90) as reply:
            data = reply.read()
        if not data.startswith(b"%PDF"):
            raise ValueError("the site did not return a PDF")
        target.write_bytes(data)
        print(name, "downloaded")
    except Exception as error:
        failed.append(name)
        print(name, "FAILED:", error)
    time.sleep(1)

if failed:
    print("\nDownload these in your browser from https://ncert.nic.in/textbook.php and put them in data/chapters:", ", ".join(failed))
