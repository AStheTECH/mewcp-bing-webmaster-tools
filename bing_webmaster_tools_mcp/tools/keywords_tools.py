"""Keywords group: get_keyword, get_keyword_stats, get_related_keywords."""

import logging

from fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field

from .. import service
from ..config import CONNECT_TIMEOUT, READ_TIMEOUT
from ..logging_utils import ToolLogger
from ..schemas.keywords import (
    KeywordData,
    KeywordResult,
    KeywordStatsData,
    KeywordStatsEntry,
    KeywordStatsResult,
    RelatedKeywordEntry,
    RelatedKeywordsData,
    RelatedKeywordsResult,
)
from ._helpers import _err, _handle_request_exc, _upstream_err

logger = logging.getLogger("bing-webmaster-tools-mcp.tools.keywords")

_COUNTRY_DESC = "Country to get keyword data for. Microsoft does not document the format of this value; it is sent as-is."
_LANGUAGE_DESC = "Language to get keyword data for. Microsoft does not document the format of this value; it is sent as-is."
_START_DATE_DESC = "Start of the period. Microsoft does not document the date format this parameter accepts; it is sent as-is."
_END_DATE_DESC = "End of the period. Microsoft does not document the date format this parameter accepts; it is sent as-is."


def register_keywords_tools(mcp: FastMCP) -> None:

    @mcp.tool(
        name="get_keyword",
        description=(
            "Gets Bing impressions for one keyword in a country and language over a date range. "
            "Returns the keyword's Query, Impressions and BroadImpressions; it is not tied to any "
            "site, and Microsoft does not document the country, language or date formats."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=True),
    )
    def get_keyword(
        query: str = Field(description="Keyword to look up, as plain text (e.g. `seo tools`)."),
        country: str = Field(description=_COUNTRY_DESC),
        language: str = Field(description=_LANGUAGE_DESC),
        start_date: str = Field(description=_START_DATE_DESC),
        end_date: str = Field(description=_END_DATE_DESC),
    ) -> KeywordResult:
        tlog = ToolLogger(logger, "get_keyword")

        # VALIDATION_ERROR guards — before the try block
        for name, value in (("query", query), ("country", country), ("language", language),
                            ("start_date", start_date), ("end_date", end_date)):
            if not value or not value.strip():
                return _err(KeywordResult, tlog, "VALIDATION_ERROR", f"{name} must not be empty", 400)

        try:
            data, status, retry_after = service.api_request(
                "GET", "/GetKeyword",
                params={"q": query, "country": country, "language": language,
                        "startDate": start_date, "endDate": end_date},
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
            )
            if 200 <= status < 300:
                keyword = KeywordData(**data) if isinstance(data, dict) else None
                tlog.success()
                return KeywordResult(success=True, statusCode=status, data=keyword)
            return _upstream_err(KeywordResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(KeywordResult, tlog, exc)

    @mcp.tool(
        name="get_keyword_stats",
        description=(
            "Gets historical Bing statistics for one keyword in a country and language. "
            "Returns one entry per date with Query, Date (a .NET JSON date string), Impressions "
            "and BroadImpressions; it is not tied to any site."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=True),
    )
    def get_keyword_stats(
        query: str = Field(description="Keyword to look up, as plain text (e.g. `seo tools`)."),
        country: str = Field(description=_COUNTRY_DESC),
        language: str = Field(description=_LANGUAGE_DESC),
    ) -> KeywordStatsResult:
        tlog = ToolLogger(logger, "get_keyword_stats")

        # VALIDATION_ERROR guards — before the try block
        for name, value in (("query", query), ("country", country), ("language", language)):
            if not value or not value.strip():
                return _err(KeywordStatsResult, tlog, "VALIDATION_ERROR", f"{name} must not be empty", 400)

        try:
            data, status, retry_after = service.api_request(
                "GET", "/GetKeywordStats",
                params={"q": query, "country": country, "language": language},
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
            )
            if 200 <= status < 300:
                items = data or []
                stats = [KeywordStatsEntry(**item) for item in items]
                tlog.success()
                return KeywordStatsResult(
                    success=True, statusCode=status,
                    data=KeywordStatsData(count=len(stats), stats=stats),
                )
            return _upstream_err(KeywordStatsResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(KeywordStatsResult, tlog, exc)

    @mcp.tool(
        name="get_related_keywords",
        description=(
            "Gets keywords related to a keyword in a country and language over a date range. "
            "Returns one entry per related keyword with Query, Impressions and BroadImpressions; "
            "it is not tied to any site, and Microsoft does not document the country, language or date formats."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=True),
    )
    def get_related_keywords(
        query: str = Field(description="Keyword to find related keywords for, as plain text (e.g. `seo tools`)."),
        country: str = Field(description=_COUNTRY_DESC),
        language: str = Field(description=_LANGUAGE_DESC),
        start_date: str = Field(description=_START_DATE_DESC),
        end_date: str = Field(description=_END_DATE_DESC),
    ) -> RelatedKeywordsResult:
        tlog = ToolLogger(logger, "get_related_keywords")

        # VALIDATION_ERROR guards — before the try block
        for name, value in (("query", query), ("country", country), ("language", language),
                            ("start_date", start_date), ("end_date", end_date)):
            if not value or not value.strip():
                return _err(RelatedKeywordsResult, tlog, "VALIDATION_ERROR", f"{name} must not be empty", 400)

        try:
            data, status, retry_after = service.api_request(
                "GET", "/GetRelatedKeywords",
                params={"q": query, "country": country, "language": language,
                        "startDate": start_date, "endDate": end_date},
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
            )
            if 200 <= status < 300:
                items = data or []
                keywords = [RelatedKeywordEntry(**item) for item in items]
                tlog.success()
                return RelatedKeywordsResult(
                    success=True, statusCode=status,
                    data=RelatedKeywordsData(count=len(keywords), keywords=keywords),
                )
            return _upstream_err(RelatedKeywordsResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(RelatedKeywordsResult, tlog, exc)
