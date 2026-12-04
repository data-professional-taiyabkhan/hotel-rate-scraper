import httpx
html = httpx.get("https://quotes.toscrape.com/js/").text
print('class="quote"' in html)