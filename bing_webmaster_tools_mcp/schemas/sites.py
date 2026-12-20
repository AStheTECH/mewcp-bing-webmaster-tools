from pydantic import BaseModel, ConfigDict

from ._base import ToolResult


# ── get_user_sites ──────────────────────────────────────────────────────────

class SiteData(BaseModel):
    """One site entry from GetUserSites (Bing's `Site` object)."""
    model_config = ConfigDict(extra="allow")

    AuthenticationCode: str | None = None
    DnsVerificationCode: str | None = None
    IsVerified: bool | None = None
    Url: str | None = None      # the siteUrl consumed by every other site-scoped tool


class UserSitesData(BaseModel):
    model_config = ConfigDict(extra="allow")

    count: int
    sites: list[SiteData]


class UserSitesResult(ToolResult):
    data: UserSitesData | None = None


# ── add_site (void) ─────────────────────────────────────────────────────────

class AddSiteData(BaseModel):
    """AddSite returns no payload; the result carries `data=None` on success."""
    model_config = ConfigDict(extra="allow")


class AddSiteResult(ToolResult):
    data: AddSiteData | None = None


# ── verify_site (UPDATE: before + after) ────────────────────────────────────

class VerifySiteData(BaseModel):
    model_config = ConfigDict(extra="allow")

    before: bool | None = None   # IsVerified from GetUserSites before the call; None if the site was not listed
    after: bool                  # Boolean returned by VerifySite


class VerifySiteResult(ToolResult):
    data: VerifySiteData | None = None


# ── remove_site (void) ──────────────────────────────────────────────────────

class RemoveSiteData(BaseModel):
    """RemoveSite returns no payload; the result carries `data=None` on success."""
    model_config = ConfigDict(extra="allow")


class RemoveSiteResult(ToolResult):
    data: RemoveSiteData | None = None
