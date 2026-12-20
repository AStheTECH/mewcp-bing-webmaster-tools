from pydantic import BaseModel, ConfigDict, Field
from ._base import ToolResult


# ── get_query_parameters ────────────────────────────────────────────────────

class QueryParameterEntry(BaseModel):
    """One QueryParameter entry. Field names are Bing's PascalCase, verbatim."""
    model_config = ConfigDict(extra="allow")

    Date: str | None = None          # .NET JSON date, e.g. "/Date(1316156400000-0700)/"
    IsEnabled: bool | None = None
    Parameter: str | None = None
    Source: int | None = Field(default=None, description="Numeric source code; Bing does not document its values.")


class QueryParametersData(BaseModel):
    model_config = ConfigDict(extra="allow")

    count: int
    parameters: list[QueryParameterEntry]


class QueryParametersResult(ToolResult):
    data: QueryParametersData | None = None


# ── get_country_region_settings ─────────────────────────────────────────────

class CountryRegionSettingsEntry(BaseModel):
    """One CountryRegionSettings entry. Field names are Bing's PascalCase, verbatim."""
    model_config = ConfigDict(extra="allow")

    Date: str | None = None          # .NET JSON date, e.g. "/Date(1316156400000-0700)/"
    TwoLetterIsoCountryCode: str | None = None
    Type: int | None = Field(
        default=None,
        description="CountryRegionSettingsType enum: Page=0, Directory=1, Domain=2, Subdomain=3.",
    )
    Url: str | None = None


class CountryRegionSettingsData(BaseModel):
    model_config = ConfigDict(extra="allow")

    count: int
    settings: list[CountryRegionSettingsEntry]


class CountryRegionSettingsResult(ToolResult):
    data: CountryRegionSettingsData | None = None


# ── add_query_parameter (void) ──────────────────────────────────────────────

class AddQueryParameterData(BaseModel):
    """Void method — Bing returns `{"d": null}`; no payload fields."""
    model_config = ConfigDict(extra="allow")


class AddQueryParameterResult(ToolResult):
    data: AddQueryParameterData | None = None


# ── remove_query_parameter (void) ───────────────────────────────────────────

class RemoveQueryParameterData(BaseModel):
    """Void method — Bing returns `{"d": null}`; no payload fields."""
    model_config = ConfigDict(extra="allow")


class RemoveQueryParameterResult(ToolResult):
    data: RemoveQueryParameterData | None = None


# ── enable_disable_query_parameter (UPDATE: before + after) ─────────────────

class EnableDisableQueryParameterData(BaseModel):
    model_config = ConfigDict(extra="allow")

    before: QueryParameterEntry | None = None   # matching GetQueryParameters entry before the call; None if not listed
    after: QueryParameterEntry | None = None    # matching GetQueryParameters entry after the call; None if not listed


class EnableDisableQueryParameterResult(ToolResult):
    data: EnableDisableQueryParameterData | None = None


# ── add_country_region_settings (void) ──────────────────────────────────────

class AddCountryRegionSettingsData(BaseModel):
    """Void method — Bing returns `{"d": null}`; no payload fields."""
    model_config = ConfigDict(extra="allow")


class AddCountryRegionSettingsResult(ToolResult):
    data: AddCountryRegionSettingsData | None = None


# ── remove_country_region_settings (void) ───────────────────────────────────

class RemoveCountryRegionSettingsData(BaseModel):
    """Void method — Bing returns `{"d": null}`; no payload fields."""
    model_config = ConfigDict(extra="allow")


class RemoveCountryRegionSettingsResult(ToolResult):
    data: RemoveCountryRegionSettingsData | None = None
