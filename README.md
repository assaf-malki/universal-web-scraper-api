# Universal Web Scraper API (Playwright-based)

A production-style scraping API built with **FastAPI + Playwright** for extracting structured data from modern websites.

This project was designed as a strong portfolio piece for **Upwork and GitHub**, aligned with work around **Python automation, web scraping, browser automation, API integrations, monitoring systems, and data extraction pipelines**. It directly supports the niche emphasized in my Upwork profile and project history around scraping, monitoring, bots, browser extensions, and automation work. fileciteturn0file0 It also mirrors the strongest keyword clusters in my Upwork filtering/scoring logic such as **Playwright, scraping, data extraction, browser automation, API integration, monitoring, and data pipelines**. fileciteturn0file1

## What this solves

Many websites render content dynamically with JavaScript, which makes basic `requests + BeautifulSoup` scrapers unreliable.

This API solves that by using a real browser engine through Playwright, allowing you to:

- scrape JavaScript-heavy websites
- wait for page content or specific selectors
- extract structured fields from CSS selectors
- return clean page text for indexing / RAG ingestion
- optionally capture screenshots
- reuse the service as a backend API in larger automation systems

## Main features

- **FastAPI REST API**
- **Playwright-based browser automation**
- **Structured selector extraction**
- **Text extraction endpoint for pipelines / AI ingestion**
- **Optional screenshot capture**
- **Stealth-like headers**
- **Optional resource blocking for performance**
- **Validation for selector schema**
- **Useful base for monitoring, job scraping, marketplace scraping, and alert systems**

## Suggested use cases

- marketplace listing monitoring
- job board scraping
- e-commerce product extraction
- competitor price monitoring
- lead generation pipelines
- content indexing for RAG / embeddings
- internal automation tools that need web data as JSON

## Tech stack

- Python
- FastAPI
- Playwright
- Pydantic
- BeautifulSoup
- Uvicorn

## Project structure

```text
universal-web-scraper-api/
├── app/
│   └── main.py
├── requirements.txt
└── README.md
```

## Installation

```bash
python -m venv .venv
source .venv/bin/activate  # Linux / macOS
# .venv\Scripts\activate   # Windows
pip install -r requirements.txt
playwright install chromium
```

## Run locally

```bash
uvicorn app.main:app --reload
```

Swagger UI will be available at:

```text
http://127.0.0.1:8000/docs
```

## API endpoints

### 1) Health check

`GET /health`

Example response:

```json
{
  "status": "ok",
  "browser_ready": true
}
```

### 2) Structured scraping

`POST /scrape`

Example request:

```json
{
  "url": "https://example.com",
  "wait_until": "networkidle",
  "timeout_ms": 30000,
  "selectors": [
    {
      "name": "page_title",
      "selector": "h1",
      "all": false,
      "required": true
    },
    {
      "name": "links",
      "selector": "a",
      "attribute": "href",
      "all": true,
      "required": false
    }
  ],
  "take_screenshot": false,
  "return_html": false,
  "block_resources": false
}
```

Example response:

```json
{
  "url": "https://example.com",
  "final_url": "https://example.com/",
  "title": "Example Domain",
  "status_code": 200,
  "data": {
    "page_title": "Example Domain",
    "links": [
      "https://www.iana.org/domains/example"
    ]
  },
  "screenshot_base64": null,
  "html": null,
  "metadata": {
    "domain": "example.com",
    "selector_count": 2,
    "requested_wait_for_selector": null,
    "resource_blocking": false
  }
}
```

### 3) Text scraping for AI / indexing

`POST /scrape/text`

Example request:

```json
{
  "url": "https://example.com",
  "selectors": [
    {
      "name": "headline",
      "selector": "h1",
      "required": true
    }
  ]
}
```

This endpoint returns:

- clean page text
- page title
- final URL
- optional structured selector extraction

## Notes about the current implementation

### Screenshot field
The current demo implementation returns screenshot bytes as a hex string in `screenshot_base64` for simplicity. For a real production deployment, I would typically either:

- change it to actual Base64 encoding
- store screenshots in S3 / object storage
- return a signed URL instead of raw payload bytes

### Anti-bot handling
This portfolio project keeps anti-bot logic intentionally simple and clean.
In real client work I would usually extend it with:

- rotating proxies
- retry policies
- cookie/session reuse
- fingerprint hardening
- queue-based execution
- rate limiting and per-domain throttling

## How I would extend this for real client projects

Depending on the use case, I would usually add some of the following:

- authentication / API keys
- background job queue with Celery or RQ
- PostgreSQL or MongoDB persistence
- scheduled scraping with cron / Prefect / Airflow
- change detection + Telegram / email alerts
- per-domain scraper profiles
- webhook delivery
- export to CSV / JSON / S3
- Docker deployment
- OpenAI / embeddings pipeline for RAG workflows

## Why this is a strong Upwork portfolio project

This project demonstrates the exact type of work many clients are hiring for:

- **web scraping**
- **browser automation**
- **Playwright-based extraction**
- **structured API output**
- **automation backends**
- **monitoring and data pipeline foundations**

It is especially relevant for clients looking for:

- marketplace scraping tools
- price monitoring systems
- job board crawlers
- lead extraction systems
- custom backend APIs for browser-driven automation

## Upwork portfolio description suggestion

Built a FastAPI + Playwright scraping API for extracting structured data from modern JavaScript-heavy websites. The system supports configurable CSS selectors, selector validation, text extraction for indexing or RAG workflows, optional screenshots, and browser-based navigation for dynamic content. Designed as a reusable backend service for monitoring tools, data pipelines, and custom automation systems.

## Future enhancements

- add API key auth
- add proxy rotation
- add background tasks
- add Dockerfile
- add persistent job storage
- add webhook callbacks
- add diff detection for monitoring use cases
- add actual Base64 screenshot encoding

## License

MIT
