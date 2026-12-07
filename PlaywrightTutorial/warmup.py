from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)  # headless=False so you can watch it
    page = browser.new_page()
    page.goto("https://quotes.toscrape.com/js/")
    page.wait_for_selector(".quote")  # wait for the JS to draw the quotes, never sleep()
    for q in page.locator(".quote").all():
        author = q.locator(".author").inner_text()
        text = q.locator(".text").inner_text()
        print(author, "-", text[:60])
    browser.close()