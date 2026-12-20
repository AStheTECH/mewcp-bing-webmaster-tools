from pydantic import BaseModel, ConfigDict
from ._base import ToolResult


class FeedData(BaseModel):
    model_config = ConfigDict(extra="allow")

    Compressed: bool | None = None
    FileSize: int | None = None
    LastCrawled: str | None = None   # .NET JSON date, e.g. "/Date(1315781995040-0700)/"
    Status: str | None = None
    Submitted: str | None = None     # .NET JSON date
    Type: str | None = None
    Url: str | None = None           # feedUrl input for remove_feed
    UrlCount: int | None = None


class GetFeedsData(BaseModel):
    model_config = ConfigDict(extra="allow")

    count: int
    feeds: list[FeedData]


class GetFeedsResult(ToolResult):
    data: GetFeedsData | None = None


class SubmitFeedData(BaseModel):
    """Void method — Bing returns `{"d": null}`; no payload fields."""
    model_config = ConfigDict(extra="allow")


class SubmitFeedResult(ToolResult):
    data: SubmitFeedData | None = None


class RemoveFeedData(BaseModel):
    """Void method — Bing returns `{"d": null}`; no payload fields."""
    model_config = ConfigDict(extra="allow")


class RemoveFeedResult(ToolResult):
    data: RemoveFeedData | None = None


class FeedDetailsData(BaseModel):
    """Child feeds of a sitemap index; each entry is the same Bing `Feed` type as get_feeds."""
    model_config = ConfigDict(extra="allow")

    count: int
    feeds: list[FeedData]


class FeedDetailsResult(ToolResult):
    data: FeedDetailsData | None = None
