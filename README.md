# RentScraper

> A personal tool for scraping, enriching, and filtering rental listings beyond what any property portal natively offers.

---

## Table of Contents

1. [Project Description](#1-project-description)
2. [High-Level Architecture](#2-high-level-architecture)
3. [Suggested Tech Stack](#3-suggested-tech-stack)
4. [Development Roadmap](#4-development-roadmap)
   - [Phase 0 — Research & Reconnaissance](#phase-0--research--reconnaissance)
   - [Phase 1 — Project Scaffold](#phase-1--project-scaffold)
   - [Phase 2 — Scraper Foundation](#phase-2--scraper-foundation)
   - [Phase 3 — Data Parsing & Normalisation](#phase-3--data-parsing--normalisation)
   - [Phase 4 — Storage Layer](#phase-4--storage-layer)
   - [Phase 5 — Attribute Extraction (NLP / LLM)](#phase-5--attribute-extraction-nlp--llm)
   - [Phase 6 — Backend API](#phase-6--backend-api)
   - [Phase 7 — Frontend Dashboard](#phase-7--frontend-dashboard)
   - [Phase 8 — Filtering & Search](#phase-8--filtering--search)
   - [Phase 9 — Reliability & Polish](#phase-9--reliability--polish)
5. [Future Enhancements](#5-future-enhancements)
6. [Codex Workflow Guidelines](#6-codex-workflow-guidelines)

---

## 1. Project Description

RentScraper is a personal-use tool that scrapes rental listings from **Spotahome** (initially targeting **Milan, Italy**) and surfaces them in a custom dashboard with richer filtering than the platform itself provides.

### The Problem

Property portals expose only a limited set of structured filters — price, size, location, and a handful of amenities. However, a significant portion of rental criteria is buried inside free-text listing descriptions, such as:

- Female-only / male-only accommodation
- Students or professionals only
- Minimum stay requirements beyond the standard selector
- Couples allowed or prohibited
- Age restrictions
- Smoking and pet policies
- Any other preference the landlord only mentions in prose

Because these attributes are never indexed, searching for them is impossible through the portal's UI.

### The Solution

RentScraper automates the retrieval of listings, extracts both structured fields and free-text descriptions, classifies hidden attributes using rule-based logic and/or an LLM, stores everything in a local database, and presents it in a dashboard where every extracted attribute becomes a first-class filter.

---

## 2. High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         RentScraper                             │
│                                                                 │
│  ┌───────────────┐     ┌──────────────────┐                    │
│  │  Scraper Layer│────▶│  Parser / Extrac- │                    │
│  │               │     │  tion Layer       │                    │
│  │  - HTTP client│     │                  │                    │
│  │  - Rate limit │     │  - Pydantic models│                    │
│  │  - Pagination │     │  - Structured     │                    │
│  │  - Retry logic│     │    field mapping  │                    │
│  └───────────────┘     │  - Free-text NLP/ │                    │
│                        │    LLM extraction │                    │
│                        └────────┬─────────┘                    │
│                                 │                               │
│                        ┌────────▼─────────┐                    │
│                        │  Storage Layer    │                    │
│                        │                  │                    │
│                        │  - SQLite (dev)   │                    │
│                        │  - PostgreSQL     │                    │
│                        │    (optional)     │                    │
│                        └────────┬─────────┘                    │
│                                 │                               │
│                        ┌────────▼─────────┐                    │
│                        │  Backend API      │                    │
│                        │                  │                    │
│                        │  - FastAPI        │                    │
│                        │  - Filter/search  │                    │
│                        │    endpoints      │                    │
│                        └────────┬─────────┘                    │
│                                 │                               │
│                        ┌────────▼─────────┐                    │
│                        │  Dashboard /      │                    │
│                        │  Frontend         │                    │
│                        │                  │                    │
│                        │  - React /        │                    │
│                        │    Next.js        │                    │
│                        │  - Filter sidebar │                    │
│                        │  - Listing cards  │                    │
│                        └──────────────────┘                    │
└─────────────────────────────────────────────────────────────────┘
```

### Component Responsibilities

| Component | Responsibility |
|---|---|
| **Scraper Layer** | Fetches raw listing data from Spotahome via HTTP. Handles pagination, rate-limiting, and retries. |
| **Parser / Extraction Layer** | Maps raw API/HTML fields to typed Pydantic models. Extracts hidden attributes from description text. |
| **Storage Layer** | Persists raw responses (JSON) and parsed listings (relational DB). Tracks which listings have been processed. |
| **Backend API** | FastAPI application exposing endpoints for listings, filters, and refresh triggers. |
| **Dashboard / Frontend** | Single-page app displaying listings with dynamic filter controls for all extracted attributes. |

---

## 3. Suggested Tech Stack

| Layer | Technology | Reason |
|---|---|---|
| Language | **Python 3.11+** | Strong scraping, NLP, and API ecosystem. |
| HTTP client | **httpx** | Async-capable, modern alternative to `requests`. |
| HTML parsing | **BeautifulSoup4** or **selectolax** | Lightweight HTML extraction when needed. |
| Data modelling | **Pydantic v2** | Fast validation, serialisation, and IDE support. |
| NLP / extraction | **OpenAI API** (`gpt-4o-mini`) | Low-cost LLM calls for free-text classification. |
| Backend API | **FastAPI** | Fast, Pydantic-native, auto-generates OpenAPI docs. |
| ORM | **SQLModel** | Built on Pydantic + SQLAlchemy; minimal boilerplate. |
| Database (dev) | **SQLite** | Zero-config local development. |
| Database (prod) | **PostgreSQL** | Optional upgrade for persistence and full-text search. |
| Task scheduling | **APScheduler** | Lightweight in-process scheduler for periodic scrapes. |
| Frontend | **Next.js (React)** | File-based routing, SSR capability, large ecosystem. |
| Styling | **Tailwind CSS** | Utility-first; minimal configuration for a personal tool. |
| Package manager | **uv** (Python) / **pnpm** (Node) | Fast and reproducible. |
| Environment config | **python-dotenv** | Simple `.env` management. |
| Testing | **pytest** + **pytest-asyncio** | Standard Python testing; async support for httpx mocks. |
| Containerisation | **Docker + docker-compose** | Optional; reproducible local environment. |

---

## 4. Development Roadmap

> **How to use this roadmap with Codex:**
> Work through one checklist item at a time. Only move to the next item after the stated validation passes. Never ask Codex to implement multiple phases in a single prompt. See [Section 6](#6-codex-workflow-guidelines) for detailed guidance.

---

### Phase 0 — Research & Reconnaissance

**Goal:** Understand exactly how Spotahome serves listing data before writing a single line of production code.

- [x] Open the Spotahome Milan search page in a browser with DevTools Network tab open.
- [x] Determine whether listings are rendered via:
  - Static HTML only
  - Server-side hydration JSON embedded in the page
  - XHR / Fetch calls to an internal API
- [x] Record all network requests that return listing data. Note the URL patterns, query parameters (city, page, price range, etc.), and HTTP method (GET/POST).
- [x] Identify all request headers required to receive a valid response (e.g. `User-Agent`, `Accept`, `Cookie`, `Authorization`, `x-api-key`, or any CSRF token).
- [x] Open a single listing detail page and repeat: record the network request that returns full listing data including the description field.
- [x] Save one raw listing-list response payload to `research/sample_list_response.json`.
- [x] Save one raw listing-detail response payload to `research/sample_detail_response.json`.
- [x] Document your findings in `research/NOTES.md`, covering:
  - Base URL for search
  - Base URL for listing detail
  - Pagination mechanism (offset, page number, cursor)
  - Rate-limit signals observed (HTTP 429, Retry-After header)
  - Any anti-bot measures noticed (Cloudflare, CAPTCHA)

**Phase 0 status:** Complete. Findings and sample payloads are saved in:

- [`research/NOTES.md`](research/NOTES.md)
- [`research/sample_list_response.json`](research/sample_list_response.json)
- [`research/sample_detail_response.json`](research/sample_detail_response.json)

**Recon summary:**

- Spotahome Milan search data is served through a combination of rendered HTML, JSON-LD, embedded React Router hydration data, REST-style frontend APIs, and GraphQL.
- Confirmed list/search request: `POST https://www.spotahome.com/marketplace/graphql` using the `MarkersBounds` GraphQL query with `cityId: "milan"`, `filters.page`, optional filter fields, optional map `bounds`, and `limit`.
- Confirmed detail-style JSON request: `GET https://www.spotahome.com/api/fe/marketplace/homecards?ids%5B%5D=1615536&city=milan&page=1`.
- Listing pages also embed richer detail data in the React Router hydration stream.
- Required headers for successful probes were browser-like `User-Agent`, `Accept`, `Referer`, and `Content-Type: application/json` for GraphQL. No auth token was required during low-volume reconnaissance.
- Cloudflare is present and sets `__cf_bm`; no CAPTCHA or hard block was observed during the probes.
- Direct `GET /api/fe/marketplace/rentable-unit/1615536` returned `410 Gone`, so that route is not yet usable with the visible ad id.

**Validation:** Complete. `research/sample_list_response.json` demonstrates a browser-free request returning Milan listing IDs and marker data.

---

### Phase 1 — Project Scaffold

**Goal:** Establish a clean, dependency-managed project structure before any functional code is written.

- [ ] Create the top-level repository structure:

  ```
  rentscraper/
  ├── research/
  │   ├── NOTES.md
  │   ├── sample_list_response.json
  │   └── sample_detail_response.json
  ├── backend/
  │   ├── scraper/
  │   ├── parser/
  │   ├── storage/
  │   ├── api/
  │   └── main.py
  ├── frontend/
  ├── tests/
  ├── .env.example
  ├── .gitignore
  ├── pyproject.toml
  └── README.md
  ```

- [ ] Initialise Python project with `uv init` (or `pip` + `venv` if preferred).
- [ ] Add dependencies to `pyproject.toml`: `httpx`, `pydantic`, `sqlmodel`, `fastapi`, `uvicorn`, `python-dotenv`, `beautifulsoup4`, `apscheduler`, `openai`, `pytest`, `pytest-asyncio`.
- [ ] Create `.env.example` with the following keys (no values):

  ```
  SPOTAHOME_USER_AGENT=
  SPOTAHOME_COOKIE=
  OPENAI_API_KEY=
  DATABASE_URL=sqlite:///./rentscraper.db
  SCRAPE_INTERVAL_MINUTES=60
  ```

- [ ] Create `.gitignore` — exclude `.env`, `__pycache__`, `*.db`, `node_modules`, `.next`.
- [ ] Create `backend/config.py` that loads all `.env` variables using `pydantic-settings` (or `python-dotenv`) and exposes a `Settings` singleton.
- [ ] Write a smoke test `tests/test_config.py` that imports `Settings` and asserts that `DATABASE_URL` is not empty.
- [ ] Run the test and confirm it passes.

**Validation:** `pytest tests/test_config.py` passes with no errors.

---

### Phase 2 — Scraper Foundation

**Goal:** Implement an HTTP client that can reliably fetch raw listing data from Spotahome and save it locally.

**Depends on:** Phase 0 (you must know the correct endpoints and headers), Phase 1 (project structure).

- [ ] Create `backend/scraper/http_client.py`:
  - Implement a class `SpotahomeClient` using `httpx.AsyncClient`.
  - Accept base URL, headers (User-Agent, Cookie), and timeout as constructor parameters loaded from `Settings`.
  - Implement a `get(url, params)` method with:
    - Automatic retry on HTTP 5xx (max 3 attempts, exponential backoff).
    - Raise a custom `ScraperError` on HTTP 4xx.
    - Log request URL and response status to stdout.

- [ ] Create `backend/scraper/endpoints.py`:
  - Define constants for the search URL and listing detail URL identified in Phase 0.
  - Define a function `build_search_params(city, page, min_price, max_price)` that returns the correct query parameter dict.

- [ ] Create `backend/scraper/paginator.py`:
  - Implement `async def fetch_listing_ids(client, city, max_pages)` that iterates through pages and collects all listing IDs returned.
  - Stop pagination when the response indicates no more results (empty list, `hasNextPage: false`, or equivalent — determined from Phase 0 notes).

- [ ] Create `backend/scraper/raw_store.py`:
  - Implement `save_raw(listing_id, payload, directory)` that writes `payload` as a JSON file to `data/raw/{listing_id}.json`.
  - Implement `load_raw(listing_id, directory)` that reads and returns the JSON payload.
  - Implement `list_saved_ids(directory)` that returns a list of all listing IDs already saved.

- [ ] Create `backend/scraper/runner.py`:
  - Implement `async def run_scrape(city, max_pages)` that:
    1. Fetches all listing IDs via `fetch_listing_ids`.
    2. Skips IDs already present in `data/raw/`.
    3. Fetches the detail payload for each new ID.
    4. Saves the raw detail payload using `save_raw`.
    5. Sleeps 1–2 seconds between requests (randomised).

- [ ] Write tests in `tests/test_scraper.py`:
  - Mock `httpx.AsyncClient` responses using `pytest-httpx` or `respx`.
  - Test that `SpotahomeClient.get` retries on 503 and raises on 404.
  - Test that `paginator` stops at the correct page.
  - Test that `raw_store` saves and loads correctly.

**Validation:** Running `python -m backend.scraper.runner` (or an equivalent entry point) successfully saves at least 10 raw listing JSON files to `data/raw/`.

---

### Phase 3 — Data Parsing & Normalisation

**Goal:** Convert raw JSON payloads into typed, validated Python objects.

**Depends on:** Phase 2 (raw JSON files must exist).

- [ ] Inspect `research/sample_detail_response.json` and list every field present. Record the field name, data type, and whether it is always present or nullable.
- [ ] Create `backend/parser/models.py` with a Pydantic `Listing` model covering at minimum:

  ```python
  class Listing(BaseModel):
      id: str
      title: str
      url: str
      city: str
      neighbourhood: str | None
      price_per_month: float
      currency: str
      size_sqm: float | None
      num_bedrooms: int | None
      num_bathrooms: int | None
      property_type: str | None
      available_from: date | None
      minimum_stay_months: int | None
      bills_included: bool | None
      furnished: bool | None
      latitude: float | None
      longitude: float | None
      description_raw: str
      image_urls: list[str]
      scraped_at: datetime
  ```

- [ ] Create `backend/parser/parser.py`:
  - Implement `def parse_listing(raw: dict) -> Listing` that maps fields from the raw JSON to the `Listing` model.
  - Handle missing / null fields with sensible defaults or `None`.
  - Raise a `ParseError` (custom exception) if required fields (`id`, `price_per_month`, `description_raw`) are missing.

- [ ] Create `backend/parser/normaliser.py`:
  - Implement `def normalise_price(value, currency)` — convert to EUR float, handle string formatting (e.g. `"1,200 €"`).
  - Implement `def normalise_date(value)` — parse common date string formats to `datetime.date`.
  - Import and use these in `parse_listing`.

- [ ] Write tests in `tests/test_parser.py`:
  - Load `research/sample_detail_response.json` and assert `parse_listing` produces a valid `Listing`.
  - Test that a payload missing `id` raises `ParseError`.
  - Test that price and date normalisation handles edge cases (missing value, unexpected format).

**Validation:** `pytest tests/test_parser.py` passes. Every raw file in `data/raw/` can be parsed without raising an exception (write a one-off script to verify this).

---

### Phase 4 — Storage Layer

**Goal:** Persist parsed listings in a relational database using SQLModel.

**Depends on:** Phase 3 (Pydantic `Listing` model must be stable).

- [ ] Create `backend/storage/database.py`:
  - Initialise SQLModel engine from `Settings.DATABASE_URL`.
  - Implement `create_tables()` that calls `SQLModel.metadata.create_all(engine)`.
  - Implement `get_session()` as a context manager yielding a database session.

- [ ] Create `backend/storage/models.py`:
  - Define `ListingDB(SQLModel, table=True)` mirroring the Pydantic `Listing` fields.
  - Add additional DB-specific columns: `id` (primary key), `created_at`, `updated_at`, `is_active` (bool, default `True`).
  - Add columns for each extracted attribute (to be populated in Phase 5):
    - `attr_female_only: bool | None`
    - `attr_male_only: bool | None`
    - `attr_students_only: bool | None`
    - `attr_professionals_only: bool | None`
    - `attr_couples_allowed: bool | None`
    - `attr_pets_allowed: bool | None`
    - `attr_smoking_allowed: bool | None`
    - `attr_min_stay_months_extracted: int | None`
    - `attr_age_restriction_raw: str | None`
    - `attr_extraction_done: bool` (default `False`)

- [ ] Create `backend/storage/repository.py`:
  - Implement `def upsert_listing(session, listing: Listing) -> ListingDB` — insert if new, update if already exists (match on `id`).
  - Implement `def get_listing(session, listing_id: str) -> ListingDB | None`.
  - Implement `def get_all_listings(session, active_only=True) -> list[ListingDB]`.
  - Implement `def mark_inactive(session, listing_id: str)` — sets `is_active = False`.
  - Implement `def get_unextracted_listings(session) -> list[ListingDB]` — returns rows where `attr_extraction_done = False`.

- [ ] Create `backend/storage/loader.py`:
  - Implement `def load_and_store_all(raw_dir)` that:
    1. Lists all JSON files in `raw_dir`.
    2. Parses each using `parse_listing`.
    3. Upserts each into the database.
    4. Prints a summary: total processed, total errors.

- [ ] Write tests in `tests/test_storage.py`:
  - Use an in-memory SQLite DB (`sqlite://`).
  - Test `upsert_listing` inserts a new row.
  - Test `upsert_listing` updates an existing row without creating a duplicate.
  - Test `mark_inactive` sets the flag correctly.
  - Test `get_unextracted_listings` returns only rows where `attr_extraction_done = False`.

**Validation:** `pytest tests/test_storage.py` passes. Running `load_and_store_all("data/raw/")` populates the database. Verify with a SQLite browser or a quick `SELECT COUNT(*) FROM listingdb`.

---

### Phase 5 — Attribute Extraction (NLP / LLM)

**Goal:** Classify hidden attributes from each listing's free-text description and write them to the database.

**Depends on:** Phase 4 (database must contain listings with `attr_extraction_done = False`).

- [ ] Create `backend/parser/extractor.py`:
  - Define a Pydantic model `ExtractedAttributes`:

    ```python
    class ExtractedAttributes(BaseModel):
        female_only: bool | None
        male_only: bool | None
        students_only: bool | None
        professionals_only: bool | None
        couples_allowed: bool | None
        pets_allowed: bool | None
        smoking_allowed: bool | None
        min_stay_months: int | None
        age_restriction_raw: str | None
    ```

  - Implement `def extract_rule_based(description: str) -> ExtractedAttributes`:
    - Use simple keyword/regex matching for high-confidence patterns (e.g. `"female only"`, `"no pets"`, `"no smoking"`, `"students welcome"`).
    - Return `None` for attributes that cannot be determined with confidence.

- [ ] Implement `async def extract_with_llm(description: str) -> ExtractedAttributes` in `backend/parser/extractor.py`:
  - Call `openai.chat.completions.create` with `gpt-4o-mini`.
  - System prompt: instruct the model to extract only the attributes listed in `ExtractedAttributes` and return **only valid JSON** — no prose.
  - User prompt: include the raw description text.
  - Parse the JSON response into `ExtractedAttributes`. Handle JSON parse failures gracefully (return all `None`).
  - Only call the LLM if `OPENAI_API_KEY` is set in `Settings`; otherwise fall back to rule-based only.

- [ ] Create `backend/parser/extraction_runner.py`:
  - Implement `async def run_extraction()`:
    1. Open a DB session and call `get_unextracted_listings`.
    2. For each listing:
       a. Run `extract_rule_based` on `description_raw`.
       b. If any attribute is still `None` and LLM is configured, run `extract_with_llm`.
       c. Merge results (rule-based takes priority over LLM for non-None values).
       d. Write extracted values to the corresponding `attr_*` columns.
       e. Set `attr_extraction_done = True`.
       f. Sleep 0.5s between LLM calls to respect rate limits.
    3. Print summary: listings processed, LLM calls made, errors encountered.

- [ ] Write tests in `tests/test_extractor.py`:
  - Test `extract_rule_based` with sample descriptions containing known keywords.
  - Test `extract_rule_based` with a neutral description (all fields `None`).
  - Mock the OpenAI client and test `extract_with_llm` parses a valid JSON response correctly.
  - Test that a malformed JSON response from LLM returns all `None` without raising.

**Validation:** `pytest tests/test_extractor.py` passes. Running `run_extraction()` on 10 listings produces populated `attr_*` fields in the database with no unhandled exceptions.

---

### Phase 6 — Backend API

**Goal:** Expose listing data and filters via a FastAPI application.

**Depends on:** Phase 4 (storage) and Phase 5 (attributes populated in DB).

- [ ] Create `backend/api/schemas.py`:
  - Define `ListingResponse` (Pydantic model) — a public-facing subset of `ListingDB`, including all `attr_*` fields.
  - Define `ListingFilter` (Pydantic model) as query parameters:

    ```python
    class ListingFilter(BaseModel):
        min_price: float | None = None
        max_price: float | None = None
        min_size_sqm: float | None = None
        female_only: bool | None = None
        male_only: bool | None = None
        students_only: bool | None = None
        professionals_only: bool | None = None
        couples_allowed: bool | None = None
        pets_allowed: bool | None = None
        smoking_allowed: bool | None = None
        max_min_stay_months: int | None = None
        furnished: bool | None = None
        bills_included: bool | None = None
    ```

- [ ] Create `backend/api/router.py` with the following endpoints:

  | Method | Path | Description |
  |---|---|---|
  | `GET` | `/listings` | Return paginated listings, applying `ListingFilter`. |
  | `GET` | `/listings/{listing_id}` | Return a single listing by ID. |
  | `GET` | `/listings/stats` | Return aggregate counts (total listings, how many have each attribute set). |
  | `POST` | `/scrape/trigger` | Trigger a manual scrape + extraction run. |
  | `GET` | `/health` | Returns `{"status": "ok"}`. |

- [ ] Implement filtering logic in `backend/storage/repository.py`:
  - Add `def filter_listings(session, filters: ListingFilter) -> list[ListingDB]`.
  - Build the SQLModel `select` statement dynamically based on non-None filter fields.

- [ ] Create `backend/main.py`:
  - Initialise FastAPI app.
  - Call `create_tables()` on startup.
  - Include the router.
  - Configure CORS to allow requests from `http://localhost:3000` (development).

- [ ] Write tests in `tests/test_api.py`:
  - Use `httpx.AsyncClient` with FastAPI's `ASGITransport` for in-process testing.
  - Test `GET /health` returns 200.
  - Test `GET /listings` returns an empty list when DB is empty.
  - Test `GET /listings` with price filter returns only matching listings (seed DB with two fixtures at different prices).
  - Test `GET /listings/{listing_id}` returns 404 for a non-existent ID.

**Validation:** `pytest tests/test_api.py` passes. Running `uvicorn backend.main:app --reload` and visiting `http://localhost:8000/docs` shows the full OpenAPI schema with all endpoints.

---

### Phase 7 — Frontend Dashboard

**Goal:** Build a minimal, functional Next.js dashboard that displays listings fetched from the API.

**Depends on:** Phase 6 (API must be running).

- [ ] Initialise a Next.js project in `frontend/` using `pnpm create next-app`:
  - TypeScript: yes
  - Tailwind CSS: yes
  - App Router: yes
  - ESLint: yes

- [ ] Create `frontend/src/lib/api.ts`:
  - Define a `Listing` TypeScript interface matching `ListingResponse`.
  - Implement `fetchListings(filters?: object): Promise<Listing[]>` using `fetch` against `http://localhost:8000/listings`.
  - Implement `fetchListing(id: string): Promise<Listing>`.

- [ ] Create `frontend/src/components/ListingCard.tsx`:
  - Display: title, price, neighbourhood, size, availability date.
  - Display attribute badges for each non-null `attr_*` field (e.g. a green "Pets OK" chip or a red "No Smoking" chip).
  - Link to the original Spotahome listing URL (open in new tab).

- [ ] Create `frontend/src/app/page.tsx` (home page):
  - Fetch listings on the server side using `fetchListings`.
  - Render a responsive grid of `ListingCard` components.
  - Show total listing count above the grid.

- [ ] Create `frontend/src/components/ListingGrid.tsx`:
  - Accept `listings: Listing[]` as a prop.
  - Render the grid layout.
  - Show a "No listings found" message when the array is empty.

- [ ] Create `frontend/src/app/listings/[id]/page.tsx`:
  - Fetch and display the full detail for a single listing.
  - Show all structured fields and the raw description text.
  - Show all extracted attributes.

**Validation:** Running `pnpm dev` in `frontend/` and visiting `http://localhost:3000` displays at least 10 listing cards populated from the API.

---

### Phase 8 — Filtering & Search

**Goal:** Connect the filter UI to the API so that filter changes update the displayed listings without a page reload.

**Depends on:** Phase 7 (dashboard must be displaying listings).

- [ ] Create `frontend/src/components/FilterSidebar.tsx`:
  - Render filter controls for each `ListingFilter` field:
    - Price range: two number inputs (min / max).
    - Boolean attributes: checkbox for each (female only, male only, students only, professionals only, couples allowed, pets allowed, smoking allowed).
    - Furnished: checkbox.
    - Bills included: checkbox.
    - Max minimum stay: number input.
  - Accept an `onFilterChange(filters: object)` callback prop.

- [ ] Convert `frontend/src/app/page.tsx` to a client component (`"use client"`):
  - Manage `filters` state with `useState`.
  - Manage `listings` state with `useState`.
  - On mount and on `filters` change, call `fetchListings(filters)` and update `listings`.
  - Show a loading spinner while fetch is in progress.
  - Render `<FilterSidebar onFilterChange={setFilters} />` and `<ListingGrid listings={listings} />` side by side.

- [ ] Add URL query parameter synchronisation:
  - When filters change, update the browser URL query string using `useRouter` and `useSearchParams`.
  - On page load, initialise filter state from URL query params.
  - This allows sharing and bookmarking filtered views.

- [ ] Add a sort control above the listing grid:
  - Options: Price (low to high), Price (high to low), Newest first.
  - Pass sort order to `fetchListings`.
  - Add a `sort_by` query parameter to the `GET /listings` endpoint in the backend.

- [ ] Add a listing count summary line:
  - "Showing X of Y listings" — where Y is total in DB and X is filtered result count.

**Validation:** Selecting any combination of filters updates the listing grid correctly. The URL updates to reflect active filters. Refreshing the page with an active filter URL restores the filter state.

---

### Phase 9 — Reliability & Polish

**Goal:** Make the scraper robust enough for unattended periodic operation and the overall tool usable day-to-day.

**Depends on:** All previous phases.

- [ ] Add scheduled scraping with APScheduler in `backend/main.py`:
  - On startup, schedule `run_scrape` and `run_extraction` to run every `SCRAPE_INTERVAL_MINUTES` minutes.
  - Log start/end time and results of each scheduled run.

- [ ] Implement listing deactivation in the scraper:
  - After each full scrape run, compare the set of IDs returned by Spotahome against the IDs in the database.
  - Call `mark_inactive` for any DB listing ID not returned in the current scrape (listing has been taken down).

- [ ] Add error reporting:
  - Catch all unhandled exceptions in the scheduled scrape and log them with a full traceback.
  - Write errors to `data/logs/errors.log` with timestamp.

- [ ] Add a `GET /listings/inactive` endpoint that returns all deactivated listings (for review).

- [ ] Create `frontend/src/components/LastUpdated.tsx`:
  - Display the timestamp of the most recent scrape run (expose this via a `GET /scrape/last-run` endpoint on the backend).

- [ ] Add a manual "Refresh Now" button to the dashboard that calls `POST /scrape/trigger` and shows a loading state until the run completes.

- [ ] Write an integration test in `tests/test_integration.py`:
  - Use real (or mocked) raw files from `data/raw/`.
  - Run the full pipeline: parse → store → extract → query via API.
  - Assert that the API returns the expected number of listings.

- [ ] Write a `docker-compose.yml` (optional but recommended):
  - Service `backend`: runs `uvicorn backend.main:app`.
  - Service `frontend`: runs `pnpm dev` (or `pnpm start` for a production build).
  - Shared volume for `data/`.

**Validation:** The backend runs unattended overnight and `data/raw/` contains new listings the next morning. The API returns `is_active = False` for listings no longer present on Spotahome.

---

## 5. Future Enhancements

These ideas are explicitly out of scope for the initial build but are worth implementing once the core pipeline is stable.

| Enhancement | Description |
|---|---|
| **Improved LLM extraction** | Use structured outputs / function calling to make extraction more reliable and add confidence scores per attribute. |
| **Embedding-based search** | Embed listing descriptions with `text-embedding-3-small` and enable semantic search ("find listings that feel homely and quiet"). |
| **Email / push alerts** | Send a daily digest of new listings matching saved filter presets. |
| **Saved searches** | Allow users to name and persist filter combinations and see new listings since last visit. |
| **Listing scoring** | Define a personal preference vector and score each listing against it. |
| **Multi-city support** | Parameterise the scraper to target any Spotahome city, not just Milan. |
| **Multi-source support** | Add scrapers for Idealista, Immobiliare.it, or HousingAnywhere using the same parsing/storage pipeline. |
| **Map view** | Plot listings on an interactive map using Leaflet or Mapbox, with filter overlay. |
| **Price history** | Track price changes over time for individual listings (requires storing snapshots). |
| **Duplicate detection** | Identify landlords posting the same property under multiple listings at different prices. |
| **PostgreSQL migration** | Switch from SQLite to PostgreSQL for full-text search and better concurrency. |
| **Authentication** | Add basic auth or session login if hosted on a non-local server. |

---

## 6. Codex Workflow Guidelines

This project is built using **OpenAI Codex on the free tier**. The following rules are designed to produce consistent, testable output within token constraints.

### Session Rules

- **One checklist item per session.** Never ask Codex to implement multiple phases or checklist items in a single prompt.
- **Always state the context.** Begin every Codex prompt by pasting the relevant checklist item, the current file tree (one level deep), and any type signatures or interfaces it needs to be aware of.
- **Under 200 lines per task.** If a task feels like it will exceed 200 lines, split it into two checklist items before prompting Codex.
- **Require tests.** Every implementation task must be accompanied by its test. Do not accept a Codex response that does not include tests.

### Prompt Structure

Use this template for every Codex session:

```
Context:
- Project: RentScraper
- Current phase: Phase X — [Name]
- Task: [Exact checklist item text]

Existing types / interfaces I need you to be aware of:
[Paste relevant Pydantic models or TypeScript interfaces]

Relevant files already implemented:
[List file paths and their purpose in one sentence each]

Task:
Implement [task description]. Return the complete file content for each file you create or modify. Do not skip any functions. Include pytest tests in tests/test_<module>.py.

Completion criteria:
[Paste the Validation line from the roadmap]
```

### After Each Session

- [ ] Copy Codex output into the correct files.
- [ ] Run the test suite: `pytest tests/`.
- [ ] If any test fails, paste the failure message into a new Codex session and ask for a fix — do not move on.
- [ ] Once all tests pass, `git add -A && git commit -m "Phase X: [task name]"`.
- [ ] Tick the checklist item in this README.
- [ ] Only then begin the next checklist item.

### Things to Never Do

- Do not ask Codex to design the architecture — that is already defined in this README.
- Do not ask Codex to "build the whole project" or "build the scraper."
- Do not skip the validation step because it "looks right."
- Do not commit code that does not have a passing test.
- Do not modify the database schema after Phase 4 without reviewing every downstream component.

### Keeping Sessions Small

If you find a Codex response is incomplete or the task is too large:

1. Stop.
2. Split the checklist item into two smaller items.
3. Add both to this README under the current phase.
4. Start again with the smaller first item.

---

## Project Status

| Phase | Status |
|---|---|
| Phase 0 — Research & Reconnaissance | ⬜ Not started |
| Phase 1 — Project Scaffold | ⬜ Not started |
| Phase 2 — Scraper Foundation | ⬜ Not started |
| Phase 3 — Data Parsing & Normalisation | ⬜ Not started |
| Phase 4 — Storage Layer | ⬜ Not started |
| Phase 5 — Attribute Extraction | ⬜ Not started |
| Phase 6 — Backend API | ⬜ Not started |
| Phase 7 — Frontend Dashboard | ⬜ Not started |
| Phase 8 — Filtering & Search | ⬜ Not started |
| Phase 9 — Reliability & Polish | ⬜ Not started |

---

## Licence

This project is for personal, non-commercial use only. Review Spotahome's Terms of Service before scraping. The author assumes no responsibility for any violation of those terms.
