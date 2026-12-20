from pydantic import BaseModel, ConfigDict, Field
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


# ── add_blocked_url (void) ──────────────────────────────────────────────────

class AddBlockedUrlData(BaseModel):
    """Void method — Bing returns `{"d": null}`; no payload fields."""
    model_config = ConfigDict(extra="allow")


class AddBlockedUrlResult(ToolResult):
    data: AddBlockedUrlData | None = None


# ── remove_blocked_url (void) ───────────────────────────────────────────────

class RemoveBlockedUrlData(BaseModel):
    """Void method — Bing returns `{"d": null}`; no payload fields."""
    model_config = ConfigDict(extra="allow")


class RemoveBlockedUrlResult(ToolResult):
    data: RemoveBlockedUrlData | None = None


# ── add_page_preview_block (void) ───────────────────────────────────────────

class AddPagePreviewBlockData(BaseModel):
    """Void method — Bing returns `{"d": null}`; no payload fields."""
    model_config = ConfigDict(extra="allow")


class AddPagePreviewBlockResult(ToolResult):
    data: AddPagePreviewBlockData | None = None


# ── remove_page_preview_block (void) ────────────────────────────────────────

class RemovePagePreviewBlockData(BaseModel):
    """Void method — Bing returns `{"d": null}`; no payload fields."""
    model_config = ConfigDict(extra="allow")


class RemovePagePreviewBlockResult(ToolResult):
    data: RemovePagePreviewBlockData | None = None


# ── get_active_page_preview_blocks ──────────────────────────────────────────

class PagePreviewBlockEntry(BaseModel):
    """One PagePreview entry. Field names are Bing's PascalCase, verbatim.

    Microsoft documents no fields; shape is from the live probe (2026-12-20).
    """
    model_config = ConfigDict(extra="allow")

    Url: str | None = None
    SiteUrl: str | None = None
    BlockReason: int | None = Field(
        default=None,
        description="Reason number sent to add_page_preview_block: 0 = Unknown, "
                    "1 = ContentNeedsToBeRemoved, 2 = PoorQualityAndIncorrect.",
    )
    Reason: str | None = Field(
        default=None,
        description="Name of the reason, or the number as text for values without a name.",
    )
    Action: int | None = Field(default=None, description="Meaning not documented.")
    RefreshReason: int | None = Field(default=None, description="Meaning not documented.")
    SubmitDate: str | None = None    # .NET JSON date, e.g. "/Date(1797789368478)/"
    UserId: str | None = None        # opaque ID of the account that added the block


class PagePreviewBlocksData(BaseModel):
    model_config = ConfigDict(extra="allow")

    count: int
    blocks: list[PagePreviewBlockEntry]


class PagePreviewBlocksResult(ToolResult):
    data: PagePreviewBlocksData | None = None
