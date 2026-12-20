"""Crawl group: get_crawl_stats, get_crawl_issues, get_crawl_settings, get_fetched_urls,
get_fetched_url_details."""

import logging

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
)
from ._helpers import _err, _handle_request_exc, _upstream_err

logger = logging.getLogger("bing-webmaster-tools-mcp.tools.crawl")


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
