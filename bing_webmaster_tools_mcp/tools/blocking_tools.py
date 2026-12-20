"""Blocking group: get_blocked_urls."""

import logging

from fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field

from .. import service
from ..config import CONNECT_TIMEOUT, READ_TIMEOUT
from ..logging_utils import ToolLogger
from ..schemas.blocking import BlockedUrlEntry, BlockedUrlsData, BlockedUrlsResult
from ._helpers import _err, _handle_request_exc, _upstream_err

logger = logging.getLogger("bing-webmaster-tools-mcp.tools.blocking")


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
