# Shopono public frontend
Draft static Next.js prototype. No Frappe connection, credentials, login, orders, payments, real templates or PII collection. All illustrated stores are fictional design examples. No deployment approval implied.
Node 22+ (24 recommended). From frontend/:
```sh
npm install
npm test
npm run dev
```
Open http://127.0.0.1:3003. Independent of Docker. Production-like local preview: npm run build && npm run preview. Browser tests: npx playwright install chromium; npm run test:e2e (after build; stop dev server on port 3003).
Direct versions are exact; full lockfile must be captured and reviewed before production. CI generates a candidate lock via npm install and tests that resolution. No mandatory paid services. See document/frontend/ for requirements and trust boundaries. No real submission or deployment until approved.

## V2 preview
Run `npm ci` then `npm run dev`; open http://127.0.0.1:3004. This branch adds procedural 3D and scroll-linked motion; V1 remains on 3003. The test catalog is fictional.
