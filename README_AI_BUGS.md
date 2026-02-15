# Known Bugs and Limitations

## Known Bugs

### 1. Race condition on SSE reconnect
If the SSE connection drops and reconnects, replayed events may appear duplicated in the step tracker. The `StepTracker` component deduplicates by step name (latest status wins), but transient UI flickers can occur.

### 2. Screenshot static mount timing
The `StaticFiles` mount for `/api/screenshots` requires the `screenshots/` directory to exist at startup. If it's deleted while the server is running, screenshot serving will fail until restart.

### 3. Cookie consent popup
AutomationExercise.com may show a cookie consent popup that can interfere with automation. The `dismiss_consent()` method in BasePage handles this, but timing-dependent popups could still occasionally block interactions.

## Limitations

### 1. No persistent storage
All run state and cart state are stored in-memory. Server restarts clear all run history and cart contents. This is by design for the assignment scope but would need Redis/database for production.

### 2. Single browser instance
The application shares one Chromium browser instance. Under high concurrency, this could become a bottleneck. Each request gets an isolated BrowserContext, but the browser process is shared.

### 3. AutomationExercise.com dependency
The application is tightly coupled to AutomationExercise.com's DOM structure. If the site changes its selectors or page layout, the automation will break. Selectors are centralized in `selectors.py` for easy updates.

### 4. No authentication/authorization
The API has no auth. Anyone with access to the server can trigger automation runs. Acceptable for local development only.

### 5. Error messages may expose internals
Playwright error messages are sometimes passed through to the API response, which could expose internal details like selectors or timing information.

### 6. Account creation on every purchase
Each purchase creates a new disposable account, which adds ~5-10 seconds to the purchase flow. An optimization would be to reuse accounts or create them via the API endpoint.

### 7. Price filter is server-side only
While AutomationExercise.com's search filters by product name, price filtering is done server-side after scraping. If the site adds price filtering, it could be leveraged for better performance.
