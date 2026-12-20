"""Blocking group: get_blocked_urls, add_blocked_url, remove_blocked_url, add_page_preview_block,
remove_page_preview_block, get_active_page_preview_blocks."""

import logging
from typing import Any

from fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field

from .. import service
from ..config import CONNECT_TIMEOUT, READ_TIMEOUT
from ..logging_utils import ToolLogger
from ..schemas.blocking import (
    AddBlockedUrlResult,
    AddPagePreviewBlockResult,
    BlockedUrlEntry,
    BlockedUrlsData,
    BlockedUrlsResult,
    PagePreviewBlockEntry,
    PagePreviewBlocksData,
    PagePreviewBlocksResult,
    RemoveBlockedUrlResult,
    RemovePagePreviewBlockResult,
)
from ._helpers import _err, _handle_request_exc, _upstream_err

logger = logging.getLogger("bing-webmaster-tools-mcp.tools.blocking")

_BLOCKED_URL_TYPE = "BlockedUrl:#Microsoft.Bing.Webmaster.Api"

# BlockReason values with known names (live probe 2026-12-20; Microsoft documents none).
_KNOWN_BLOCK_REASONS = (0, 1, 2)


def _blocked_url_error(blocked_url: Any) -> str | None:
    """Return a validation message for a BlockedUrl object, or None if it is acceptable."""
    if not isinstance(blocked_url, dict) or not blocked_url:
        return "blocked_url must be a non-empty object"
    url = blocked_url.get("Url")
    if not isinstance(url, str) or not url.strip():
        return "blocked_url.Url must be a non-empty string"
    for key in ("EntityType", "RequestType"):
        if key in blocked_url:
            value = blocked_url[key]
            if isinstance(value, bool) or not isinstance(value, int) or value not in (0, 1):
                return f"blocked_url.{key} must be 0 or 1"
    return None


def _with_blocked_url_type(blocked_url: dict[str, Any]) -> dict[str, Any]:
    """Add the .NET type hint as the first key if missing (both Microsoft samples send it first)."""
    if "__type" in blocked_url:
        return blocked_url
    return {"__type": _BLOCKED_URL_TYPE, **blocked_url}


