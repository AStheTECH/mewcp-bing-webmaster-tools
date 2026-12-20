"""url_info group: get_url_info"""

import logging

from fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field

from .. import service
from ..config import CONNECT_TIMEOUT, READ_TIMEOUT
from ..logging_utils import ToolLogger
from ..schemas.url_info import UrlInfoData, UrlInfoResult
from ._helpers import _err, _handle_request_exc, _upstream_err

logger = logging.getLogger("bing-webmaster-tools-mcp.tools.url_info")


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
