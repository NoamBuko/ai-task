# AI Usage Documentation

## AI Tools Used

- **Claude Code (Claude Opus 4.6)**: Primary AI assistant used for architecture design, code generation, implementation guidance, and site migration.

## Key Prompts Used

### 1. Architecture Design
**Prompt**: "Design a web application that wraps Playwright browser automation to perform an end-to-end e-commerce flow against AutomationExercise.com. Include async background tasks, SSE for live progress tracking, and a React frontend."

**Result**: Generated the full project architecture with FastAPI backend, Page Object Model automation layer, SSE-based progress tracking, and React frontend with routing. Clear separation into automation, domain, services, api, and frontend layers.

### 2. Page Object Models
**Prompt**: "Create Playwright Page Object Models for AutomationExercise.com pages — SignupPage, ProductsPage, ProductDetailPage, CartPage, CheckoutPage, PaymentPage — with retry/backoff decorators and step tracing."

**Result**: Generated POMs for all pages with proper wait strategies, retry decorators with exponential backoff, consent popup dismissal, and step event emission for progress tracking.

### 3. Server-Sent Events Implementation
**Prompt**: "Implement SSE streaming for automation step progress using asyncio.Queue and sse-starlette."

**Result**: Generated RunManager with per-run queues, event streaming, and React useSSE hook for real-time progress display.

### 4. Test Suite
**Prompt**: "Write unit tests for the filter engine, selection policy, and domain models, plus an E2E test for the full purchase flow."

**Result**: Generated comprehensive test suite covering edge cases (empty results, price boundaries, special characters). E2E test covers account creation → product scraping → add to cart → checkout → payment → screenshot.

### 5. Cart UX Overhaul
**Prompt**: "Fix the cart to accumulate items across multiple adds, add a persistent navbar with cart badge, and add a checkout button to the cart page. Cart state should live in-memory on the backend — not in browser sessions."

**Result**: Replaced the Playwright-based cart with an in-memory dict store, created synchronous cart API endpoints, built a React CartContext provider for global state, added a persistent Navbar with item count badge, and rewrote CartPage with remove buttons and a checkout modal. Purchase flow updated to accept multiple product IDs.

## Potentially Wrong or Dangerous AI Recommendations

### 1. CORS Wildcard Origin
**Issue**: AI initially suggested `allow_origins=["*"]` for CORS middleware.
**Risk**: In production, this would allow any domain to make API requests.
**Mitigation**: Acceptable for local development; should be restricted in production to the specific frontend origin.

### 2. In-Memory Run State
**Issue**: AI recommended storing run state in Python dicts (in-memory).
**Risk**: All state is lost on server restart; not suitable for production.
**Mitigation**: Adequate for the assignment scope. Production would need Redis or a database.

### 3. Disposable Account Creation
**Issue**: AI suggested creating a new account per purchase run.
**Risk**: Creates many accounts on the target site. Could be rate-limited.
**Mitigation**: AutomationExercise.com is a test site designed for automation practice. In production, you would reuse accounts or use API-based account management.

### 4. Default Payment Card Details
**Issue**: Default test card details are hardcoded in PurchaseRequest defaults.
**Risk**: Could lead to patterns of hardcoding real payment details.
**Mitigation**: These are test/fake card numbers for a demo site. Real applications must use payment providers (Stripe, etc.) and never handle raw card data.

### 5. Unstable Selectors
**Issue**: AI initially generated selectors based on tag names and class names (e.g. `div.product-name`) that are fragile to site redesigns.
**Risk**: Selectors break when the site updates its CSS or DOM structure.
**Mitigation**: Centralized all selectors in `automation/selectors.py` so changes only need to be made in one place. Used data attributes and structural selectors where available.

## Secret Leak Prevention

- No `.env` files are committed to the repository
- Configuration is loaded via `pydantic-settings` with environment variable overrides
- No real credentials are stored — AutomationExercise.com accounts are disposable test accounts
- Payment card details used are fake test numbers
- Screenshot files are stored in a gitignored directory
- `.gitignore` files exclude `venv/`, `__pycache__/`, `.env`, and `screenshots/`
