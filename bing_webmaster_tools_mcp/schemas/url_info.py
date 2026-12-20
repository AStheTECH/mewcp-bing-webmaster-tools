from pydantic import BaseModel, ConfigDict
from ._base import ToolResult


class UrlInfoData(BaseModel):
    model_config = ConfigDict(extra="allow")

    AnchorCount: int | None = None
    DiscoveryDate: str | None = None       # .NET JSON date, e.g. "/Date(1315349995266-0700)/"
    DocumentSize: int | None = None
    HttpStatus: int | None = None
    IsPage: bool | None = None
    LastCrawledDate: str | None = None     # .NET JSON date
    TotalChildUrlCount: int | None = None
    Url: str | None = None


class UrlInfoResult(ToolResult):
    data: UrlInfoData | None = None


class UrlTrafficInfoData(BaseModel):
    model_config = ConfigDict(extra="allow")

    Clicks: int | None = None
    Impressions: int | None = None
    IsPage: bool | None = None
    Url: str | None = None


class UrlTrafficInfoResult(ToolResult):
    data: UrlTrafficInfoData | None = None


class ChildrenUrlInfoData(BaseModel):
    """One element of the `d` list."""
    model_config = ConfigDict(extra="allow")

    AnchorCount: int | None = None
    DiscoveryDate: str | None = None       # .NET JSON date, e.g. "/Date(1315349995284-0700)/"
    DocumentSize: int | None = None
    HttpStatus: int | None = None
    IsPage: bool | None = None
    LastCrawledDate: str | None = None     # .NET JSON date
    TotalChildUrlCount: int | None = None
    Url: str | None = None


class ChildrenUrlInfoListData(BaseModel):
    model_config = ConfigDict(extra="allow")

    count: int
    urls: list[ChildrenUrlInfoData]


class ChildrenUrlInfoResult(ToolResult):
    data: ChildrenUrlInfoListData | None = None


class ChildrenUrlTrafficInfoData(BaseModel):
    """One element of the `d` list."""
    model_config = ConfigDict(extra="allow")

    Clicks: int | None = None
    Impressions: int | None = None
    IsPage: bool | None = None
    Url: str | None = None


class ChildrenUrlTrafficInfoListData(BaseModel):
    model_config = ConfigDict(extra="allow")

    count: int
    urls: list[ChildrenUrlTrafficInfoData]


class ChildrenUrlTrafficInfoResult(ToolResult):
    data: ChildrenUrlTrafficInfoListData | None = None
