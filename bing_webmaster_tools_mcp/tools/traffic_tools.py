"""Traffic group: get_rank_and_traffic_stats, get_query_stats, get_page_stats,
get_query_page_stats, get_page_query_stats, get_query_traffic_stats,
get_query_page_detail_stats."""

import logging

from fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field

from .. import service
from ..config import CONNECT_TIMEOUT, READ_TIMEOUT
from ..logging_utils import ToolLogger
from ..schemas.traffic import (
    PageQueryStatsData,
    PageQueryStatsListData,
    PageQueryStatsResult,
    PageStatsData,
    PageStatsListData,
    PageStatsResult,
    QueryPageDetailStatsData,
    QueryPageDetailStatsListData,
    QueryPageDetailStatsResult,
    QueryPageStatsData,
    QueryPageStatsListData,
    QueryPageStatsResult,
    QueryStatsData,
    QueryStatsListData,
    QueryStatsResult,
    QueryTrafficStatsData,
    QueryTrafficStatsListData,
    QueryTrafficStatsResult,
    RankAndTrafficStatsData,
    RankAndTrafficStatsListData,
    RankAndTrafficStatsResult,
)
from ._helpers import _err, _handle_request_exc, _upstream_err

logger = logging.getLogger("bing-webmaster-tools-mcp.tools.traffic")

_READ_ONLY = ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=True)
_TIMEOUT = (CONNECT_TIMEOUT, READ_TIMEOUT)
_SITE_URL_DESC = "Site URL exactly as registered in Bing Webmaster Tools, e.g. 'http://example.com'."


def _rows(data) -> list[dict]:
    return data if isinstance(data, list) else []


