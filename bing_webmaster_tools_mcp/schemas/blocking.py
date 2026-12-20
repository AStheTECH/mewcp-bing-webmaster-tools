from pydantic import BaseModel, ConfigDict
from ._base import ToolResult


class BlockedUrlEntry(BaseModel):
    """One BlockedUrl entry. Field names are Bing's PascalCase, verbatim."""
    model_config = ConfigDict(extra="allow")

    Url: str | None = None
    Date: str | None = None          # .NET JSON date, e.g. "/Date(1316156400000-0700)/"
    DaysToExpire: int | None = None
    EntityType: int | None = None    # BlockedUrlEntityType: 0 = Page, 1 = Directory
    RequestType: int | None = None   # BlockedUrlRequestType: 0 = CacheOnly, 1 = FullRemoval


class BlockedUrlsData(BaseModel):
    model_config = ConfigDict(extra="allow")

    count: int
    blocked_urls: list[BlockedUrlEntry]


class BlockedUrlsResult(ToolResult):
    data: BlockedUrlsData | None = None
