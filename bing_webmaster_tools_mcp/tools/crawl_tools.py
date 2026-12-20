"""Crawl group: get_crawl_stats, get_crawl_issues, get_crawl_settings, get_fetched_urls,
get_fetched_url_details, fetch_url, save_crawl_settings."""

import logging
from typing import Any

from fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field

from .. import service
from ..config import CONNECT_TIMEOUT, READ_TIMEOUT
from ..logging_utils import ToolLogger
from ..schemas.crawl import (
    CrawlIssueEntry,
    CrawlIssuesData,
    CrawlIssuesResult,
    CrawlSettingsData,
    CrawlSettingsResult,
    CrawlStatsData,
    CrawlStatsEntry,
    CrawlStatsResult,
    FetchedUrlDetailsData,
    FetchedUrlDetailsResult,
    FetchedUrlEntry,
    FetchedUrlsData,
    FetchedUrlsResult,
    FetchUrlResult,
    SaveCrawlSettingsData,
    SaveCrawlSettingsResult,
)
from ._helpers import _err, _handle_request_exc, _upstream_err

logger = logging.getLogger("bing-webmaster-tools-mcp.tools.crawl")

_CRAWL_SETTINGS_TYPE = "CrawlSettings:#Microsoft.Bing.Webmaster.Api"


