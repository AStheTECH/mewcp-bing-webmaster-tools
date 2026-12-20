"""url_submission group: submit_url, submit_url_batch, get_url_submission_quota, get_content_submission_quota"""

import logging

from fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field

from .. import service
from ..logging_utils import ToolLogger
from ..schemas.url_submission import (
    ContentSubmissionQuotaData,
    ContentSubmissionQuotaResult,
    SubmitUrlBatchResult,
    SubmitUrlResult,
    UrlSubmissionQuotaData,
    UrlSubmissionQuotaResult,
)
from ._helpers import _err, _handle_request_exc, _upstream_err

logger = logging.getLogger("bing-webmaster-tools-mcp.tools.url_submission")

MAX_BATCH_URLS = 500


def register_url_submission_tools(mcp: FastMCP) -> None:

    @mcp.tool(
        name="submit_url",
        description=(
            "Submits one URL to Bing for indexing and returns no data on success. "
            "Submissions are limited by the site's URL submission quota; "
            "call `get_url_submission_quota` first to see how many can be submitted."
        ),
        annotations=ToolAnnotations(
            readOnlyHint=False, destructiveHint=False, openWorldHint=True
        ),
    )
    def submit_url(
        site_url: str = Field(
            description="URL of the verified site in Bing Webmaster Tools, e.g. 'http://example.com'."
        ),
        url: str = Field(
            description="Full URL to submit for indexing, e.g. 'http://example.com/url1.html'."
        ),
    ) -> SubmitUrlResult:
        tlog = ToolLogger(logger, "submit_url")

        if not site_url or not site_url.strip():
            return _err(SubmitUrlResult, tlog, "VALIDATION_ERROR", "site_url must not be empty", 400)
        if not url or not url.strip():
            return _err(SubmitUrlResult, tlog, "VALIDATION_ERROR", "url must not be empty", 400)

        try:
            data, status, retry_after = service.api_request(
                "POST", "/SubmitUrl", body={"siteUrl": site_url, "url": url}
            )
            if 200 <= status < 300:
                tlog.success()
                return SubmitUrlResult(success=True, statusCode=status)
            return _upstream_err(SubmitUrlResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(SubmitUrlResult, tlog, exc)

    @mcp.tool(
        name="submit_url_batch",
        description=(
            "Submits a batch of URLs to Bing for indexing and returns no data on success. "
            "A batch holds at most 500 URLs, and fewer if that exceeds the available quota; "
            "call `get_url_submission_quota` first to see how many can be submitted."
        ),
        annotations=ToolAnnotations(
            readOnlyHint=False, destructiveHint=False, openWorldHint=True
        ),
    )
    def submit_url_batch(
        site_url: str = Field(
            description="URL of the verified site in Bing Webmaster Tools, e.g. 'http://example.com'."
        ),
        url_list: list[str] = Field(
            description=(
                "Full URLs to submit for indexing, e.g. "
                "['http://example.com/url1', 'http://example.com/url2']. Between 1 and 500 entries."
            )
        ),
    ) -> SubmitUrlBatchResult:
        tlog = ToolLogger(logger, "submit_url_batch")

        if not site_url or not site_url.strip():
            return _err(SubmitUrlBatchResult, tlog, "VALIDATION_ERROR", "site_url must not be empty", 400)
        if not url_list:
            return _err(SubmitUrlBatchResult, tlog, "VALIDATION_ERROR", "url_list must contain at least one URL", 400)
        if len(url_list) > MAX_BATCH_URLS:
            return _err(
                SubmitUrlBatchResult, tlog, "VALIDATION_ERROR",
                f"url_list must contain at most {MAX_BATCH_URLS} URLs", 400,
            )
        if any(not u or not u.strip() for u in url_list):
            return _err(SubmitUrlBatchResult, tlog, "VALIDATION_ERROR", "url_list must not contain empty URLs", 400)

        try:
            data, status, retry_after = service.api_request(
                "POST", "/SubmitUrlbatch", body={"siteUrl": site_url, "urlList": url_list}
            )
            if 200 <= status < 300:
                tlog.success()
                return SubmitUrlBatchResult(success=True, statusCode=status)
            return _upstream_err(SubmitUrlBatchResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(SubmitUrlBatchResult, tlog, exc)

    @mcp.tool(
        name="get_url_submission_quota",
        description=(
            "Returns the site's URL submission quota as DailyQuota and MonthlyQuota. "
            "Call it before `submit_url` or `submit_url_batch` to see how many URLs can be submitted."
        ),
        annotations=ToolAnnotations(
            readOnlyHint=True, destructiveHint=False, openWorldHint=True
        ),
    )
    def get_url_submission_quota(
        site_url: str = Field(
            description="URL of the verified site in Bing Webmaster Tools, e.g. 'http://example.com'."
        ),
    ) -> UrlSubmissionQuotaResult:
        tlog = ToolLogger(logger, "get_url_submission_quota")

        if not site_url or not site_url.strip():
            return _err(UrlSubmissionQuotaResult, tlog, "VALIDATION_ERROR", "site_url must not be empty", 400)

        try:
            data, status, retry_after = service.api_request(
                "GET", "/GetUrlSubmissionQuota", params={"siteUrl": site_url}
            )
            if 200 <= status < 300:
                tlog.success()
                return UrlSubmissionQuotaResult(
                    success=True, statusCode=status,
                    data=UrlSubmissionQuotaData(**(data or {})),
                )
            return _upstream_err(UrlSubmissionQuotaResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(UrlSubmissionQuotaResult, tlog, exc)

    @mcp.tool(
        name="get_content_submission_quota",
        description=(
            "Returns the site's remaining content submission quota as DailyQuota and MonthlyQuota. "
            "This quota covers content submission only and is separate from the URL submission "
            "quota returned by `get_url_submission_quota`."
        ),
        annotations=ToolAnnotations(
            readOnlyHint=True, destructiveHint=False, openWorldHint=True
        ),
    )
    def get_content_submission_quota(
        site_url: str = Field(
            description="URL of the verified site in Bing Webmaster Tools, e.g. 'http://example.com'."
        ),
    ) -> ContentSubmissionQuotaResult:
        tlog = ToolLogger(logger, "get_content_submission_quota")

        if not site_url or not site_url.strip():
            return _err(ContentSubmissionQuotaResult, tlog, "VALIDATION_ERROR", "site_url must not be empty", 400)

        try:
            data, status, retry_after = service.api_request(
                "GET", "/GetContentSubmissionQuota", params={"siteUrl": site_url}
            )
            if 200 <= status < 300:
                tlog.success()
                return ContentSubmissionQuotaResult(
                    success=True, statusCode=status,
                    data=ContentSubmissionQuotaData(**(data or {})),
                )
            return _upstream_err(ContentSubmissionQuotaResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(ContentSubmissionQuotaResult, tlog, exc)
