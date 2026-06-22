# RentScraper
My project to make finding a place to live in Milan easier.

## Implementation Progress Checklist

### 1. Scraping Layer
- [x] Research Spotahome's page structure and determine how search listings are loaded (API vs. HTML Hydration)
- [ ] Implement the HTTP client to fetch Milan listings (handling headers, user-agents, proxy options if needed)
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

## Research Findings: Spotahome Page Structure
* **Frontend Tech Stack**: React Router (v6/v7 with streaming/hydration).
* **Data Transport Mechanism**: The listings are not loaded via a straightforward public JSON API. Instead, they are embedded directly in the initial HTML document inside a script block that enqueues data dynamically to `window.__reactRouterContext.streamController.enqueue(...)`.
* **Payload Format**: The enqueued data is a JSON array of serialized values that uses an index-based referencing system (resembling a flattend tree structure where objects refer to other indices in the array for keys and values).
* **Bypassing Protections**: Standard HTTP requests with typical browser headers (e.g., `User-Agent`) are able to successfully retrieve the document (HTTP 200) without getting blocked by Cloudflare challenges.

---
*Last Updated: June 22, 2026*
