"""Links group: get_link_counts, get_url_links."""

import logging

from fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field

from .. import service
from ..config import CONNECT_TIMEOUT, READ_TIMEOUT
from ..logging_utils import ToolLogger
from ..schemas.links import (
    LinkCountEntry,
    LinkCountsData,
    LinkCountsResult,
    LinkDetailEntry,
    UrlLinksData,
    UrlLinksResult,
)
from ._helpers import _err, _handle_request_exc, _upstream_err

logger = logging.getLogger("bing-webmaster-tools-mcp.tools.links")

_SITE_URL_DESC = "Site URL as registered in Bing Webmaster Tools, e.g. `http://example.com`."
_PAGE_DESC = (
    "Optional zero-based result page (0–32767); defaults to 0. Request further pages while "
    "`page` is less than the TotalPages returned."
)
_PAGE_MAX = 32767  # Bing types `page` as Int16


def register_links_tools(mcp: FastMCP) -> None:

    @mcp.tool(
        name="get_link_counts",
        description=(
            "Gets one page of the site's pages that have inbound links, returning each page Url "
            "with its inbound link Count plus TotalPages. Paging starts at page 0; request further "
            "pages while page is less than TotalPages."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=True),
    )
    def get_link_counts(
        site_url: str = Field(description=_SITE_URL_DESC),
        page: int = Field(default=0, description=_PAGE_DESC),
    ) -> LinkCountsResult:
        tlog = ToolLogger(logger, "get_link_counts")

        # VALIDATION_ERROR guards — before the try block
        if not site_url or not site_url.strip():
            return _err(LinkCountsResult, tlog, "VALIDATION_ERROR", "site_url must not be empty", 400)
        if page < 0 or page > _PAGE_MAX:
            return _err(LinkCountsResult, tlog, "VALIDATION_ERROR", f"page must be 0–{_PAGE_MAX}", 400)

        try:
            data, status, retry_after = service.api_request(
                "GET", "/GetLinkCounts", params={"siteUrl": site_url, "page": page},
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
            )
            if 200 <= status < 300:
                body = data if isinstance(data, dict) else {}
                links = [LinkCountEntry(**item) for item in body.get("Links") or []]
                tlog.success()
                return LinkCountsResult(
                    success=True, statusCode=status,
                    data=LinkCountsData(count=len(links), Links=links,
                                        TotalPages=body.get("TotalPages")),
                )
            return _upstream_err(LinkCountsResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(LinkCountsResult, tlog, exc)

    @mcp.tool(
        name="get_url_links",
        description=(
            "Gets one page of the inbound links to a single URL of the site, returning each linking "
            "Url with its AnchorText plus TotalPages. Paging starts at page 0; request further pages "
            "while page is less than TotalPages."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=True),
    )
    def get_url_links(
        site_url: str = Field(description=_SITE_URL_DESC),
        link: str = Field(
            description="Full URL of the site page to get inbound links for, e.g. a Url returned by get_link_counts."
        ),
        page: int = Field(default=0, description=_PAGE_DESC),
    ) -> UrlLinksResult:
        tlog = ToolLogger(logger, "get_url_links")

        # VALIDATION_ERROR guards — before the try block
        if not site_url or not site_url.strip():
            return _err(UrlLinksResult, tlog, "VALIDATION_ERROR", "site_url must not be empty", 400)
        if not link or not link.strip():
            return _err(UrlLinksResult, tlog, "VALIDATION_ERROR", "link must not be empty", 400)
        if page < 0 or page > _PAGE_MAX:
            return _err(UrlLinksResult, tlog, "VALIDATION_ERROR", f"page must be 0–{_PAGE_MAX}", 400)

        try:
            data, status, retry_after = service.api_request(
                "GET", "/GetUrlLinks", params={"siteUrl": site_url, "link": link, "page": page},
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
            )
            if 200 <= status < 300:
                body = data if isinstance(data, dict) else {}
                details = [LinkDetailEntry(**item) for item in body.get("Details") or []]
                tlog.success()
                return UrlLinksResult(
                    success=True, statusCode=status,
                    data=UrlLinksData(count=len(details), Details=details,
                                      TotalPages=body.get("TotalPages")),
                )
            return _upstream_err(UrlLinksResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(UrlLinksResult, tlog, exc)
