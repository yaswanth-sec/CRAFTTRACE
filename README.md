# CyberNex CraftTrace v2 — Professional Working Solution

## What changed
- Two account types: **Seller/Artisan** and **Buyer**. Login requires the selected role.
- Seller portal: publish craft images, price, stock, category, origin and materials; automatic traceability IDs; see buyer reviews.
- Buyer marketplace: search bar, country/category filters, India + international listings, product pages, reviews, cart, checkout, Cash on Delivery and demo online payment.
- Public product verification: anyone can enter a CraftTrace ID and see the registered genuineness/origin record.
- Built-in **CraftTrace AI** assistant works locally with deterministic guidance and marketplace-aware answers; no API key is required.
- Language selector: English, Hindi, Telugu, Tamil and Malayalam. Language is stored in the session/account and changes the visible navigation/form labels.
- Professional responsive theme designed for desktop and mobile.
- PWA support: manifest + service worker. It can be installed from supported Android/Chrome/Edge/Safari environments.
- Optional Capacitor configuration for Android/iOS packaging.

## Run on Windows
1. Install Python 3.10+
2. Double-click `run_windows.bat`
3. Open `http://127.0.0.1:5000`

## Run on macOS / Linux
1. Install Python 3.10+
2. Run `./run_mac_linux.sh`
3. Open `http://127.0.0.1:5000`

## Mobile / smart devices
Deploy the Flask app to a reachable server and open the URL on Android/iPhone/tablet/laptop. Use the browser's **Install App / Add to Home Screen** option. The supplied PWA files provide the app configuration.

## Demo accounts
- Buyer: `buyer@cybernex.local` / `Buyer@1234`
- Seller: `seller@cybernex.local` / `Seller@1234`

## Demo product IDs
- `CNX-IND-001` — Kalamkari Hand-Painted Saree
- `CNX-IND-002` — Terracotta Village Pot
- `CNX-JP-001` — Hand-Carved Wooden Figurine
- `CNX-UK-001` — Handwoven Heritage Basket

## Important payment note
The online payment option is a **demo payment flow** for the prototype; it does not charge a real card or wallet. For production, connect a PCI-compliant gateway such as Razorpay/Stripe and add webhook verification.

## Production security note
Set a strong `SECRET_KEY`, use HTTPS, add email/phone verification, CSRF protection, rate limiting, secure cookie settings, cloud object storage for images, and a production database before public deployment.
