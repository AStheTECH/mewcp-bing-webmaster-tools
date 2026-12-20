"""Site settings group: get_query_parameters, get_country_region_settings."""

import logging

from fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field

from .. import service
from ..config import CONNECT_TIMEOUT, READ_TIMEOUT
from ..logging_utils import ToolLogger
from ..schemas.site_settings import (
    CountryRegionSettingsData,
    CountryRegionSettingsEntry,
    CountryRegionSettingsResult,
    QueryParameterEntry,
    QueryParametersData,
    QueryParametersResult,
)
from ._helpers import _err, _handle_request_exc, _upstream_err

logger = logging.getLogger("bing-webmaster-tools-mcp.tools.site_settings")


def register_site_settings_tools(mcp: FastMCP) -> None:

    @mcp.tool(
        name="get_query_parameters",
        description=(
            "Gets the site's URL normalization (query) parameters. Returns one entry per "
            "parameter with Parameter, IsEnabled, Source (a numeric code Bing does not document) "
            "and Date, a .NET JSON date string."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=True),
    )
    def get_query_parameters(
        site_url: str = Field(description="Site URL as registered in Bing Webmaster Tools, e.g. 'http://example.com'."),
    ) -> QueryParametersResult:
        tlog = ToolLogger(logger, "get_query_parameters")

        if not site_url or not site_url.strip():
            return _err(QueryParametersResult, tlog, "VALIDATION_ERROR", "site_url must not be empty", 400)

        try:
            data, status, retry_after = service.api_request(
                "GET", "/GetQueryParameters", params={"siteUrl": site_url},
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
            )
            if 200 <= status < 300:
                items = data or []
                parameters = [QueryParameterEntry(**item) for item in items]
                tlog.success()
                return QueryParametersResult(
                    success=True, statusCode=status,
                    data=QueryParametersData(count=len(parameters), parameters=parameters),
                )
            return _upstream_err(QueryParametersResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(QueryParametersResult, tlog, exc)

    @mcp.tool(
        name="get_country_region_settings",
        description=(
            "Gets the site's country/region targeting settings. Returns one entry per setting "
            "with Url, Type (Page=0, Directory=1, Domain=2, Subdomain=3), TwoLetterIsoCountryCode "
            "and Date, a .NET JSON date string."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=True),
    )
    def get_country_region_settings(
        site_url: str = Field(description="Site URL as registered in Bing Webmaster Tools, e.g. 'http://example.com'."),
    ) -> CountryRegionSettingsResult:
        tlog = ToolLogger(logger, "get_country_region_settings")

        if not site_url or not site_url.strip():
            return _err(CountryRegionSettingsResult, tlog, "VALIDATION_ERROR", "site_url must not be empty", 400)

        try:
            data, status, retry_after = service.api_request(
                "GET", "/GetCountryRegionSettings", params={"siteUrl": site_url},
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
            )
            if 200 <= status < 300:
                items = data or []
                settings = [CountryRegionSettingsEntry(**item) for item in items]
                tlog.success()
                return CountryRegionSettingsResult(
                    success=True, statusCode=status,
                    data=CountryRegionSettingsData(count=len(settings), settings=settings),
                )
            return _upstream_err(CountryRegionSettingsResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(CountryRegionSettingsResult, tlog, exc)
