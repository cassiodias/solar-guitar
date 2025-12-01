# Solar Guitars Promo Monitor

Automated monitor for Solar Guitars promotional deals. Checks every 2 minutes and auto-clicks "BUY NOW" when guitars become available.

## Quick Start

```bash
# Install dependencies
./setup_solar_monitor.sh

# Run monitor
source solar_venv/bin/activate
python3 solar_guitar_monitor.py
```

## Features

- Monitors 2 promotional guitars simultaneously
- Auto-clicks buy button when available
- Sound alerts (3x) on detection
- Visible browser for manual checkout completion
- 2-minute check interval

## Monitored Guitars

1. AB4.6C-S BY SOLAR CARBON BLACK MATTE FREE (Bass)
2. TB4.61C SINGLE PICKUP CARBON BLACK MATTE FREE

## How It Works

1. Script checks product pages every 2 minutes
2. When "BUY NOW" button becomes active:
   - Browser window opens
   - Button is automatically clicked
   - Product locked in cart
   - Sound alert plays 3 times
3. Complete checkout manually in browser

## Requirements

- Python 3.x
- Playwright
- macOS (for sound alerts)

## Notes

- Only notifies and adds to cart - does NOT auto-purchase
- Keep browser logged in to Solar Guitars
- Have payment method ready
- Act fast when alerted
