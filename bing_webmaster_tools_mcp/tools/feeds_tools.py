"""Feeds group: get_feeds, submit_feed, remove_feed, get_feed_details."""

import logging

from fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field

from .. import service
from ..config import CONNECT_TIMEOUT, READ_TIMEOUT
from ..logging_utils import ToolLogger
from ..schemas.feeds import (
    FeedData,
    FeedDetailsData,
    FeedDetailsResult,
    GetFeedsData,
    GetFeedsResult,
    RemoveFeedResult,
    SubmitFeedResult,
)
from ._helpers import _err, _handle_request_exc, _upstream_err

logger = logging.getLogger("bing-webmaster-tools-mcp.tools.feeds")


def register_feeds_tools(mcp: FastMCP) -> None:

    @mcp.tool(
        name="get_feeds",
        description=(
            "Lists all top-level feeds (sitemaps) submitted for a site. "
            "Returns each feed's Url, Type, Status, Compressed, FileSize, UrlCount, "
            "LastCrawled and Submitted; dates are .NET JSON dates, and Url is the feed_url "
            "that remove_feed expects."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=True),
    )
    def get_feeds(
        site_url: str = Field(description="Site URL as registered in Bing Webmaster Tools, e.g. `http://example.com`."),
    ) -> GetFeedsResult:
        tlog = ToolLogger(logger, "get_feeds")

        if not site_url or not site_url.strip():
            return _err(GetFeedsResult, tlog, "VALIDATION_ERROR", "site_url is required", 400)

        try:
            data, status, retry_after = service.api_request(
                "GET", "/GetFeeds", params={"siteUrl": site_url},
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
            )
            if 200 <= status < 300:
                feeds = [FeedData(**item) for item in (data or [])]
                tlog.success()
                return GetFeedsResult(
                    success=True, statusCode=status,
                    data=GetFeedsData(count=len(feeds), feeds=feeds),
                )
            return _upstream_err(GetFeedsResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(GetFeedsResult, tlog, exc)

    @mcp.tool(
        name="submit_feed",
        description=(
            "Submits a feed URL for a site to Bing. "
            "Supported formats are Sitemap, RSS 2.0, Atom 0.3, Atom 1.0 and text files; "
            "returns no data beyond success or failure."
        ),
        annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=False, openWorldHint=True),
    )
    def submit_feed(
        site_url: str = Field(description="Site URL as registered in Bing Webmaster Tools, e.g. `http://example.com`."),
        feed_url: str = Field(description="Full URL of the feed or sitemap to submit, e.g. `http://example.com/sitemap.xml`."),
    ) -> SubmitFeedResult:
        tlog = ToolLogger(logger, "submit_feed")

        if not site_url or not site_url.strip():
            return _err(SubmitFeedResult, tlog, "VALIDATION_ERROR", "site_url is required", 400)
        if not feed_url or not feed_url.strip():
            return _err(SubmitFeedResult, tlog, "VALIDATION_ERROR", "feed_url is required", 400)

        try:
            data, status, retry_after = service.api_request(
                "POST", "/SubmitFeed", body={"siteUrl": site_url, "feedUrl": feed_url},
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
            )
            if 200 <= status < 300:
                tlog.success()
                return SubmitFeedResult(success=True, statusCode=status)
            return _upstream_err(SubmitFeedResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(SubmitFeedResult, tlog, exc)

    @mcp.tool(
        name="remove_feed",
        description=(
            "DESTRUCTIVE — REQUIRES EXPLICIT USER CONFIRMATION BEFORE CALLING. "
            "Removes an existing feed (sitemap) from a site in Bing Webmaster Tools. "
            "This action cannot be undone through this server — the feed registration is lost "
            "and must be re-submitted with submit_feed to restore it. "
            "The feed_url must be a Url value returned by get_feeds. "
            "NEVER call this tool autonomously or as part of an automated flow. "
            "You MUST stop, tell the user exactly which feed will be removed from which site, "
            "and wait for their explicit written confirmation before proceeding."
        ),
        annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=True, openWorldHint=True),
    )
    def remove_feed(
        site_url: str = Field(description="Site URL as registered in Bing Webmaster Tools, e.g. `http://example.com`."),
        feed_url: str = Field(description="URL of the feed or sitemap to remove, exactly as returned in get_feeds `Url`."),
    ) -> RemoveFeedResult:
        tlog = ToolLogger(logger, "remove_feed")

        if not site_url or not site_url.strip():
            return _err(RemoveFeedResult, tlog, "VALIDATION_ERROR", "site_url is required", 400)
        if not feed_url or not feed_url.strip():
            return _err(RemoveFeedResult, tlog, "VALIDATION_ERROR", "feed_url is required", 400)

        try:
            data, status, retry_after = service.api_request(
                "POST", "/RemoveFeed", body={"siteUrl": site_url, "feedUrl": feed_url},
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
            )
            if 200 <= status < 300:
                tlog.success()
                return RemoveFeedResult(success=True, statusCode=status)
            return _upstream_err(RemoveFeedResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(RemoveFeedResult, tlog, exc)

    @mcp.tool(
        name="get_feed_details",
        description=(
            "Lists the child feeds of a sitemap index submitted for a site; feed_url must be a "
            "sitemap index Url returned by get_feeds. Returns each child feed's Url, Type, Status, "
            "Compressed, FileSize, UrlCount, LastCrawled and Submitted; dates are .NET JSON dates."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=True),
    )
    def get_feed_details(
        site_url: str = Field(description="Site URL as registered in Bing Webmaster Tools, e.g. `http://example.com`."),
        feed_url: str = Field(description="URL of a sitemap index, exactly as returned in get_feeds `Url`, e.g. `http://example.com/sitemap.xml`."),
    ) -> FeedDetailsResult:
        tlog = ToolLogger(logger, "get_feed_details")

        if not site_url or not site_url.strip():
            return _err(FeedDetailsResult, tlog, "VALIDATION_ERROR", "site_url is required", 400)
        if not feed_url or not feed_url.strip():
            return _err(FeedDetailsResult, tlog, "VALIDATION_ERROR", "feed_url is required", 400)

        try:
            data, status, retry_after = service.api_request(
                "GET", "/GetFeedDetails", params={"siteUrl": site_url, "feedUrl": feed_url},
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
            )
            if 200 <= status < 300:
                feeds = [FeedData(**item) for item in (data or [])]
                tlog.success()
                return FeedDetailsResult(
                    success=True, statusCode=status,
                    data=FeedDetailsData(count=len(feeds), feeds=feeds),
                )
            return _upstream_err(FeedDetailsResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(FeedDetailsResult, tlog, exc)
