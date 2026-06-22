# RentScraper
My project to make finding a place to live in Milan easier.

## Implementation Progress Checklist

### 1. Scraping Layer
- [x] Research Spotahome's page structure and determine how search listings are loaded (API vs. HTML Hydration)
- [x] Implement the HTTP client to fetch Milan listings (handling headers, user-agents, proxy options if needed)
- [ ] Define Python schemas (Pydantic) to parse and validate listing data (price, location, type, links, photos)
- [ ] Add error handling, retries, and request rate-limiting to prevent IP blocking

### 2. Database & Data Storage
- [ ] Design the database schema using SQLModel/SQLAlchemy
- [ ] Initialize SQLite database and connection sessions
- [ ] Implement persistence logic to store new listings and detect changes/updates without duplicating data

### 3. Notification & Alerting Layer
- [ ] Integrate a notification channel (e.g., Discord webhook, Telegram, or Email)
- [ ] Create a notification formatting engine to display listings nicely with price, size, and location links
- [ ] Implement logic to only alert on *new* listings or *price drops*

### 4. Scheduler & CLI Interface
- [ ] Build a CLI command to run the scraper manually
- [ ] Set up a runner to execute the scraping job periodically (e.g., every 30 minutes)
- [ ] Write logger configuration to track run histories and error logs

---

## Current Project Setup

The codebase currently contains:
* `requirements.txt`: Python package dependencies (`requests`, `beautifulsoup4`, `pydantic`).
* `.venv/`: A local Python 3.13 virtual environment with all dependencies installed.
* `.gitignore`: Configured to exclude virtual environments, pycaches, databases, and temporary files.
* `scraper/`:
  * `__init__.py`: Package initialization.
  * `client.py`: HTTP client that requests the search page and extracts React Router enqueued JSON streams.

### How to Run and Test the Current Client
To fetch the live Milan listings and verify that the client can download and decode the stream, run:
```bash
.venv/bin/python3 -c "
from scraper.client import SpotahomeClient
client = SpotahomeClient()
html = client.fetch_search_page('milan--italy')
blocks = client.extract_stream_blocks(html)
print(f'HTML Length: {len(html)} chars')
print(f'Decoded React Router stream blocks: {len(blocks)}')
if blocks:
    print(f'First block length: {len(blocks[0])} serialized items')
"
```

---

## Handover Guide for the Next Session

### Next Task: Schema Definition & Parsing
The next task is to implement **Pydantic schemas** in `scraper/models.py` and write a parsing function in `scraper/client.py` (or a dedicated parser script) to turn the raw deserialized JSON array into structured Python objects.

### How the Spotahome Data Serialization Works:
* Spotahome's page data is loaded via React Router streaming serialization. It enqueues a JSON list to `window.__reactRouterContext.streamController.enqueue(...)`.
* In `client.py`, `extract_stream_blocks` retrieves this list. It is a **flat array where references index other items**.
* For example, the object at index `0` is:
  `{'_1': 2, '_3': -5, '_4': -5}`
  * The prefix keys like `_1` mean "the key name is the string at index `1` of the parent list" (e.g., index `1` is `"loaderData"`).
  * The value `2` means "the value is the object at index `2` of the parent list".
  * The value `-5` represents a null or placeholder value in the stream.
* Inside `loaderData`, you will find keys like `marketplace-search`, which has an child key `initialHomecards`.
* The `initialHomecards` contains the list of listing cards.
* **Goal**: Write a dereferencer script that resolves these pointer numbers recursively, yielding a standard nested JSON object from which we can extract the listing details (ID, Title, Price, URL, Photos, Neighborhood, etc.) and validate them via Pydantic.

---

## Future Operation & Run Process

Once the project is completed, the lifecycle of running it will operate as follows:

### 1. Manual Scraping Run (CLI Entrypoint)
You can trigger the scraper manually at any time to pull listings, populate the database, and trigger alerts:
```bash
.venv/bin/python3 main.py --scrape
```

### 2. Background Automation (Scheduling)
To check for new properties continuously, you can automate execution in the background:
* **System Cron (Recommended)**: Set up a macOS cron job to run the scraper command every 15 minutes:
  ```text
  */15 * * * * cd /Users/isaacjones/Downloads/RentScraper && .venv/bin/python3 main.py --scrape >> scraper.log 2>&1
  ```
* **Daemon Mode**: Run a persistent Python process that schedules runs internally:
  ```bash
  .venv/bin/python3 main.py --daemon --interval 900
  ```

### 3. Reviewing Collected Data
* **CLI Queries**: Query your local database directly to filter properties offline:
  ```bash
  .venv/bin/python3 main.py --query --max-price 1200 --min-bedrooms 1 --neighborhood Navigli
  ```
* **Local Web Dashboard (If built)**: Launch a lightweight FastAPI web app to view listings visually in a browser:
  ```bash
  .venv/bin/uvicorn web.app:app --reload
  ```

---
*Last Updated: June 22, 2026*