def register_crawl_tools(mcp: FastMCP) -> None:

    @mcp.tool(
        name="get_crawl_stats",
        description=(
            "Gets daily crawl statistics for a site over the last 6 months (updated daily). "
            "Returns one entry per day with HTTP code counts, crawl errors, crawled pages, "
            "in-index page count and inbound link count; Date is a .NET JSON date string."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=True),
    )
    def get_crawl_stats(
        site_url: str = Field(description="Site URL as registered in Bing Webmaster Tools, e.g. 'http://example.com'."),
    ) -> CrawlStatsResult:
        tlog = ToolLogger(logger, "get_crawl_stats")

        if not site_url or not site_url.strip():
            return _err(CrawlStatsResult, tlog, "VALIDATION_ERROR", "site_url must not be empty", 400)

        try:
            data, status, retry_after = service.api_request(
                "GET", "/GetCrawlStats", params={"siteUrl": site_url},
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
            )
            if 200 <= status < 300:
                items = data or []
                stats = [CrawlStatsEntry(**item) for item in items]
                tlog.success()
                return CrawlStatsResult(
                    success=True, statusCode=status,
                    data=CrawlStatsData(count=len(stats), stats=stats),
                )
            return _upstream_err(CrawlStatsResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(CrawlStatsResult, tlog, exc)

    @mcp.tool(
        name="get_crawl_issues",
        description=(
            "Gets the crawl issues for a site. Returns URLs with their HTTP code, issue code "
            "(Issues, a numeric code of Bing's CrawlIssues enum) and inbound link count; "
            "fixed issues may take a few days to disappear from the list."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=True),
    )
    def get_crawl_issues(
        site_url: str = Field(description="Site URL as registered in Bing Webmaster Tools, e.g. 'http://example.com'."),
    ) -> CrawlIssuesResult:
        tlog = ToolLogger(logger, "get_crawl_issues")

        if not site_url or not site_url.strip():
            return _err(CrawlIssuesResult, tlog, "VALIDATION_ERROR", "site_url must not be empty", 400)

        try:
            data, status, retry_after = service.api_request(
                "GET", "/GetCrawlIssues", params={"siteUrl": site_url},
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
            )
            if 200 <= status < 300:
                items = data or []
                issues = [CrawlIssueEntry(**item) for item in items]
                tlog.success()
                return CrawlIssuesResult(
                    success=True, statusCode=status,
                    data=CrawlIssuesData(count=len(issues), issues=issues),
                )
            return _upstream_err(CrawlIssuesResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(CrawlIssuesResult, tlog, exc)

    @mcp.tool(
        name="get_crawl_settings",
        description=(
            "Gets a site's crawl settings. Returns CrawlBoostAvailable, CrawlBoostEnabled and CrawlRate, "
            "an array of 24 integers whose positions and values Bing does not document."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=True),
    )
    def get_crawl_settings(
        site_url: str = Field(description="Site URL as registered in Bing Webmaster Tools, e.g. 'http://example.com'."),
    ) -> CrawlSettingsResult:
        tlog = ToolLogger(logger, "get_crawl_settings")

        if not site_url or not site_url.strip():
            return _err(CrawlSettingsResult, tlog, "VALIDATION_ERROR", "site_url must not be empty", 400)

        try:
            data, status, retry_after = service.api_request(
                "GET", "/GetCrawlSettings", params={"siteUrl": site_url},
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
            )
            if 200 <= status < 300:
                settings = CrawlSettingsData(**(data or {}))
                tlog.success()
                return CrawlSettingsResult(success=True, statusCode=status, data=settings)
            return _upstream_err(CrawlSettingsResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(CrawlSettingsResult, tlog, exc)

    @mcp.tool(
        name="get_fetched_urls",
        description=(
            "Lists the URLs of a site that the owner asked Bing to fetch with Bing's FetchUrl "
            "method. Returns each entry's Url, Date (a .NET JSON date), Fetched and Expired; "
            "Url is the url input for get_fetched_url_details."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=True),
    )
    def get_fetched_urls(
        site_url: str = Field(description="Site URL as registered in Bing Webmaster Tools, e.g. 'http://example.com'."),
    ) -> FetchedUrlsResult:
        tlog = ToolLogger(logger, "get_fetched_urls")

        if not site_url or not site_url.strip():
            return _err(FetchedUrlsResult, tlog, "VALIDATION_ERROR", "site_url must not be empty", 400)

        try:
            data, status, retry_after = service.api_request(
                "GET", "/GetFetchedUrls", params={"siteUrl": site_url},
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
            )
            if 200 <= status < 300:
                items = data or []
                urls = [FetchedUrlEntry(**item) for item in items]
                tlog.success()
                return FetchedUrlsResult(
                    success=True, statusCode=status,
                    data=FetchedUrlsData(count=len(urls), urls=urls),
                )
            return _upstream_err(FetchedUrlsResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(FetchedUrlsResult, tlog, exc)

    @mcp.tool(
        name="get_fetched_url_details",
        description=(
            "Gets the result of Bing fetching one URL previously requested with Bing's FetchUrl "
            "method. Returns Url, Date (a .NET JSON date), Status, Headers and Document as "
            "strings; Bing does not document the format of Headers or Document."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=True),
    )
    def get_fetched_url_details(
        site_url: str = Field(description="Site URL as registered in Bing Webmaster Tools, e.g. 'http://example.com'."),
        url: str = Field(description="Fetched URL, exactly as returned in get_fetched_urls `Url`, e.g. 'http://example.com/page'."),
    ) -> FetchedUrlDetailsResult:
        tlog = ToolLogger(logger, "get_fetched_url_details")

        if not site_url or not site_url.strip():
            return _err(FetchedUrlDetailsResult, tlog, "VALIDATION_ERROR", "site_url must not be empty", 400)
        if not url or not url.strip():
            return _err(FetchedUrlDetailsResult, tlog, "VALIDATION_ERROR", "url must not be empty", 400)

        try:
            data, status, retry_after = service.api_request(
                "GET", "/GetFetchedUrlDetails", params={"siteUrl": site_url, "url": url},
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
            )
            if 200 <= status < 300:
                details = FetchedUrlDetailsData(**(data or {}))
                tlog.success()
                return FetchedUrlDetailsResult(success=True, statusCode=status, data=details)
            return _upstream_err(FetchedUrlDetailsResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(FetchedUrlDetailsResult, tlog, exc)

    @mcp.tool(
        name="fetch_url",
        description=(
            "Asks Bing to fetch one URL of a site and returns no data; read the fetch result "
            "afterwards with `get_fetched_urls` and `get_fetched_url_details`."
        ),
        annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=False, openWorldHint=True),
    )
    def fetch_url(
        site_url: str = Field(description="Site URL as registered in Bing Webmaster Tools, e.g. `http://example.com`."),
        url: str = Field(description="Full URL on that site for Bing to fetch, e.g. `http://example.com/page`."),
    ) -> FetchUrlResult:
        tlog = ToolLogger(logger, "fetch_url")

        if not site_url or not site_url.strip():
            return _err(FetchUrlResult, tlog, "VALIDATION_ERROR", "site_url must not be empty", 400)
        if not url or not url.strip():
            return _err(FetchUrlResult, tlog, "VALIDATION_ERROR", "url must not be empty", 400)

        try:
            data, status, retry_after = service.api_request(
                "POST", "/FetchUrl", body={"siteUrl": site_url, "url": url},
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
            )
            if 200 <= status < 300:
                tlog.success()
                return FetchUrlResult(success=True, statusCode=status)
            return _upstream_err(FetchUrlResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(FetchUrlResult, tlog, exc)

    @mcp.tool(
        name="save_crawl_settings",
        description=(
            "Saves a site's crawl settings (CrawlBoostAvailable, CrawlBoostEnabled and CrawlRate, an "
            "array of 24 integers whose positions and valid values Bing does not document) and returns "
            "`before` and `after`, the settings read from `get_crawl_settings` just before and after "
            "the save (`after` is null if that re-read fails). Bing does not say whether omitted fields "
            "keep their value, so call `get_crawl_settings` first and send back the whole object with "
            "only the intended change."
        ),
        annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=False, openWorldHint=True),
    )
    def save_crawl_settings(
        site_url: str = Field(description="Site URL as registered in Bing Webmaster Tools, e.g. `http://example.com`."),
        crawl_settings: dict[str, Any] = Field(
            description="CrawlSettings object with `CrawlBoostAvailable` (bool), `CrawlBoostEnabled` (bool) "
                        "and `CrawlRate` (array of exactly 24 integers; position/value meanings and valid "
                        "ranges not documented). Take the object returned by `get_crawl_settings`, change "
                        "only the intended field, and send the whole object back. The "
                        "`__type` hint `CrawlSettings:#Microsoft.Bing.Webmaster.Api` is added if omitted."
        ),
    ) -> SaveCrawlSettingsResult:
        tlog = ToolLogger(logger, "save_crawl_settings")

        if not site_url or not site_url.strip():
            return _err(SaveCrawlSettingsResult, tlog, "VALIDATION_ERROR", "site_url must not be empty", 400)
        if not isinstance(crawl_settings, dict) or not crawl_settings:
            return _err(SaveCrawlSettingsResult, tlog, "VALIDATION_ERROR",
                        "crawl_settings must be a non-empty object", 400)
        if "CrawlRate" in crawl_settings:
            rate = crawl_settings["CrawlRate"]
            if (not isinstance(rate, list) or len(rate) != 24
                    or any(isinstance(v, bool) or not isinstance(v, int) for v in rate)):
                return _err(SaveCrawlSettingsResult, tlog, "VALIDATION_ERROR",
                            "crawl_settings.CrawlRate must be a list of 24 integers", 400)

        # Microsoft's sample sends the .NET type hint as the first key.
        body_settings = (
            crawl_settings if "__type" in crawl_settings
            else {"__type": _CRAWL_SETTINGS_TYPE, **crawl_settings}
        )

        try:
            # Pre-read: current crawl settings.
            current, status, retry_after = service.api_request(
                "GET", "/GetCrawlSettings", params={"siteUrl": site_url},
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
            )
            if not (200 <= status < 300):
                return _upstream_err(SaveCrawlSettingsResult, tlog, status, current, retry_after)
            before = CrawlSettingsData(**current) if isinstance(current, dict) else None

            data, status, retry_after = service.api_request(
                "POST", "/SaveCrawlSettings",
                body={"siteUrl": site_url, "crawlSettings": body_settings},
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
            )
            if not (200 <= status < 300):
                return _upstream_err(SaveCrawlSettingsResult, tlog, status, data, retry_after)

            # Post-read: the save already succeeded, so a failed re-read yields after=None, not an error.
            after = None
            try:
                saved, status_after, _ = service.api_request(
                    "GET", "/GetCrawlSettings", params={"siteUrl": site_url},
                    timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
                )
                if 200 <= status_after < 300 and isinstance(saved, dict):
                    after = CrawlSettingsData(**saved)
            except Exception as exc:
                logger.warning("save_crawl_settings: post-save GetCrawlSettings failed (%s)",
                               type(exc).__name__)

            tlog.success()
            return SaveCrawlSettingsResult(
                success=True, statusCode=status,
                data=SaveCrawlSettingsData(before=before, after=after),
            )
        except Exception as exc:
            return _handle_request_exc(SaveCrawlSettingsResult, tlog, exc)
