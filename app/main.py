from __future__ import annotations

import asyncio
import logging
from contextlib import asynccontextmanager
from typing import Any, Dict, List, Literal, Optional
from urllib.parse import urlparse

from bs4 import BeautifulSoup
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, HttpUrl, field_validator
from playwright.async_api import Browser, BrowserContext, Page, TimeoutError as PlaywrightTimeoutError, async_playwright


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
logger = logging.getLogger("universal_web_scraper_api")


class SelectorRule(BaseModel):
    name: str = Field(..., description="Logical field name in the response payload")
    selector: str = Field(..., description="CSS selector")
    attribute: Optional[str] = Field(
        default=None,
        description="Optional attribute to extract, e.g. href, src, content",
    )
    all: bool = Field(
        default=False,
        description="Return all matches instead of a single value",
    )
    required: bool = Field(
        default=False,
        description="If true and the selector is missing, the request fails",
    )


class ScrapeRequest(BaseModel):
    url: HttpUrl
    wait_for_selector: Optional[str] = Field(default=None)
    selectors: List[SelectorRule] = Field(default_factory=list)
    timeout_ms: int = Field(default=30000, ge=1000, le=120000)
    wait_until: Literal["load", "domcontentloaded", "networkidle", "commit"] = "networkidle"
    use_stealth_headers: bool = True
    block_resources: bool = False
    take_screenshot: bool = False
    screenshot_full_page: bool = True
    return_html: bool = False

    @field_validator("selectors")
    @classmethod
    def validate_unique_names(cls, value: List[SelectorRule]) -> List[SelectorRule]:
        names = [item.name.strip().lower() for item in value]
        if len(names) != len(set(names)):
            raise ValueError("Selector names must be unique")
        return value


class ScrapeResponse(BaseModel):
    url: str
    final_url: str
    title: str
    status_code: Optional[int]
    data: Dict[str, Any]
    screenshot_base64: Optional[str] = None
    html: Optional[str] = None
    metadata: Dict[str, Any]


class HealthResponse(BaseModel):
    status: str
    browser_ready: bool


PLAYWRIGHT = None
BROWSER: Optional[Browser] = None


@asynccontextmanager
async def lifespan(_: FastAPI):
    global PLAYWRIGHT, BROWSER
    PLAYWRIGHT = await async_playwright().start()
    BROWSER = await PLAYWRIGHT.chromium.launch(headless=True)
    logger.info("Playwright browser launched")
    try:
        yield
    finally:
        if BROWSER:
            await BROWSER.close()
        if PLAYWRIGHT:
            await PLAYWRIGHT.stop()
        logger.info("Playwright shutdown complete")


app = FastAPI(
    title="Universal Web Scraper API",
    version="1.0.0",
    description="FastAPI + Playwright API for structured scraping, screenshots, and page extraction.",
    lifespan=lifespan,
)


@app.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    return HealthResponse(status="ok", browser_ready=BROWSER is not None)


@app.post("/scrape", response_model=ScrapeResponse)
async def scrape(payload: ScrapeRequest) -> ScrapeResponse:
    if BROWSER is None:
        raise HTTPException(status_code=503, detail="Browser is not initialized")

    context = await _build_context(BROWSER, payload.use_stealth_headers, payload.block_resources)
    page = await context.new_page()

    try:
        response = await page.goto(
            str(payload.url),
            wait_until=payload.wait_until,
            timeout=payload.timeout_ms,
        )

        if payload.wait_for_selector:
            await page.wait_for_selector(payload.wait_for_selector, timeout=payload.timeout_ms)

        data = await _extract_data(page, payload.selectors)
        screenshot_base64 = None
        html = None

        if payload.take_screenshot:
            shot = await page.screenshot(full_page=payload.screenshot_full_page)
            screenshot_base64 = shot.hex()

        if payload.return_html:
            html = await page.content()

        metadata = {
            "domain": urlparse(str(payload.url)).netloc,
            "selector_count": len(payload.selectors),
            "requested_wait_for_selector": payload.wait_for_selector,
            "resource_blocking": payload.block_resources,
        }

        return ScrapeResponse(
            url=str(payload.url),
            final_url=page.url,
            title=await page.title(),
            status_code=response.status if response else None,
            data=data,
            screenshot_base64=screenshot_base64,
            html=html,
            metadata=metadata,
        )
    except PlaywrightTimeoutError as exc:
        raise HTTPException(status_code=408, detail=f"Navigation or selector wait timed out: {exc}") from exc
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Unhandled scrape error")
        raise HTTPException(status_code=500, detail=f"Unhandled scrape error: {exc}") from exc
    finally:
        await page.close()
        await context.close()


