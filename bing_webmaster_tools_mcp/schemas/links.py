from pydantic import BaseModel, ConfigDict
from ._base import ToolResult


class LinkCountEntry(BaseModel):
    """One LinkCount entry. Field names are Bing's PascalCase, verbatim."""
    model_config = ConfigDict(extra="allow")

    Count: int | None = None
    Url: str | None = None


class LinkCountsData(BaseModel):
    """One page of a LinkCounts response."""
    model_config = ConfigDict(extra="allow")

    count: int
    Links: list[LinkCountEntry]
    TotalPages: int | None = None    # request page 0 .. TotalPages - 1


class LinkCountsResult(ToolResult):
    data: LinkCountsData | None = None


class LinkDetailEntry(BaseModel):
    """One LinkDetail entry. Field names are Bing's PascalCase, verbatim."""
    model_config = ConfigDict(extra="allow")

    AnchorText: str | None = None
    Url: str | None = None


class UrlLinksData(BaseModel):
    """One page of a LinkDetails response."""
    model_config = ConfigDict(extra="allow")

    count: int
    Details: list[LinkDetailEntry]
    TotalPages: int | None = None    # request page 0 .. TotalPages - 1


class UrlLinksResult(ToolResult):
    data: UrlLinksData | None = None