def register_traffic_tools(mcp: FastMCP) -> None:

    @mcp.tool(
        name="get_rank_and_traffic_stats",
        description=(
            "Gets daily traffic statistics for a site, returning a list of clicks and impressions by date. "
            "Updated daily; counts Web, Chat, News, Images, Videos and Knowledge Panel traffic "
            "from March 24th, 2023 onwards."
        ),
        annotations=_READ_ONLY,
    )
    def get_rank_and_traffic_stats(
        site_url: str = Field(description=_SITE_URL_DESC),
    ) -> RankAndTrafficStatsResult:
        tlog = ToolLogger(logger, "get_rank_and_traffic_stats")

        if not site_url or not site_url.strip():
            return _err(RankAndTrafficStatsResult, tlog, "VALIDATION_ERROR", "site_url must not be empty", 400)

        try:
            data, status, retry_after = service.api_request(
                "GET", "/GetRankAndTrafficStats", params={"siteUrl": site_url}, timeout=_TIMEOUT,
            )
            if 200 <= status < 300:
                stats = [RankAndTrafficStatsData(**row) for row in _rows(data)]
                tlog.success()
                return RankAndTrafficStatsResult(
                    success=True, statusCode=status,
                    data=RankAndTrafficStatsListData(count=len(stats), stats=stats),
                )
            return _upstream_err(RankAndTrafficStatsResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(RankAndTrafficStatsResult, tlog, exc)

    @mcp.tool(
        name="get_query_stats",
        description=(
            "Gets traffic statistics for a site's top search queries, returning per-date clicks, impressions "
            "and average click and impression positions for each query. Updated weekly; "
            "pass a returned Query value to get_query_page_stats for that query's detail."
        ),
        annotations=_READ_ONLY,
    )
    def get_query_stats(
        site_url: str = Field(description=_SITE_URL_DESC),
    ) -> QueryStatsResult:
        tlog = ToolLogger(logger, "get_query_stats")

        if not site_url or not site_url.strip():
            return _err(QueryStatsResult, tlog, "VALIDATION_ERROR", "site_url must not be empty", 400)

        try:
            data, status, retry_after = service.api_request(
                "GET", "/GetQueryStats", params={"siteUrl": site_url}, timeout=_TIMEOUT,
            )
            if 200 <= status < 300:
                stats = [QueryStatsData(**row) for row in _rows(data)]
                tlog.success()
                return QueryStatsResult(
                    success=True, statusCode=status,
                    data=QueryStatsListData(count=len(stats), stats=stats),
                )
            return _upstream_err(QueryStatsResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(QueryStatsResult, tlog, exc)

    @mcp.tool(
        name="get_page_stats",
        description=(
            "Gets traffic statistics for a site's top pages, returning per-date clicks, impressions "
            "and average click and impression positions for each page. Updated weekly; "
            "the Query field of each row holds the page URL, which can be passed to get_page_query_stats."
        ),
        annotations=_READ_ONLY,
    )
    def get_page_stats(
        site_url: str = Field(description=_SITE_URL_DESC),
    ) -> PageStatsResult:
        tlog = ToolLogger(logger, "get_page_stats")

        if not site_url or not site_url.strip():
            return _err(PageStatsResult, tlog, "VALIDATION_ERROR", "site_url must not be empty", 400)

        try:
            data, status, retry_after = service.api_request(
                "GET", "/GetPageStats", params={"siteUrl": site_url}, timeout=_TIMEOUT,
            )
            if 200 <= status < 300:
                stats = [PageStatsData(**row) for row in _rows(data)]
                tlog.success()
                return PageStatsResult(
                    success=True, statusCode=status,
                    data=PageStatsListData(count=len(stats), stats=stats),
                )
            return _upstream_err(PageStatsResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(PageStatsResult, tlog, exc)

    @mcp.tool(
        name="get_query_page_stats",
        description=(
            "Gets traffic statistics for one search query on a site, returning per-date clicks, impressions "
            "and average click and impression positions. Updated weekly; "
            "use a Query value returned by get_query_stats as the query."
        ),
        annotations=_READ_ONLY,
    )
    def get_query_page_stats(
        site_url: str = Field(description=_SITE_URL_DESC),
        query: str = Field(description="Search query to get statistics for, e.g. a Query value returned by get_query_stats."),
    ) -> QueryPageStatsResult:
        tlog = ToolLogger(logger, "get_query_page_stats")

        if not site_url or not site_url.strip():
            return _err(QueryPageStatsResult, tlog, "VALIDATION_ERROR", "site_url must not be empty", 400)
        if not query or not query.strip():
            return _err(QueryPageStatsResult, tlog, "VALIDATION_ERROR", "query must not be empty", 400)

        try:
            data, status, retry_after = service.api_request(
                "GET", "/GetQueryPageStats", params={"siteUrl": site_url, "query": query}, timeout=_TIMEOUT,
            )
            if 200 <= status < 300:
                stats = [QueryPageStatsData(**row) for row in _rows(data)]
                tlog.success()
                return QueryPageStatsResult(
                    success=True, statusCode=status,
                    data=QueryPageStatsListData(count=len(stats), stats=stats),
                )
            return _upstream_err(QueryPageStatsResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(QueryPageStatsResult, tlog, exc)

    @mcp.tool(
        name="get_page_query_stats",
        description=(
            "Gets traffic statistics for one page of a site, returning per-date clicks, impressions "
            "and average click and impression positions. Updated weekly; "
            "use a page URL returned in the Query field of get_page_stats as the page."
        ),
        annotations=_READ_ONLY,
    )
    def get_page_query_stats(
        site_url: str = Field(description=_SITE_URL_DESC),
        page: str = Field(description="Full page URL to get statistics for, e.g. a page URL returned by get_page_stats."),
    ) -> PageQueryStatsResult:
        tlog = ToolLogger(logger, "get_page_query_stats")

        if not site_url or not site_url.strip():
            return _err(PageQueryStatsResult, tlog, "VALIDATION_ERROR", "site_url must not be empty", 400)
        if not page or not page.strip():
            return _err(PageQueryStatsResult, tlog, "VALIDATION_ERROR", "page must not be empty", 400)

        try:
            data, status, retry_after = service.api_request(
                "GET", "/GetPageQueryStats", params={"siteUrl": site_url, "page": page}, timeout=_TIMEOUT,
            )
            if 200 <= status < 300:
                stats = [PageQueryStatsData(**row) for row in _rows(data)]
                tlog.success()
                return PageQueryStatsResult(
                    success=True, statusCode=status,
                    data=PageQueryStatsListData(count=len(stats), stats=stats),
                )
            return _upstream_err(PageQueryStatsResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(PageQueryStatsResult, tlog, exc)

    @mcp.tool(
        name="get_query_traffic_stats",
        description=(
            "Gets daily traffic statistics for one of a site's top search queries, returning a list of "
            "clicks and impressions by date. Updated daily; only top queries are stored, "
            "so use a Query value returned by get_query_stats as the query."
        ),
        annotations=_READ_ONLY,
    )
    def get_query_traffic_stats(
        site_url: str = Field(description=_SITE_URL_DESC),
        query: str = Field(description="Top search query to get daily statistics for, e.g. a Query value returned by get_query_stats."),
    ) -> QueryTrafficStatsResult:
        tlog = ToolLogger(logger, "get_query_traffic_stats")

        if not site_url or not site_url.strip():
            return _err(QueryTrafficStatsResult, tlog, "VALIDATION_ERROR", "site_url must not be empty", 400)
        if not query or not query.strip():
            return _err(QueryTrafficStatsResult, tlog, "VALIDATION_ERROR", "query must not be empty", 400)

        try:
            data, status, retry_after = service.api_request(
                "GET", "/GetQueryTrafficStats", params={"siteUrl": site_url, "query": query}, timeout=_TIMEOUT,
            )
            if 200 <= status < 300:
                stats = [QueryTrafficStatsData(**row) for row in _rows(data)]
                tlog.success()
                return QueryTrafficStatsResult(
                    success=True, statusCode=status,
                    data=QueryTrafficStatsListData(count=len(stats), stats=stats),
                )
            return _upstream_err(QueryTrafficStatsResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(QueryTrafficStatsResult, tlog, exc)

    @mcp.tool(
        name="get_query_page_detail_stats",
        description=(
            "Gets traffic statistics for one search query and page pair on a site, returning per-date clicks, "
            "impressions and position. Updated weekly."
        ),
        annotations=_READ_ONLY,
    )
    def get_query_page_detail_stats(
        site_url: str = Field(description=_SITE_URL_DESC),
        query: str = Field(description="Search query to get statistics for, e.g. a Query value returned by get_query_stats."),
        page: str = Field(description="Full page URL to get statistics for, e.g. 'http://example.com/url1.html'."),
    ) -> QueryPageDetailStatsResult:
        tlog = ToolLogger(logger, "get_query_page_detail_stats")

        if not site_url or not site_url.strip():
            return _err(QueryPageDetailStatsResult, tlog, "VALIDATION_ERROR", "site_url must not be empty", 400)
        if not query or not query.strip():
            return _err(QueryPageDetailStatsResult, tlog, "VALIDATION_ERROR", "query must not be empty", 400)
        if not page or not page.strip():
            return _err(QueryPageDetailStatsResult, tlog, "VALIDATION_ERROR", "page must not be empty", 400)

        try:
            data, status, retry_after = service.api_request(
                "GET", "/GetQueryPageDetailStats",
                params={"siteUrl": site_url, "query": query, "page": page}, timeout=_TIMEOUT,
            )
            if 200 <= status < 300:
                stats = [QueryPageDetailStatsData(**row) for row in _rows(data)]
                tlog.success()
                return QueryPageDetailStatsResult(
                    success=True, statusCode=status,
                    data=QueryPageDetailStatsListData(count=len(stats), stats=stats),
                )
            return _upstream_err(QueryPageDetailStatsResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(QueryPageDetailStatsResult, tlog, exc)