@app.post("/scrape/text")
async def scrape_text(payload: ScrapeRequest) -> Dict[str, Any]:
    """
    Convenience endpoint that returns cleaned page text + optional selector extraction.
    Useful for indexing, RAG ingestion, and lightweight monitoring.
    """
    if BROWSER is None:
        raise HTTPException(status_code=503, detail="Browser is not initialized")

    context = await _build_context(BROWSER, payload.use_stealth_headers, payload.block_resources)
    page = await context.new_page()

    try:
        await page.goto(str(payload.url), wait_until=payload.wait_until, timeout=payload.timeout_ms)
        if payload.wait_for_selector:
            await page.wait_for_selector(payload.wait_for_selector, timeout=payload.timeout_ms)

        html = await page.content()
        soup = BeautifulSoup(html, "html.parser")
        text = " ".join(soup.get_text(separator=" ", strip=True).split())
        extracted = await _extract_data(page, payload.selectors)

        return {
            "url": str(payload.url),
            "final_url": page.url,
            "title": await page.title(),
            "text": text,
            "data": extracted,
            "metadata": {
                "text_length": len(text),
                "selector_count": len(payload.selectors),
            },
        }
    except PlaywrightTimeoutError as exc:
        raise HTTPException(status_code=408, detail=f"Navigation or selector wait timed out: {exc}") from exc
    finally:
        await page.close()
        await context.close()


async def _build_context(browser: Browser, use_stealth_headers: bool, block_resources: bool) -> BrowserContext:
    extra_headers = {}
    user_agent = None

    if use_stealth_headers:
        user_agent = (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/123.0.0.0 Safari/537.36"
        )
        extra_headers = {
            "Accept-Language": "en-US,en;q=0.9",
            "DNT": "1",
            "Upgrade-Insecure-Requests": "1",
        }

    context = await browser.new_context(
        user_agent=user_agent,
        extra_http_headers=extra_headers,
        viewport={"width": 1440, "height": 2200},
        java_script_enabled=True,
    )

    if block_resources:
        await context.route(
            "**/*",
            lambda route: asyncio.create_task(_route_request(route)),
        )

    return context


async def _route_request(route) -> None:
    resource_type = route.request.resource_type
    if resource_type in {"image", "media", "font"}:
        await route.abort()
    else:
        await route.continue_()


async def _extract_data(page: Page, selectors: List[SelectorRule]) -> Dict[str, Any]:
    results: Dict[str, Any] = {}

    for rule in selectors:
        loc = page.locator(rule.selector)
        count = await loc.count()

        if count == 0:
            if rule.required:
                raise HTTPException(
                    status_code=422,
                    detail=f"Required selector not found: {rule.name} -> {rule.selector}",
                )
            results[rule.name] = [] if rule.all else None
            continue

        if rule.all:
            values: List[Any] = []
            for idx in range(count):
                item = loc.nth(idx)
                values.append(await _extract_locator_value(item, rule.attribute))
            results[rule.name] = values
        else:
            results[rule.name] = await _extract_locator_value(loc.first, rule.attribute)

    return results


async def _extract_locator_value(locator, attribute: Optional[str]) -> Any:
    if attribute:
        return await locator.get_attribute(attribute)
    text = await locator.text_content()
    return text.strip() if text else ""
