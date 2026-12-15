import asyncio
import logging
import random
import duckdb
import pytest
from openpyxl import Workbook
from patchright.async_api import async_playwright
@pytest.fixture(scope="session")
def duck_db():
    con = duckdb.connect("wb.duckdb")
    con.execute("""
        CREATE TABLE IF NOT EXISTS wb_products (
            name VARCHAR,
            price INTEGER,
            rating fLOAT
        )
    """)
    yield con
    con.close()
async def work(browser, query: str, duck_db, x: list):
    width = random.randint(1360, 1920)
    height = random.randint(768, 1080)
    context = await browser.new_context(
        viewport={"width": width, "height": height},
        device_scale_factor=1,
        is_mobile=False,
        has_touch=False,
        locale="ru-RU",
        timezone_id="Europe/Moscow",
        permissions=["geolocation"],
        geolocation={
            "latitude": 55.7558 + random.uniform(-0.01, 0.01),
            "longitude": 37.6173 + random.uniform(-0.01, 0.01),
        },
    )
    page = await context.new_page()
    wb = Workbook()
    ws = wb.active
    ws.title = "parser wb"
    ws.append(["query", "name", "price", "brand"])
    await page.goto("https://wildberries.ru", wait_until="domcontentloaded")
    await page.wait_for_timeout(5000)
    await page.locator('[id="searchInput"]').click(delay=150)
    for y in query:
        await page.keyboard.type(y)
        await page.wait_for_timeout(random.randint(150,350))
    await page.keyboard.press("Enter")
    await page.wait_for_selector('[data-testid="catalogCardCommentCount"]',timeout=20000)
    for _ in range(30):
     await page.evaluate("window.scrollBy(0,2000)")
     if random.randint(1,10)<5:
         await page.wait_for_timeout(5000)
     else:
         await page.wait_for_timeout(random.randint(900,1700))
    raw_price=await page.locator('[class="mainPriceWrapper--bNMbZ"]').all()
    nam=await page.locator('[class="productLabelWrap--fzSqm"]').all()
    ratin=await page.locator('[data-testid="catalogCardRating"]').all()
    for pric,na,rati in zip(raw_price,nam,ratin):
        price=await pric.inner_text()
        name=await na.inner_text()
        rating=await rati.inner_text()
        cleaned = price.replace("\xa0", "").replace(" ", "").replace("\u20bd", "").strip()
        try:
         clean_price=int(cleaned)
        except ValueError:
            clean_price=0
        try:
            clean_rating=float(rating.replace(",",".").strip())
        except ValueError:
           clean_rating=None


        duck_db.execute("INSERT INTO wb_products VALUES(?,?,?)",(name,clean_price,clean_rating))
    duck_db.sql("""
    SELECT
        COUNT(*) AS total_items,
        MIN(price) AS min_price,
        MEDIAN(price) AS median_price,
        MAX(price) AS max_price
    FROM wb_products
""").show()
          

    wb.save(f"{query}_parser.xlsx")
    await context.close()
@pytest.mark.asyncio(scope="session")
async def test_parser(duck_db):
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        datefmt="%H:%M:%S",
    )
    # Задаешь x (например, шаги скролла в пикселях или список параметров)
    x = [1500, 3000, 4500, 6000]

    async with async_playwright() as p:
        launch_args = [
            "--disable-blink-features=AutomationControlled",
            "--no-sandbox",
            "--disable-infobars",
            "--disable-dev-shm-usage",
            "--disable-browser-side-navigation",
            "--disable-features=IsolateOrigins,site-per-process",
            "--window-position=0,0",
            "--disable-ssl-key-logging",
            "--force-color-profile=srgb",
            "--font-render-hinting=none",
        ]
        browser = await p.chromium.launch(headless=False, args=launch_args)
        try:
            await asyncio.gather(
                work(browser, "клавиатура", duck_db, x),
                work(browser, "мышь", duck_db, x),
                work(browser, "монитор", duck_db, x),
                work(browser, "наушники", duck_db, x),
            )
        finally:
            await browser.close()
