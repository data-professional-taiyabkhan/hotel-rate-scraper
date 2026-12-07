from playwright.sync_api import sync_playwright
from urllib.request import urlretrieve


pw = sync_playwright().start()

browser = pw.chromium.launch(
    headless=False,
    slow_mo=5000,
)

page = browser.new_page()
page.goto("http://arxiv.org/search")

page.get_by_placeholder("Search term...").fill(
    "sentiment analysis"
    )

page.get_by_role("button").get_by_text(
    "Search"
    ).click()

links = page.locator(
    "xpath=//a[contains(@href,'arxiv.org/pdf')]"
).all()


for link in links:
    url = link.get_attribute("href")
    urlretrieve(url, "PlaywrightTutorial/data/"+url[-5:] + ".pdf")
print(page.title())
page.screenshot(path="PlaywrightTutorial/example.png")
browser.close()