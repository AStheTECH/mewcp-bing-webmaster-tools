"""Traffic group schemas: daily rank-and-traffic, query, and page statistics."""

from pydantic import BaseModel, ConfigDict

from ._base import ToolResult


class RankAndTrafficStatsData(BaseModel):
    """One element of the `d` list."""
    model_config = ConfigDict(extra="allow")

    Clicks: int | None = None
    Date: str | None = None           # .NET date string, e.g. "/Date(1316156400000-0700)/"
    Impressions: int | None = None


class RankAndTrafficStatsListData(BaseModel):
    model_config = ConfigDict(extra="allow")

    count: int
    stats: list[RankAndTrafficStatsData]


class RankAndTrafficStatsResult(ToolResult):
    data: RankAndTrafficStatsListData | None = None


class QueryStatsData(BaseModel):
    """One element of the `d` list."""
    model_config = ConfigDict(extra="allow")

    AvgClickPosition: float | None = None
    AvgImpressionPosition: float | None = None
    Clicks: int | None = None
    Date: str | None = None           # .NET date string, e.g. "/Date(1316156400000-0700)/"
    Impressions: int | None = None
    Query: str | None = None


class QueryStatsListData(BaseModel):
    model_config = ConfigDict(extra="allow")

    count: int
    stats: list[QueryStatsData]


class QueryStatsResult(ToolResult):
    data: QueryStatsListData | None = None


class PageStatsData(BaseModel):
    """One element of the `d` list."""
    model_config = ConfigDict(extra="allow")

    AvgClickPosition: float | None = None
    AvgImpressionPosition: float | None = None
    Clicks: int | None = None
    Date: str | None = None           # .NET date string, e.g. "/Date(1316156400000-0700)/"
    Impressions: int | None = None
    Query: str | None = None


class PageStatsListData(BaseModel):
    model_config = ConfigDict(extra="allow")

    count: int
    stats: list[PageStatsData]


class PageStatsResult(ToolResult):
    data: PageStatsListData | None = None


class QueryPageStatsData(BaseModel):
    """One element of the `d` list."""
    model_config = ConfigDict(extra="allow")

    AvgClickPosition: float | None = None
    AvgImpressionPosition: float | None = None
    Clicks: int | None = None
    Date: str | None = None           # .NET date string, e.g. "/Date(1316156400000-0700)/"
    Impressions: int | None = None
    Query: str | None = None


class QueryPageStatsListData(BaseModel):
    model_config = ConfigDict(extra="allow")

    count: int
    stats: list[QueryPageStatsData]


class QueryPageStatsResult(ToolResult):
    data: QueryPageStatsListData | None = None


class PageQueryStatsData(BaseModel):
    """One element of the `d` list."""
    model_config = ConfigDict(extra="allow")

    AvgClickPosition: float | None = None
    AvgImpressionPosition: float | None = None
    Clicks: int | None = None
    Date: str | None = None           # .NET date string, e.g. "/Date(1316156400000-0700)/"
    Impressions: int | None = None
    Query: str | None = None


class PageQueryStatsListData(BaseModel):
    model_config = ConfigDict(extra="allow")

    count: int
    stats: list[PageQueryStatsData]


class PageQueryStatsResult(ToolResult):
    data: PageQueryStatsListData | None = None


class QueryTrafficStatsData(BaseModel):
    """One element of the `d` list."""
    model_config = ConfigDict(extra="allow")

    Clicks: int | None = None
    Date: str | None = None           # .NET date string, e.g. "/Date(1316156400000-0700)/"
    Impressions: int | None = None


class QueryTrafficStatsListData(BaseModel):
    model_config = ConfigDict(extra="allow")

    count: int
    stats: list[QueryTrafficStatsData]


class QueryTrafficStatsResult(ToolResult):
    data: QueryTrafficStatsListData | None = None


class QueryPageDetailStatsData(BaseModel):
    """One element of the `d` list."""
    model_config = ConfigDict(extra="allow")

    Clicks: int | None = None
    Date: str | None = None           # .NET date string, e.g. "/Date(1316156400000-0700)/"
    Impressions: int | None = None
    Position: int | None = None


class QueryPageDetailStatsListData(BaseModel):
    model_config = ConfigDict(extra="allow")

    count: int
    stats: list[QueryPageDetailStatsData]


class QueryPageDetailStatsResult(ToolResult):
    data: QueryPageDetailStatsListData | None = None
