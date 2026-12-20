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
