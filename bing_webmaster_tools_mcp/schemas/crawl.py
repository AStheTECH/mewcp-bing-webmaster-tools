from pydantic import BaseModel, ConfigDict
from ._base import ToolResult


class CrawlStatsEntry(BaseModel):
    """One daily CrawlStats entry. Field names are Bing's PascalCase, verbatim."""
    model_config = ConfigDict(extra="allow")

    AllOtherCodes: int | None = None
    BlockedByRobotsTxt: int | None = None
    Code2xx: int | None = None
    Code301: int | None = None
    Code302: int | None = None
    Code4xx: int | None = None
    Code5xx: int | None = None
    ContainsMalware: int | None = None
    CrawlErrors: int | None = None
    CrawledPages: int | None = None
    Date: str | None = None          # .NET JSON date, e.g. "/Date(1316156400000-0700)/"
    InIndex: int | None = None
    InLinks: int | None = None


class CrawlStatsData(BaseModel):
    model_config = ConfigDict(extra="allow")

    count: int
    stats: list[CrawlStatsEntry]


class CrawlStatsResult(ToolResult):
    data: CrawlStatsData | None = None


class CrawlIssueEntry(BaseModel):
    """One UrlWithCrawlIssues entry. Field names are Bing's PascalCase, verbatim."""
    model_config = ConfigDict(extra="allow")

    HttpCode: int | None = None
    Issues: int | None = None        # integer code of Bing's CrawlIssues enum (values not documented)
    Url: str | None = None
    InLinks: int | None = None


class CrawlIssuesData(BaseModel):
    model_config = ConfigDict(extra="allow")

    count: int
    issues: list[CrawlIssueEntry]


class CrawlIssuesResult(ToolResult):
    data: CrawlIssuesData | None = None


class CrawlSettingsData(BaseModel):
    """CrawlSettings object. Field names are Bing's PascalCase, verbatim."""
    model_config = ConfigDict(extra="allow")

    CrawlBoostAvailable: bool | None = None   # live response; not in Microsoft's sample
    CrawlBoostEnabled: bool | None = None     # live response; not in Microsoft's sample
    CrawlRate: list[int] | None = None   # 24 integers; meaning of positions/values not documented


class CrawlSettingsResult(ToolResult):
    data: CrawlSettingsData | None = None


class FetchedUrlEntry(BaseModel):
    """One FetchedUrl entry. Field names are Bing's PascalCase, verbatim."""
    model_config = ConfigDict(extra="allow")

    Url: str | None = None           # url input for get_fetched_url_details
    Date: str | None = None          # .NET JSON date, e.g. "/Date(1316156400000-0700)/"
    Fetched: bool | None = None
    Expired: bool | None = None


class FetchedUrlsData(BaseModel):
    model_config = ConfigDict(extra="allow")

    count: int
    urls: list[FetchedUrlEntry]


class FetchedUrlsResult(ToolResult):
    data: FetchedUrlsData | None = None


class FetchedUrlDetailsData(BaseModel):
    """FetchedUrlDetails object. Field names are Bing's PascalCase, verbatim."""
    model_config = ConfigDict(extra="allow")

    Url: str | None = None
    Date: str | None = None          # .NET JSON date
    Status: str | None = None
    Headers: str | None = None       # format not documented by Bing
    Document: str | None = None      # format not documented by Bing


class FetchedUrlDetailsResult(ToolResult):
    data: FetchedUrlDetailsData | None = None


# ── fetch_url (CREATE, void) ────────────────────────────────────────────────

class FetchUrlData(BaseModel):
    """Void method — Bing returns `{"d": null}`; no payload fields."""
    model_config = ConfigDict(extra="allow")


class FetchUrlResult(ToolResult):
    data: FetchUrlData | None = None


# ── save_crawl_settings (UPDATE: before + after) ────────────────────────────

class SaveCrawlSettingsData(BaseModel):
    model_config = ConfigDict(extra="allow")

    before: CrawlSettingsData | None = None   # GetCrawlSettings just before the save
    after: CrawlSettingsData | None = None    # GetCrawlSettings after the save; None if that re-read failed


class SaveCrawlSettingsResult(ToolResult):
    data: SaveCrawlSettingsData | None = None
