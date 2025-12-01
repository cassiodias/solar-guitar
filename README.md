# Solar Guitars Promo Monitor

Automated monitor for Solar Guitars promotional deals. Scans shop page every 2 minutes for FREE guitars and auto-clicks "BUY NOW" when available.

## Quick Start

```bash
# Install dependencies
./setup_solar_monitor.sh

# Run monitor
source solar_venv/bin/activate
python3 solar_guitar_monitor.py
```

## Features

- Scans entire shop page (€0-10 range) for ANY free guitars
- Detects new promotional items automatically
- Auto-clicks buy button when available
- Sound alerts (3x) on detection
- Visible browser for manual checkout completion
- 2-minute check interval

## Monitored URL

https://www.solar-guitars.com/shop/?min=0&max=10

Catches ALL free guitars in promotional range, not just specific models.

## How It Works

1. Script scans shop page every 2 minutes
2. Checks each product for:
   - Price = Free/€0
   - Buy button visible and enabled
   - Not marked as sold out
3. When free guitar found:
   - Navigates to product page
   - Clicks buy button automatically
   - Product locked in cart
   - Sound alert plays 3 times
4. Complete checkout manually in browser

## Requirements

- Python 3.x
- Playwright
- macOS (for sound alerts)

## Notes

- Only monitors FREE guitars (price must be €0 or "Free")
- Adds to cart automatically - does NOT auto-purchase
- Keep browser logged in to Solar Guitars
- Have payment method ready
- Act fast when alerted
