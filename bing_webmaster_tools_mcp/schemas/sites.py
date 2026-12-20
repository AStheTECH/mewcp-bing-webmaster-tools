from pydantic import BaseModel, ConfigDict, Field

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


# ── get_site_roles ──────────────────────────────────────────────────────────

class SiteRoleEntry(BaseModel):
    """One SiteRoles entry. Field names are Bing's PascalCase, verbatim. Contains users' emails."""
    model_config = ConfigDict(extra="allow")

    Date: str | None = None          # .NET JSON date, e.g. "/Date(1316156400000-0700)/"
    DelegatedCode: str | None = None
    DelegatedCodeOwnerEmail: str | None = None
    DelegatorEmail: str | None = None
    Email: str | None = None
    Expired: bool | None = None
    Role: int | None = Field(
        default=None,
        description="SiteRoles.UserRole enum: Administrator=0, ReadOnly=1, ReadWrite=2.",
    )
    Site: str | None = None
    VerificationSite: str | None = None


class SiteRolesData(BaseModel):
    model_config = ConfigDict(extra="allow")

    count: int
    roles: list[SiteRoleEntry]


class SiteRolesResult(ToolResult):
    data: SiteRolesData | None = None


# ── get_site_moves ──────────────────────────────────────────────────────────

class SiteMoveEntry(BaseModel):
    """One SiteMoveSettings entry. Field names are Bing's PascalCase, verbatim."""
    model_config = ConfigDict(extra="allow")

    Date: str | None = None          # .NET JSON date, e.g. "/Date(1316156400000-0700)/"
    MoveScope: int | None = Field(
        default=None,
        description="SiteMoveSettings.Scope enum: Domain=0, Host=1, Directory=2.",
    )
    MoveType: int | None = Field(
        default=None,
        description="SiteMoveSettings.Type enum: Local=0, Global=1.",
    )
    SourceUrl: str | None = None
    TargetUrl: str | None = None


class SiteMovesData(BaseModel):
    model_config = ConfigDict(extra="allow")

    count: int
    moves: list[SiteMoveEntry]


class SiteMovesResult(ToolResult):
    data: SiteMovesData | None = None
