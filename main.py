import sys
from pathlib import Path

from playwright.sync_api import sync_playwright


def main(argv: list[str]):
    if len(argv) < 2 or not argv[1].startswith('https://online.fliphtml5.com/'):
        print('usage: main.py [url]')
        exit(1)
    url = argv[1]

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        page.goto(url)
        page.locator('//div[@class="book"]').first.wait_for()

        right_button = page.locator('//img[@alt="rightButton"]')

        max_pages = int(page.locator('//div[@class="title"]').last.text_content())

        save_dir = Path(f'download/{page.title()}')
        save_dir.mkdir(parents=True, exist_ok=True)

        for i in range(1, max_pages + 1):
            img = page.locator(f'//div[@id="page{i}"]/div[@class="side-content"]/div/img').first
            if img.count() == 0:
                right_button.click()
                img.wait_for()

            src = img.evaluate('el => el.src')
            response = page.request.get(src)

            print(f'saving pages... ({i}/{max_pages})')

            if response.ok:
                Path(save_dir / f'{i}.webp').write_bytes(response.body())

        browser.close()


if __name__ == '__main__':
    main(sys.argv)
