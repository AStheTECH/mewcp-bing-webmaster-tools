"""Crawl group: get_crawl_stats, get_crawl_issues."""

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
    CrawlStatsData,
    CrawlStatsEntry,
    CrawlStatsResult,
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
