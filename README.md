# AutomationExercise E-Commerce Automation

A web application that uses Playwright browser automation to perform end-to-end e-commerce flows against [AutomationExercise.com](https://automationexercise.com). Users can search/filter products, view scraped results, add to cart, and purchase products with live progress tracking via screenshot proof.

## Architecture

- **Backend**: Python + FastAPI with async Playwright automation
- **Frontend**: React + TypeScript (Vite)
- **Automation**: Page Object Model pattern with retry/backoff
- **Real-time updates**: Server-Sent Events (SSE) for live step tracking

### Flow

1. User enters search query + optional min/max price filters
2. Backend launches Playwright: navigates to AutomationExercise.com/products, uses the site's search bar, scrapes results via DOM, applies price filters
3. Frontend displays results via SSE progress + product grid with working images
4. User clicks "Add to Cart" (instant, stays on page) or "Buy" (direct purchase)
5. **Cart flow**: Items accumulate in an in-memory cart on the backend → cart page shows quantities and totals → "Proceed to Checkout" opens payment form
6. **Purchase flow**: Backend creates disposable account → adds all cart items to AutomationExercise.com → checkout → payment form → confirmation screenshot
7. Frontend shows live step tracker during purchase, then confirmation page with screenshot

## Prerequisites

- Python 3.11+
- Node.js 18+
- npm

## Setup

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium
```

### Frontend

```bash
cd frontend
npm install
```

## Running

### Start Backend (port 8000)

```bash
cd backend
uvicorn main:app --reload
```

### Start Frontend (port 5173)

```bash
cd frontend
npm run dev
```

Open http://localhost:5173 in your browser.

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `APP_BASE_URL` | `https://automationexercise.com` | Target site URL |
| `APP_HEADLESS` | `true` | Run browser headless |
| `APP_TIMEOUT_MS` | `15000` | Playwright timeout |
| `APP_LOG_LEVEL` | `INFO` | Logging level |
| `APP_DEFAULT_PASSWORD` | `Test@12345` | Password for disposable accounts |
| `APP_DEFAULT_COUNTRY` | `India` | Default shipping country |

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/api/search` | Start search automation (returns `run_id`) |
| `GET` | `/api/search/{run_id}/results` | Get filtered products |
| `POST` | `/api/cart` | Add item to cart (returns updated items) |
| `GET` | `/api/cart` | Get all cart items |
| `DELETE` | `/api/cart/{product_id}` | Remove item from cart |
| `DELETE` | `/api/cart` | Clear entire cart |
| `POST` | `/api/purchase` | Start purchase flow with `product_ids` list (returns `run_id`) |
| `GET` | `/api/purchase/{run_id}/status` | Get purchase result + screenshot URL |
| `GET` | `/api/events/{run_id}` | SSE stream of step traces |
| `GET` | `/api/screenshots/{filename}` | Serve screenshot files |

## Testing

### Unit Tests

```bash
cd backend
source venv/bin/activate
python -m pytest tests/unit -v
```

### E2E Tests (requires internet access)

```bash
cd backend
python -m pytest tests/e2e -v
```

## Project Structure

```
task/
├── backend/
│   ├── main.py                    # FastAPI app with lifespan
│   ├── config.py                  # Settings via pydantic-settings
│   ├── api/                       # REST endpoints (search, purchase, cart, events)
│   ├── domain/                    # Models, enums, exceptions
│   ├── services/                  # Business logic + run management
│   ├── automation/                # Playwright POMs + browser management
│   │   └── pages/                 # Page Object Models
│   ├── observability/             # Structured logging
│   ├── tests/                     # Unit + E2E tests
│   └── screenshots/               # Runtime screenshot output
├── frontend/
│   └── src/
│       ├── api/                   # API client + types
│       ├── pages/                 # React pages (Search, Results, Cart, Status, Confirmation)
│       ├── components/            # Reusable components (Navbar, ProductCard, StepTracker, ErrorBanner)
│       ├── context/               # React context (CartContext)
│       └── hooks/                 # Custom hooks (SSE)
├── README.md
├── AI_USAGE.md
└── README_AI_BUGS.md
```

## Key Design Decisions

- **Real search**: AutomationExercise.com has a search bar, so we use it — then apply min/max price filters server-side
- **In-memory cart**: Cart state lives on the backend in a simple dict — instant add/remove with no browser automation needed. Items are sent to AutomationExercise.com only at purchase time
- **Async background tasks**: Automation takes 10-30s, so POST endpoints return `run_id` immediately (HTTP 202), and clients track progress via SSE
- **Disposable accounts**: Each purchase run creates a fresh account (unique email) for checkout, avoiding login state conflicts
- **Single browser instance**: Managed via FastAPI lifespan; each run gets a fresh BrowserContext for isolation
- **Page Object Model**: Each AutomationExercise page has a POM class with dedicated selectors
- **Retry/backoff**: Automation methods retry up to 3 times with exponential backoff
- **Working images**: Product images use absolute URLs from AutomationExercise.com
- **Currency**: All prices are in Indian Rupees (Rs.) as used by AutomationExercise.com
