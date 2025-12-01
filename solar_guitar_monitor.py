#!/usr/bin/env python3
"""
Solar Guitars Stock Monitor
Monitors specific guitar product pages for availability
Runs every 2 minutes and plays sound alert when stock is available
"""

import asyncio
import subprocess
import sys
from datetime import datetime
from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeout


class SolarGuitarMonitor:
    def __init__(self, urls: list[str], check_interval: int = 120):
        self.urls = urls
        self.check_interval = check_interval
        self.last_status = {}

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

    def get_product_name(self, url: str) -> str:
        product_slug = url.split('/product/')[-1].rstrip('/')
        return product_slug.replace('-', ' ').upper()

    async def check_product_availability(self, page, url: str):
        product_name = self.get_product_name(url)

        try:
            self.log(f"Checking {product_name}")
            await page.goto(url, wait_until="domcontentloaded", timeout=30000)
            await page.wait_for_timeout(2000)

            buy_button = None
            selectors = [
                'a.btn-buy',
                'button.single_add_to_cart_button',
                'button[type="submit"].btn-buy',
                'button.btn-buy',
                '.single_add_to_cart_button'
            ]

            for selector in selectors:
                buy_button = await page.query_selector(selector)
                if buy_button:
                    break

            if buy_button:
                is_disabled = await buy_button.get_attribute('disabled')
                has_disabled_class = await buy_button.evaluate(
                    '(element) => element.classList.contains("disabled")'
                )
                is_visible = await buy_button.is_visible()
                button_text = await buy_button.inner_text()

                page_content = await page.content()
                is_out_of_stock = 'out of stock' in page_content.lower() or 'sold out' in page_content.lower()

                is_available = is_visible and not is_disabled and not has_disabled_class and not is_out_of_stock

                status = {
                    'available': is_available,
                    'button_text': button_text.strip(),
                    'is_disabled_attr': bool(is_disabled),
                    'has_disabled_class': has_disabled_class,
                    'url': url,
                    'product_name': product_name
                }

                status_symbol = 'AVAILABLE' if is_available else 'SOLD OUT'
                self.log(f"  {status_symbol} | Button: '{button_text.strip()}'")

                if is_available and (url not in self.last_status or not self.last_status[url]['available']):
                    self.log("=" * 80, "ALERT")
                    self.log(f"GUITAR AVAILABLE: {product_name}", "ALERT")
                    self.log(f"CLICKING BUY BUTTON TO LOCK PRODUCT", "ALERT")
                    self.log("=" * 80, "ALERT")

                    try:
                        await buy_button.click()
                        await page.wait_for_timeout(2000)
                        self.log(f"Buy button clicked! Check browser for cart", "ALERT")
                        self.play_alert()
                    except Exception as click_error:
                        self.log(f"Error clicking buy button: {click_error}", "ERROR")
                        self.log(f"Manual action required: {url}", "ALERT")
                        self.play_alert()

                self.last_status[url] = status
                return status

            else:
                self.log(f"  Could not find buy button for {product_name}", "WARNING")
                return None

        except PlaywrightTimeout:
            self.log(f"  Timeout loading {product_name}", "ERROR")
            return None
        except Exception as e:
            self.log(f"  Error checking {product_name}: {e}", "ERROR")
            return None

    async def check_all_guitars(self):
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=False)
            context = await browser.new_context(
                user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
            )
            page = await context.new_page()

            try:
                results = []
                for url in self.urls:
                    result = await self.check_product_availability(page, url)
                    results.append(result)
                    await asyncio.sleep(1)

                available_count = sum(1 for r in results if r and r['available'])
                total_count = len([r for r in results if r is not None])

                if available_count > 0:
                    self.log(f"Summary: {available_count}/{total_count} guitars AVAILABLE", "INFO")
                else:
                    self.log(f"Summary: All guitars sold out ({total_count} checked)", "INFO")

                return results

            finally:
                await browser.close()

    async def run(self):
        self.log("Starting Solar Guitars monitor")
        self.log(f"Monitoring {len(self.urls)} guitar(s)")
        for i, url in enumerate(self.urls, 1):
            self.log(f"  {i}. {self.get_product_name(url)}")
        self.log(f"Checking every {self.check_interval} seconds ({self.check_interval/60} minutes)")
        self.log("Press Ctrl+C to stop")
        self.log("-" * 80)

        try:
            while True:
                await self.check_all_guitars()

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
    guitars = [
        "https://www.solar-guitars.com/product/ab4-6c-s-by-solar-carbon-black-matte-free/",
        "https://www.solar-guitars.com/product/tb4-61c-single-pickup-carbon-black-matte-free/"
    ]

    monitor = SolarGuitarMonitor(
        urls=guitars,
        check_interval=120
    )
    await monitor.run()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[INFO] Monitoring stopped")
        sys.exit(0)
