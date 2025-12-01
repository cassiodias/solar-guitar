#!/usr/bin/env python3
"""
Solar Guitars Stock Monitor
Monitors shop page for any available guitars in promotional price range
Runs every 2 minutes and plays sound alert when stock is available
"""

import asyncio
import subprocess
import sys
from datetime import datetime
from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeout


class SolarGuitarMonitor:
    def __init__(self, shop_url: str, check_interval: int = 120):
        self.shop_url = shop_url
        self.check_interval = check_interval
        self.last_products = {}

    def log(self, message: str, level: str = "INFO"):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] [{level}] {message}")

    def play_alert(self):
        try:
            for _ in range(3):
                subprocess.run(["afplay", "/System/Library/Sounds/Glass.aiff"], check=False)
                subprocess.run(["sleep", "0.5"], check=False)
        except Exception as e:
            self.log(f"Could not play alert sound: {e}", "WARNING")

    async def scan_shop_page(self):
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=False)
            context = await browser.new_context(
                user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
            )
            page = await context.new_page()

            try:
                self.log(f"Scanning shop page: {self.shop_url}")
                await page.goto(self.shop_url, wait_until="domcontentloaded", timeout=30000)
                await page.wait_for_timeout(3000)

                products = await page.query_selector_all('.product')

                if not products:
                    self.log("No products found on page", "WARNING")
                    return []

                self.log(f"Found {len(products)} products on page")
                available_products = []

                for product in products:
                    try:
                        title_elem = await product.query_selector('.woocommerce-loop-product__title')
                        link_elem = await product.query_selector('a.woocommerce-LoopProduct-link')
                        price_elem = await product.query_selector('.price, .woocommerce-Price-amount')

                        if not title_elem or not link_elem:
                            continue

                        title = await title_elem.inner_text()
                        url = await link_elem.get_attribute('href')

                        price_text = ""
                        if price_elem:
                            price_text = await price_elem.inner_text()

                        is_free = 'free' in price_text.lower() or price_text.strip() == '' or '0' in price_text or '€0' in price_text

                        is_sold_out = await product.query_selector('.sold-out, .outofstock')

                        buy_button = await product.query_selector('a.btn-buy, .add_to_cart_button')

                        if buy_button and not is_sold_out and is_free:
                            is_visible = await buy_button.is_visible()

                            if is_visible:
                                available_products.append({
                                    'title': title.strip(),
                                    'url': url,
                                    'buy_button': buy_button
                                })

                                status_symbol = 'AVAILABLE'
                                self.log(f"  {status_symbol} | {title.strip()}")

                                if url not in self.last_products or not self.last_products[url]:
                                    self.log("=" * 80, "ALERT")
                                    self.log(f"NEW GUITAR AVAILABLE: {title.strip()}", "ALERT")
                                    self.log(f"URL: {url}", "ALERT")
                                    self.log("NAVIGATING TO PRODUCT PAGE AND CLICKING BUY", "ALERT")
                                    self.log("=" * 80, "ALERT")

                                    try:
                                        await page.goto(url, wait_until="domcontentloaded", timeout=30000)
                                        await page.wait_for_timeout(2000)

                                        buy_btn = await page.query_selector('a.btn-buy, button.single_add_to_cart_button')
                                        if buy_btn:
                                            await buy_btn.click()
                                            await page.wait_for_timeout(2000)
                                            self.log(f"Buy button clicked! Check browser for cart", "ALERT")
                                            self.play_alert()
                                        else:
                                            self.log(f"Could not find buy button on product page", "ERROR")
                                            self.play_alert()

                                        await page.goto(self.shop_url, wait_until="domcontentloaded")
                                        await page.wait_for_timeout(2000)

                                    except Exception as click_error:
                                        self.log(f"Error during purchase attempt: {click_error}", "ERROR")
                                        self.log(f"Manual action required: {url}", "ALERT")
                                        self.play_alert()

                                self.last_products[url] = True
                            else:
                                self.log(f"  SOLD OUT | {title.strip()}")
                                self.last_products[url] = False
                        else:
                            self.log(f"  SOLD OUT | {title.strip()}")
                            self.last_products[url] = False

                    except Exception as e:
                        self.log(f"Error processing product: {e}", "WARNING")
                        continue

                self.log(f"Summary: {len(available_products)} of {len(products)} guitars available")
                return available_products

            except Exception as e:
                self.log(f"Error scanning shop page: {e}", "ERROR")
                return []
            finally:
                await browser.close()

    async def run(self):
        self.log("Starting Solar Guitars shop monitor")
        self.log(f"Monitoring: {self.shop_url}")
        self.log(f"Checking every {self.check_interval} seconds ({self.check_interval/60} minutes)")
        self.log("Press Ctrl+C to stop")
        self.log("-" * 80)

        try:
            while True:
                await self.scan_shop_page()

                next_check_time = datetime.now().timestamp() + self.check_interval
                next_check_str = datetime.fromtimestamp(next_check_time).strftime("%H:%M:%S")
                self.log(f"Next check at {next_check_str} ({self.check_interval} seconds)...")
                self.log("-" * 80)
                await asyncio.sleep(self.check_interval)

        except KeyboardInterrupt:
            self.log("Monitor stopped by user", "INFO")
        except Exception as e:
            self.log(f"Fatal error: {e}", "ERROR")
            raise


async def main():
    monitor = SolarGuitarMonitor(
        shop_url="https://www.solar-guitars.com/shop/?min=0&max=10",
        check_interval=120
    )
    await monitor.run()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[INFO] Monitoring stopped")
        sys.exit(0)
