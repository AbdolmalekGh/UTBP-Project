from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
source = (root / "report" / "report.html").as_uri()
target = root / "report" / "report.pdf"
with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    page.goto(source, wait_until="load")
    page.pdf(path=str(target), format="A4", print_background=True, prefer_css_page_size=True)
    browser.close()
print(f"Created {target}")
