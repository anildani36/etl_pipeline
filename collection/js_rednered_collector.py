import logging
from abc import abstractmethod
from pathlib import Path
from typing import Optional

import httpx
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
from pydantic import HttpUrl

from core.interfaces.base_collector import BaseCollector
from models.pipeline_config import PipelineConfig

logger = logging.getLogger(__name__)


class JsRenderedCollector(BaseCollector):
    def __init__(self, config: PipelineConfig):
        self.config: PipelineConfig = config
        self.output_dir: Path = Path(config.collector.output.output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.client = httpx.Client(
            headers=self.config.collector.network.headers,
            timeout=30,
            verify=False  # Check for verify certificate logic
        )

    def collect(self):
        pass

    @abstractmethod
    def download(self, url: HttpUrl):
        pass

    @abstractmethod
    def build_url_list(self, url: HttpUrl) -> list[HttpUrl]:
        pass

    def fetch_response(self, url: HttpUrl) -> Optional[str]:
        """
        Fetch URL response for JavaScript-rendered pages via Playwright (if enabled)

        Args:
            url (HttpUrl): Target URL.

        Returns:
            Optional[str]:
                HTML content as string if successful.
                None if request fails.

        Raises:
            PlaywrightTimeoutError
        """
        try:
            logger.info(f"[JS] Rendering via Playwright: {url}")

            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page()

                response = page.goto(str(url), wait_until="networkidle")

                # Check HTTP status from Playwright response
                if response is None:
                    logger.error(f"[JS] No response object returned for {url}")
                    browser.close()
                    return None

                status_code: int = response.status

                if status_code != 200:
                    logger.warning(
                        f"[JS] Non-200 status {status_code} for {url}"
                    )
                    browser.close()
                    return None

                html: str = page.content()

                browser.close()

                logger.info(f"[JS] Success {status_code} for {url}")
                return html

        except PlaywrightTimeoutError as e:
            logger.exception(f"[JS] Timeout rendering {url}: {e}")

        except Exception as e:
            logger.exception(f"[JS] Unexpected error rendering {url}: {e}")

        return None