def register_blocking_tools(mcp: FastMCP) -> None:

    @mcp.tool(
        name="get_blocked_urls",
        description=(
            "Gets the pages and directories blocked from Bing search results for a site. "
            "Returns one entry per block with Url, EntityType (0 = page, 1 = directory), "
            "RequestType (0 = cache only, 1 = full removal), DaysToExpire and Date "
            "(a .NET JSON date string)."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=True),
    )
    def get_blocked_urls(
        site_url: str = Field(description="Site URL as registered in Bing Webmaster Tools, e.g. 'http://example.com'."),
    ) -> BlockedUrlsResult:
        tlog = ToolLogger(logger, "get_blocked_urls")

        if not site_url or not site_url.strip():
            return _err(BlockedUrlsResult, tlog, "VALIDATION_ERROR", "site_url must not be empty", 400)

        try:
            data, status, retry_after = service.api_request(
                "GET", "/GetBlockedUrls", params={"siteUrl": site_url},
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
            )
            if 200 <= status < 300:
                items = data or []
                blocked = [BlockedUrlEntry(**item) for item in items]
                tlog.success()
                return BlockedUrlsResult(
                    success=True, statusCode=status,
                    data=BlockedUrlsData(count=len(blocked), blocked_urls=blocked),
                )
            return _upstream_err(BlockedUrlsResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(BlockedUrlsResult, tlog, exc)

    @mcp.tool(
        name="add_blocked_url",
        description=(
            "Blocks a page or directory of a site from Bing and returns no data. "
            "In `blocked_url`, `EntityType` says what is blocked (Page=0, Directory=1) and "
            "`RequestType` how (CacheOnly=0, FullRemoval=1); Microsoft does not describe these "
            "options. Bing sets the block's `Date` and `DaysToExpire` itself (90 days in a test). "
            "List current blocks with `get_blocked_urls`."
        ),
        annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=False, openWorldHint=True),
    )
    def add_blocked_url(
        site_url: str = Field(description="Site URL as registered in Bing Webmaster Tools, e.g. `http://example.com`."),
        blocked_url: dict[str, Any] = Field(
            description="BlockedUrl object with `Url` (required, non-empty string: page or directory URL, e.g. "
                        "`http://example.com/url1` or `http://example.com/directory1/`), `EntityType` "
                        "(integer: Page=0, Directory=1) and `RequestType` (integer: CacheOnly=0, "
                        "FullRemoval=1). `Date` and `DaysToExpire` are optional: Bing sets both itself "
                        "when they are left out. The `__type` hint `BlockedUrl:#Microsoft.Bing.Webmaster.Api` is "
                        "added as the first key if omitted; otherwise sent to Bing exactly as given."
        ),
    ) -> AddBlockedUrlResult:
        tlog = ToolLogger(logger, "add_blocked_url")

        if not site_url or not site_url.strip():
            return _err(AddBlockedUrlResult, tlog, "VALIDATION_ERROR", "site_url must not be empty", 400)
        problem = _blocked_url_error(blocked_url)
        if problem:
            return _err(AddBlockedUrlResult, tlog, "VALIDATION_ERROR", problem, 400)

        try:
            data, status, retry_after = service.api_request(
                "POST", "/AddBlockedUrl",
                body={"siteUrl": site_url, "blockedUrl": _with_blocked_url_type(blocked_url)},
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
            )
            if 200 <= status < 300:
                tlog.success()
                return AddBlockedUrlResult(success=True, statusCode=status)
            return _upstream_err(AddBlockedUrlResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(AddBlockedUrlResult, tlog, exc)

    @mcp.tool(
        name="remove_blocked_url",
        description=(
            "DESTRUCTIVE — REQUIRES EXPLICIT USER CONFIRMATION BEFORE CALLING. "
            "Unblocks a page or directory of a site in Bing Webmaster Tools and returns no data. "
            "This action cannot be undone through this server — the block is lost and must be "
            "re-added with `add_blocked_url` to restore it. "
            "Take the entry from `get_blocked_urls` and pass it unchanged as `blocked_url`; "
            "how Bing matches the entry to remove is not documented, so pass all its fields "
            "`Url`, `EntityType`, `RequestType`, `Date` and `DaysToExpire`. "
            "NEVER call this tool autonomously or as part of an automated flow. "
            "You MUST stop, tell the user exactly which blocked URL (Url, EntityType and RequestType) "
            "will be unblocked on which site, and wait for their explicit written confirmation "
            "before proceeding."
        ),
        annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=True, openWorldHint=True),
    )
    def remove_blocked_url(
        site_url: str = Field(description="Site URL as registered in Bing Webmaster Tools, e.g. `http://example.com`."),
        blocked_url: dict[str, Any] = Field(
            description="Blocked URL to remove: one entry exactly as returned by get_blocked_urls, with "
                        "`Url` (non-empty string), `EntityType` (integer: Page=0, Directory=1), "
                        "`RequestType` (integer: CacheOnly=0, FullRemoval=1), `Date` (.NET JSON date) and "
                        "`DaysToExpire` (integer). Microsoft does not state whether Bing matches on Url "
                        "only or on Url + EntityType + RequestType. The `__type` hint "
                        "`BlockedUrl:#Microsoft.Bing.Webmaster.Api` is added as the first key if omitted; "
                        "otherwise sent to Bing exactly as given."
        ),
    ) -> RemoveBlockedUrlResult:
        tlog = ToolLogger(logger, "remove_blocked_url")

        if not site_url or not site_url.strip():
            return _err(RemoveBlockedUrlResult, tlog, "VALIDATION_ERROR", "site_url must not be empty", 400)
        problem = _blocked_url_error(blocked_url)
        if problem:
            return _err(RemoveBlockedUrlResult, tlog, "VALIDATION_ERROR", problem, 400)

        try:
            data, status, retry_after = service.api_request(
                "POST", "/RemoveBlockedUrl",
                body={"siteUrl": site_url, "blockedUrl": _with_blocked_url_type(blocked_url)},
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
            )
            if 200 <= status < 300:
                tlog.success()
                return RemoveBlockedUrlResult(success=True, statusCode=status)
            return _upstream_err(RemoveBlockedUrlResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(RemoveBlockedUrlResult, tlog, exc)

    @mcp.tool(
        name="add_page_preview_block",
        description=(
            "Blocks Bing from showing a page preview for one URL of a site, with a reason "
            "(Unknown=0, ContentNeedsToBeRemoved=1, PoorQualityAndIncorrect=2), and returns no data; "
            "Microsoft does not describe the block's effect or duration. List active blocks with "
            "`get_active_page_preview_blocks`."
        ),
        annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=False, openWorldHint=True),
    )
    def add_page_preview_block(
        site_url: str = Field(description="Site URL as registered in Bing Webmaster Tools, e.g. `http://example.com`."),
        url: str = Field(description="Full URL of the page whose preview to block, e.g. `http://example.com/page1`."),
        reason: int = Field(
            description="Reason code as an integer: 0 = Unknown, 1 = ContentNeedsToBeRemoved, "
                        "2 = PoorQualityAndIncorrect. These are the only values with known names "
                        "(Microsoft documents none), so only 0, 1 and 2 are accepted."
        ),
    ) -> AddPagePreviewBlockResult:
        tlog = ToolLogger(logger, "add_page_preview_block")

        if not site_url or not site_url.strip():
            return _err(AddPagePreviewBlockResult, tlog, "VALIDATION_ERROR", "site_url must not be empty", 400)
        if not url or not url.strip():
            return _err(AddPagePreviewBlockResult, tlog, "VALIDATION_ERROR", "url must not be empty", 400)
        if isinstance(reason, bool) or reason not in _KNOWN_BLOCK_REASONS:
            return _err(AddPagePreviewBlockResult, tlog, "VALIDATION_ERROR", "reason must be 0, 1 or 2", 400)

        try:
            data, status, retry_after = service.api_request(
                "POST", "/AddPagePreviewBlock",
                body={"siteUrl": site_url, "url": url, "reason": int(reason)},
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
            )
            if 200 <= status < 300:
                tlog.success()
                return AddPagePreviewBlockResult(success=True, statusCode=status)
            return _upstream_err(AddPagePreviewBlockResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(AddPagePreviewBlockResult, tlog, exc)

    @mcp.tool(
        name="remove_page_preview_block",
        description=(
            "DESTRUCTIVE — REQUIRES EXPLICIT USER CONFIRMATION BEFORE CALLING. "
            "Removes the page preview block from one URL of a site in Bing Webmaster Tools and "
            "returns no data. "
            "This action cannot be undone through this server — the block and its reason are lost "
            "and must be re-added with `add_page_preview_block` to restore it. "
            "Take the `Url` from `get_active_page_preview_blocks` and pass it exactly. "
            "NEVER call this tool autonomously or as part of an automated flow. "
            "You MUST stop, tell the user exactly which URL's preview block will be removed from "
            "which site, and wait for their explicit written confirmation before proceeding."
        ),
        annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=True, openWorldHint=True),
    )
    def remove_page_preview_block(
        site_url: str = Field(description="Site URL as registered in Bing Webmaster Tools, e.g. `http://example.com`."),
        url: str = Field(
            description="Page URL whose preview block to remove, exactly as returned in "
                        "get_active_page_preview_blocks `Url`."
        ),
    ) -> RemovePagePreviewBlockResult:
        tlog = ToolLogger(logger, "remove_page_preview_block")

        if not site_url or not site_url.strip():
            return _err(RemovePagePreviewBlockResult, tlog, "VALIDATION_ERROR", "site_url must not be empty", 400)
        if not url or not url.strip():
            return _err(RemovePagePreviewBlockResult, tlog, "VALIDATION_ERROR", "url must not be empty", 400)

        try:
            data, status, retry_after = service.api_request(
                "POST", "/RemovePagePreviewBlock",
                body={"siteUrl": site_url, "url": url},
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
            )
            if 200 <= status < 300:
                tlog.success()
                return RemovePagePreviewBlockResult(success=True, statusCode=status)
            return _upstream_err(RemovePagePreviewBlockResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(RemovePagePreviewBlockResult, tlog, exc)

    @mcp.tool(
        name="get_active_page_preview_blocks",
        description=(
            "Gets the site's active page preview blocks. Returns one entry per block with Url, "
            "SiteUrl, BlockReason (the reason number), Reason (its name, or the number as text when "
            "it has no name), Action and RefreshReason (meanings not documented), SubmitDate "
            "(a .NET JSON date string) and UserId."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=True),
    )
    def get_active_page_preview_blocks(
        site_url: str = Field(description="Site URL as registered in Bing Webmaster Tools, e.g. 'http://example.com'."),
    ) -> PagePreviewBlocksResult:
        tlog = ToolLogger(logger, "get_active_page_preview_blocks")

        if not site_url or not site_url.strip():
            return _err(PagePreviewBlocksResult, tlog, "VALIDATION_ERROR", "site_url must not be empty", 400)

        try:
            data, status, retry_after = service.api_request(
                "GET", "/GetActivePagePreviewBlocks", params={"siteUrl": site_url},
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
            )
            if 200 <= status < 300:
                items = data or []
                blocks = [PagePreviewBlockEntry(**item) for item in items]
                tlog.success()
                return PagePreviewBlocksResult(
                    success=True, statusCode=status,
                    data=PagePreviewBlocksData(count=len(blocks), blocks=blocks),
                )
            return _upstream_err(PagePreviewBlocksResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(PagePreviewBlocksResult, tlog, exc)
