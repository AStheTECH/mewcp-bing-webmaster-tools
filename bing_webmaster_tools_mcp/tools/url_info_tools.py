"""url_info group: get_url_info, get_url_traffic_info, get_children_url_info, get_children_url_traffic_info"""

import logging

from fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field

from .. import service
from ..config import CONNECT_TIMEOUT, READ_TIMEOUT
from ..logging_utils import ToolLogger
from ..schemas.url_info import (
    ChildrenUrlInfoData,
    ChildrenUrlInfoListData,
    ChildrenUrlInfoResult,
    ChildrenUrlTrafficInfoData,
    ChildrenUrlTrafficInfoListData,
    ChildrenUrlTrafficInfoResult,
    UrlInfoData,
    UrlInfoResult,
    UrlTrafficInfoData,
    UrlTrafficInfoResult,
)
from ._helpers import _err, _handle_request_exc, _upstream_err

logger = logging.getLogger("bing-webmaster-tools-mcp.tools.url_info")

# .NET type hint Bing's WCF endpoint expects on the FilterProperties object; it must be the first key.
_FILTER_PROPERTIES_TYPE = "FilterProperties:#Microsoft.Bing.Webmaster.Api"


def register_url_info_tools(mcp: FastMCP) -> None:

    @mcp.tool(
        name="get_url_info",
        description=(
            "Returns Bing index details for a single page of a verified site: anchor count, discovery date, "
            "document size, HTTP status, whether it is a page, last crawled date, total child URL count, and URL. "
            "Prefix `url` with `domain:` (e.g. `domain:bing.com`) to get domain-level information instead."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=True),
    )
    def get_url_info(
        site_url: str = Field(description="Site URL as registered in Bing Webmaster Tools, e.g. `http://example.com`."),
        url: str = Field(
            description=(
                "The page URL to get index details for. Prefix with `domain:` (e.g. `domain:bing.com`) "
                "to get information for a whole domain."
            )
        ),
    ) -> UrlInfoResult:
        tlog = ToolLogger(logger, "get_url_info")

        # VALIDATION_ERROR guards — before the try block
        if not site_url or not site_url.strip():
            return _err(UrlInfoResult, tlog, "VALIDATION_ERROR", "site_url must not be empty", 400)
        if not url or not url.strip():
            return _err(UrlInfoResult, tlog, "VALIDATION_ERROR", "url must not be empty", 400)

        try:
            data, status, retry_after = service.api_request(
                "GET", "/GetUrlInfo",
                params={"siteUrl": site_url, "url": url},
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
            )
            if 200 <= status < 300:
                tlog.success()
                return UrlInfoResult(success=True, statusCode=status, data=UrlInfoData.model_validate(data))
            return _upstream_err(UrlInfoResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(UrlInfoResult, tlog, exc)

    @mcp.tool(
        name="get_url_traffic_info",
        description=(
            "Returns Bing click and impression totals for a single page of a verified site, along with the URL "
            "and whether it is a page. Prefix `url` with `domain:` (e.g. `domain:bing.com`) to get domain-level totals instead."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=True),
    )
    def get_url_traffic_info(
        site_url: str = Field(description="Site URL as registered in Bing Webmaster Tools, e.g. `http://example.com`."),
        url: str = Field(
            description=(
                "The page URL to get traffic totals for. Prefix with `domain:` (e.g. `domain:bing.com`) "
                "to get information for a whole domain."
            )
        ),
    ) -> UrlTrafficInfoResult:
        tlog = ToolLogger(logger, "get_url_traffic_info")

        # VALIDATION_ERROR guards — before the try block
        if not site_url or not site_url.strip():
            return _err(UrlTrafficInfoResult, tlog, "VALIDATION_ERROR", "site_url must not be empty", 400)
        if not url or not url.strip():
            return _err(UrlTrafficInfoResult, tlog, "VALIDATION_ERROR", "url must not be empty", 400)

        try:
            data, status, retry_after = service.api_request(
                "GET", "/GetUrlTrafficInfo",
                params={"siteUrl": site_url, "url": url},
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
            )
            if 200 <= status < 300:
                tlog.success()
                return UrlTrafficInfoResult(success=True, statusCode=status, data=UrlTrafficInfoData.model_validate(data))
            return _upstream_err(UrlTrafficInfoResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(UrlTrafficInfoResult, tlog, exc)

    @mcp.tool(
        name="get_children_url_info",
        description=(
            "Returns Bing index details (anchor count, discovery and last crawled dates, document size, HTTP status, "
            "child URL count) for the pages and directories under a URL of a verified site, one result page at a time. "
            "Read-only despite using POST; to get every child, call with page 0, 1, 2, ... until an empty list is returned."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=True),
    )
    def get_children_url_info(
        site_url: str = Field(description="Site URL as registered in Bing Webmaster Tools, e.g. `http://example.com`."),
        url: str = Field(
            description=(
                "The directory URL whose child pages and directories to list. Prefix with `domain:` "
                "(e.g. `domain:bing.com`) to get information for a whole domain."
            )
        ),
        page: int = Field(
            default=0,
            description="Zero-based result page (0–65535). Defaults to 0; increase until an empty list is returned.",
        ),
        filter_properties: dict | None = Field(
            default=None,
            description=(
                "Optional FilterProperties object with integer keys `CrawlDateFilter`, `DiscoveredDateFilter`, "
                "`DocFlagsFilters` and `HttpCodeFilters`, e.g. `{\"CrawlDateFilter\": 1}`. Microsoft does not document "
                "what the values mean. Omit to send an empty FilterProperties object (no filtering)."
            ),
        ),
    ) -> ChildrenUrlInfoResult:
        tlog = ToolLogger(logger, "get_children_url_info")

        # VALIDATION_ERROR guards — before the try block
        if not site_url or not site_url.strip():
            return _err(ChildrenUrlInfoResult, tlog, "VALIDATION_ERROR", "site_url must not be empty", 400)
        if not url or not url.strip():
            return _err(ChildrenUrlInfoResult, tlog, "VALIDATION_ERROR", "url must not be empty", 400)
        if page < 0 or page > 65535:
            return _err(ChildrenUrlInfoResult, tlog, "VALIDATION_ERROR", "page must be 0–65535", 400)

        filters = filter_properties or {}
        filter_body = {
            "__type": filters.get("__type", _FILTER_PROPERTIES_TYPE),
            **{k: v for k, v in filters.items() if k != "__type"},
        }

        try:
            data, status, retry_after = service.api_request(
                "POST", "/GetChildrenUrlInfo",
                body={"siteUrl": site_url, "url": url, "page": page, "filterProperties": filter_body},
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
            )
            if 200 <= status < 300:
                urls = [ChildrenUrlInfoData.model_validate(row) for row in (data if isinstance(data, list) else [])]
                tlog.success()
                return ChildrenUrlInfoResult(
                    success=True, statusCode=status,
                    data=ChildrenUrlInfoListData(count=len(urls), urls=urls),
                )
            return _upstream_err(ChildrenUrlInfoResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(ChildrenUrlInfoResult, tlog, exc)

    @mcp.tool(
        name="get_children_url_traffic_info",
        description=(
            "Returns Bing click and impression totals for the pages and directories under a URL of a verified site, "
            "with each child's URL and whether it is a page, one result page at a time."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=True),
    )
    def get_children_url_traffic_info(
        site_url: str = Field(description="Site URL as registered in Bing Webmaster Tools, e.g. `http://example.com`."),
        url: str = Field(description="The directory URL whose child pages and directories to get traffic totals for, e.g. `example.com`."),
        page: int = Field(default=0, description="Zero-based result page (0–65535). Defaults to 0."),
    ) -> ChildrenUrlTrafficInfoResult:
        tlog = ToolLogger(logger, "get_children_url_traffic_info")

        # VALIDATION_ERROR guards — before the try block
        if not site_url or not site_url.strip():
            return _err(ChildrenUrlTrafficInfoResult, tlog, "VALIDATION_ERROR", "site_url must not be empty", 400)
        if not url or not url.strip():
            return _err(ChildrenUrlTrafficInfoResult, tlog, "VALIDATION_ERROR", "url must not be empty", 400)
        if page < 0 or page > 65535:
            return _err(ChildrenUrlTrafficInfoResult, tlog, "VALIDATION_ERROR", "page must be 0–65535", 400)

        try:
            data, status, retry_after = service.api_request(
                "GET", "/GetChildrenUrlTrafficInfo",
                params={"siteUrl": site_url, "url": url, "page": page},
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
            )
            if 200 <= status < 300:
                urls = [ChildrenUrlTrafficInfoData.model_validate(row) for row in (data if isinstance(data, list) else [])]
                tlog.success()
                return ChildrenUrlTrafficInfoResult(
                    success=True, statusCode=status,
                    data=ChildrenUrlTrafficInfoListData(count=len(urls), urls=urls),
                )
            return _upstream_err(ChildrenUrlTrafficInfoResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(ChildrenUrlTrafficInfoResult, tlog, exc)
