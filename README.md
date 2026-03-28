# Universal Web Scraper API (Playwright-based)

A production-style scraping API built with **FastAPI + Playwright** for extracting structured data from modern, JavaScript-heavy websites.

This project demonstrates a practical approach to building reliable scraping and automation systems that can be reused as backend services.

---

## What this solves

Many modern websites rely heavily on JavaScript rendering, which makes traditional scraping approaches (`requests`, `BeautifulSoup`) unreliable.

This API uses a real browser engine via Playwright, enabling:

* scraping dynamic content
* waiting for page load states or specific selectors
* extracting structured data from CSS selectors
* returning clean text for downstream processing
* optional screenshot capture
* reuse as a backend service in automation workflows

---

## Main features

* FastAPI REST API
* Playwright-based browser automation
* Structured selector extraction
* Text extraction endpoint
* Optional screenshot capture
* Optional resource blocking for performance
* Input validation using Pydantic
* Designed for extensibility

---

## Example use cases

* marketplace and listing monitoring
* job board scraping
* e-commerce data extraction
* competitor tracking
* lead generation pipelines
* content indexing and preprocessing
* internal automation tools

---

## Tech stack

* Python
* FastAPI
* Playwright
* Pydantic
* BeautifulSoup
* Uvicorn

---

## Project structure

```text
universal-web-scraper-api/
├── app/
│   └── main.py
├── requirements.txt
└── README.md
```

---

## Installation

```bash
python -m venv .venv
source .venv/bin/activate  # Linux / macOS
# .venv\Scripts\activate   # Windows

pip install -r requirements.txt
playwright install chromium
```

---

## Run locally

```bash
uvicorn app.main:app --reload
```

Open:

```
http://127.0.0.1:8000/docs
```

---

## API endpoints

### Health check

`GET /health`

```json
{
  "status": "ok",
  "browser_ready": true
}
```

---

### Structured scraping

`POST /scrape`

```json
{
  "url": "https://example.com",
  "selectors": [
    {
      "name": "title",
      "selector": "h1",
      "required": true
    }
  ]
}
```

---

### Text extraction

`POST /scrape/text`

Returns:

* cleaned page text
* title
* final URL
* optional structured fields

---

## Implementation notes

### Screenshot field

Currently returned as a hex string for simplicity. In a production setup this would typically be:

* Base64 encoded
* stored in object storage (e.g. S3)
* returned via signed URLs

---

### Anti-bot handling

This project keeps things intentionally simple.

In real-world systems this would typically include:

* proxy rotation
* retry strategies
* session/cookie reuse
* rate limiting
* queue-based execution

---

## Possible extensions

* authentication (API keys)
* background job queue (Celery / RQ)
* database persistence
* scheduled scraping
* change detection and alerts
* webhook delivery
* export pipelines (CSV / S3)
* Docker support
* AI / embeddings integration

---

## License

MIT
