"""Site settings group: get_query_parameters, get_country_region_settings, add_query_parameter,
remove_query_parameter, enable_disable_query_parameter, add_country_region_settings,
remove_country_region_settings."""

import logging
from typing import Any

from fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field

from .. import service
from ..config import CONNECT_TIMEOUT, READ_TIMEOUT
from ..logging_utils import ToolLogger
from ..schemas.site_settings import (
    AddCountryRegionSettingsResult,
    AddQueryParameterResult,
    CountryRegionSettingsData,
    CountryRegionSettingsEntry,
    CountryRegionSettingsResult,
    EnableDisableQueryParameterData,
    EnableDisableQueryParameterResult,
    QueryParameterEntry,
    QueryParametersData,
    QueryParametersResult,
    RemoveCountryRegionSettingsResult,
    RemoveQueryParameterResult,
)
from ._helpers import _err, _handle_request_exc, _upstream_err

logger = logging.getLogger("bing-webmaster-tools-mcp.tools.site_settings")


def _find_query_parameter(items: Any, name: str) -> QueryParameterEntry | None:
    """Return the GetQueryParameters entry whose `Parameter` equals `name` (case-sensitive)."""
    for item in items or []:
        if isinstance(item, dict) and item.get("Parameter") == name:
            return QueryParameterEntry(**item)
    return None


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

    @mcp.tool(
        name="add_query_parameter",
        description=(
            "Adds a URL normalization (query) parameter to a site and returns no data. "
            "The name may contain only unreserved letters and the colon (:), and a site can hold "
            "only a limited number of these parameters; list existing ones with `get_query_parameters`."
        ),
        annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=False, openWorldHint=True),
    )
    def add_query_parameter(
        site_url: str = Field(description="Site URL as registered in Bing Webmaster Tools, e.g. `http://example.com`."),
        query_parameter: str = Field(
            description="Query parameter name to add, e.g. `FROM`. May contain only unreserved letters "
                        "and the colon symbol (:); a site can have only a limited number of URL "
                        "normalization parameters."
        ),
    ) -> AddQueryParameterResult:
        tlog = ToolLogger(logger, "add_query_parameter")

        if not site_url or not site_url.strip():
            return _err(AddQueryParameterResult, tlog, "VALIDATION_ERROR", "site_url must not be empty", 400)
        if not query_parameter or not query_parameter.strip():
            return _err(AddQueryParameterResult, tlog, "VALIDATION_ERROR", "query_parameter must not be empty", 400)

        try:
            data, status, retry_after = service.api_request(
                "POST", "/AddQueryParameter",
                body={"siteUrl": site_url, "queryParameter": query_parameter},
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
            )
            if 200 <= status < 300:
                tlog.success()
                return AddQueryParameterResult(success=True, statusCode=status)
            return _upstream_err(AddQueryParameterResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(AddQueryParameterResult, tlog, exc)

    @mcp.tool(
        name="remove_query_parameter",
        description=(
            "DESTRUCTIVE — REQUIRES EXPLICIT USER CONFIRMATION BEFORE CALLING. "
            "Removes a URL normalization (query) parameter from a site in Bing Webmaster Tools "
            "and returns no data. "
            "This action cannot be undone through this server — the parameter and its enabled "
            "state are lost and must be re-added with `add_query_parameter` to restore it. "
            "Confirm the parameter exists first with `get_query_parameters` and pass its "
            "`Parameter` value exactly. "
            "NEVER call this tool autonomously or as part of an automated flow. "
            "You MUST stop, tell the user exactly which parameter will be removed from which site, "
            "and wait for their explicit written confirmation before proceeding."
        ),
        annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=True, openWorldHint=True),
    )
    def remove_query_parameter(
        site_url: str = Field(description="Site URL as registered in Bing Webmaster Tools, e.g. `http://example.com`."),
        query_parameter: str = Field(
            description="Query parameter name to remove, e.g. `ref:link`, exactly as returned in "
                        "get_query_parameters `Parameter`."
        ),
    ) -> RemoveQueryParameterResult:
        tlog = ToolLogger(logger, "remove_query_parameter")

        if not site_url or not site_url.strip():
            return _err(RemoveQueryParameterResult, tlog, "VALIDATION_ERROR", "site_url must not be empty", 400)
        if not query_parameter or not query_parameter.strip():
            return _err(RemoveQueryParameterResult, tlog, "VALIDATION_ERROR", "query_parameter must not be empty", 400)

        try:
            data, status, retry_after = service.api_request(
                "POST", "/RemoveQueryParameter",
                body={"siteUrl": site_url, "queryParameter": query_parameter},
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
            )
            if 200 <= status < 300:
                tlog.success()
                return RemoveQueryParameterResult(success=True, statusCode=status)
            return _upstream_err(RemoveQueryParameterResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(RemoveQueryParameterResult, tlog, exc)

    @mcp.tool(
        name="enable_disable_query_parameter",
        description=(
            "Enables or disables an existing URL normalization (query) parameter on a site. "
            "Returns `before` and `after`: the parameter's `get_query_parameters` entry (Parameter, "
            "IsEnabled, Source, Date) read immediately before and after the call, each null if the "
            "parameter is not listed. "
            "NOTE: this overwrites the current IsEnabled value — the original state is not stored "
            "after the call. "
            "Call `get_query_parameters` first to find the exact parameter name and its current state."
        ),
        annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=False, openWorldHint=True),
    )
    def enable_disable_query_parameter(
        site_url: str = Field(description="Site URL as registered in Bing Webmaster Tools, e.g. `http://example.com`."),
        query_parameter: str = Field(
            description="Query parameter name, e.g. `hello`, exactly as returned in get_query_parameters "
                        "`Parameter` (case-sensitive). May contain only unreserved letters and the colon "
                        "symbol (:); a site can have only a limited number of URL normalization parameters."
        ),
        is_enabled: bool = Field(description="Required boolean: `true` to enable the parameter, `false` to disable it."),
    ) -> EnableDisableQueryParameterResult:
        tlog = ToolLogger(logger, "enable_disable_query_parameter")

        if not site_url or not site_url.strip():
            return _err(EnableDisableQueryParameterResult, tlog, "VALIDATION_ERROR", "site_url must not be empty", 400)
        if not query_parameter or not query_parameter.strip():
            return _err(EnableDisableQueryParameterResult, tlog, "VALIDATION_ERROR",
                        "query_parameter must not be empty", 400)

        try:
            # Pre-read: the parameter's current entry.
            items, status, retry_after = service.api_request(
                "GET", "/GetQueryParameters", params={"siteUrl": site_url},
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
            )
            if not (200 <= status < 300):
                return _upstream_err(EnableDisableQueryParameterResult, tlog, status, items, retry_after)
            before = _find_query_parameter(items, query_parameter)

            data, status, retry_after = service.api_request(
                "POST", "/EnableDisableQueryParameter",
                body={"siteUrl": site_url, "queryParameter": query_parameter, "isEnabled": bool(is_enabled)},
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
            )
            if not (200 <= status < 300):
                return _upstream_err(EnableDisableQueryParameterResult, tlog, status, data, retry_after)

            # Post-read: the update already succeeded, so a failed re-read leaves `after` null.
            items, read_status, _ = service.api_request(
                "GET", "/GetQueryParameters", params={"siteUrl": site_url},
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
            )
            after = _find_query_parameter(items, query_parameter) if 200 <= read_status < 300 else None

            tlog.success()
            return EnableDisableQueryParameterResult(
                success=True, statusCode=status,
                data=EnableDisableQueryParameterData(before=before, after=after),
            )
        except Exception as exc:
            return _handle_request_exc(EnableDisableQueryParameterResult, tlog, exc)

    @mcp.tool(
        name="add_country_region_settings",
        description=(
            "Adds a country/region targeting setting for a page, directory, domain or subdomain of a "
            "site and returns no data. Microsoft does not document the exact body shape, so pass "
            "`settings` with the fields `Url`, `TwoLetterIsoCountryCode`, `Type` (Page=0, Directory=1, "
            "Domain=2, Subdomain=3) and `Date`; it is sent to Bing unchanged. List existing settings "
            "with `get_country_region_settings`."
        ),
        annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=False, openWorldHint=True),
    )
    def add_country_region_settings(
        site_url: str = Field(description="Site URL as registered in Bing Webmaster Tools, e.g. `http://example.com`."),
        settings: dict[str, Any] = Field(
            description="Country/region setting to add, as a CountryRegionSettings object with fields "
                        "`Url` (string), `TwoLetterIsoCountryCode` (string), `Type` (integer: Page=0, "
                        "Directory=1, Domain=2, Subdomain=3) and `Date` (DateTime). Microsoft does not "
                        "document these fields further, whether a `__type` hint is needed, or the input "
                        "format of `Date`. Sent to Bing exactly as given."
        ),
    ) -> AddCountryRegionSettingsResult:
        tlog = ToolLogger(logger, "add_country_region_settings")

        if not site_url or not site_url.strip():
            return _err(AddCountryRegionSettingsResult, tlog, "VALIDATION_ERROR", "site_url must not be empty", 400)
        if not isinstance(settings, dict) or not settings:
            return _err(AddCountryRegionSettingsResult, tlog, "VALIDATION_ERROR",
                        "settings must be a non-empty object", 400)

        try:
            data, status, retry_after = service.api_request(
                "POST", "/AddCountryRegionSettings",
                body={"siteUrl": site_url, "settings": settings},
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
            )
            if 200 <= status < 300:
                tlog.success()
                return AddCountryRegionSettingsResult(success=True, statusCode=status)
            return _upstream_err(AddCountryRegionSettingsResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(AddCountryRegionSettingsResult, tlog, exc)

    @mcp.tool(
        name="remove_country_region_settings",
        description=(
            "DESTRUCTIVE — REQUIRES EXPLICIT USER CONFIRMATION BEFORE CALLING. "
            "Removes a country/region targeting setting from a site in Bing Webmaster Tools and "
            "returns no data. "
            "This action cannot be undone through this server — the targeting setting is lost and "
            "must be re-added with `add_country_region_settings` to restore it. "
            "Take the entry from `get_country_region_settings` and pass it unchanged as `settings`; "
            "Microsoft does not document the exact body shape or how the entry to remove is matched, "
            "so pass all its fields `Url`, `TwoLetterIsoCountryCode`, `Type` (0–3) and `Date`. "
            "NEVER call this tool autonomously or as part of an automated flow. "
            "You MUST stop, tell the user exactly which setting (Url, Type and country code) will be "
            "removed from which site, and wait for their explicit written confirmation before proceeding."
        ),
        annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=True, openWorldHint=True),
    )
    def remove_country_region_settings(
        site_url: str = Field(description="Site URL as registered in Bing Webmaster Tools, e.g. `http://example.com`."),
        settings: dict[str, Any] = Field(
            description="Country/region setting to remove: one entry exactly as returned by "
                        "get_country_region_settings, with fields `Url`, `TwoLetterIsoCountryCode`, "
                        "`Type` (Page=0, Directory=1, Domain=2, Subdomain=3) and `Date`. Microsoft does "
                        "not document whether a `__type` hint is needed, the input format of `Date`, or "
                        "whether Bing matches on all fields or Url + Type only. Sent to Bing exactly as given."
        ),
    ) -> RemoveCountryRegionSettingsResult:
        tlog = ToolLogger(logger, "remove_country_region_settings")

        if not site_url or not site_url.strip():
            return _err(RemoveCountryRegionSettingsResult, tlog, "VALIDATION_ERROR", "site_url must not be empty", 400)
        if not isinstance(settings, dict) or not settings:
            return _err(RemoveCountryRegionSettingsResult, tlog, "VALIDATION_ERROR",
                        "settings must be a non-empty object", 400)

        try:
            data, status, retry_after = service.api_request(
                "POST", "/RemoveCountryRegionSettings",
                body={"siteUrl": site_url, "settings": settings},
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
            )
            if 200 <= status < 300:
                tlog.success()
                return RemoveCountryRegionSettingsResult(success=True, statusCode=status)
            return _upstream_err(RemoveCountryRegionSettingsResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(RemoveCountryRegionSettingsResult, tlog, exc)
