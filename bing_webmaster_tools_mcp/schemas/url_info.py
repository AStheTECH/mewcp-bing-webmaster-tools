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
