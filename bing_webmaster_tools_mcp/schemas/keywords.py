from pydantic import BaseModel, ConfigDict
from ._base import ToolResult


class KeywordData(BaseModel):
    """One Keyword object. Field names are Bing's PascalCase, verbatim."""
    model_config = ConfigDict(extra="allow")

    Query: str | None = None
    Impressions: int | None = None
    BroadImpressions: int | None = None


class KeywordResult(ToolResult):
    data: KeywordData | None = None


class KeywordStatsEntry(BaseModel):
    """One KeywordStats entry. Field names are Bing's PascalCase, verbatim."""
    model_config = ConfigDict(extra="allow")

    Query: str | None = None
    Date: str | None = None          # .NET JSON date, e.g. "/Date(1316156400000-0700)/"
    Impressions: int | None = None
    BroadImpressions: int | None = None


class KeywordStatsData(BaseModel):
    model_config = ConfigDict(extra="allow")

    count: int
    stats: list[KeywordStatsEntry]


class KeywordStatsResult(ToolResult):
    data: KeywordStatsData | None = None


class RelatedKeywordEntry(BaseModel):
    """One Keyword entry of a related-keywords list. Field names are Bing's PascalCase, verbatim."""
    model_config = ConfigDict(extra="allow")

    Query: str | None = None
    Impressions: int | None = None
    BroadImpressions: int | None = None


class RelatedKeywordsData(BaseModel):
    model_config = ConfigDict(extra="allow")

    count: int
    keywords: list[RelatedKeywordEntry]


class RelatedKeywordsResult(ToolResult):
    data: RelatedKeywordsData | None = None
