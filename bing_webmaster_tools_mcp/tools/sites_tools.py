"""Sites group: get_user_sites, add_site, verify_site, remove_site, get_site_roles, get_site_moves."""

import logging

from fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field

from .. import service
from ..config import CONNECT_TIMEOUT, READ_TIMEOUT
from ..logging_utils import ToolLogger
from ..schemas.sites import (
    AddSiteResult,
    RemoveSiteResult,
    SiteData,
    SiteMoveEntry,
    SiteMovesData,
    SiteMovesResult,
    SiteRoleEntry,
    SiteRolesData,
    SiteRolesResult,
    UserSitesData,
    UserSitesResult,
    VerifySiteData,
    VerifySiteResult,
)
from ._helpers import _err, _handle_request_exc, _upstream_err

logger = logging.getLogger("bing-webmaster-tools-mcp.tools.sites")


def _norm_url(url: str) -> str:
    return url.strip().rstrip("/").lower()


def register_sites_tools(mcp: FastMCP) -> None:

    @mcp.tool(
        name="get_user_sites",
        description=(
            "Gets the sites in the user's Bing Webmaster Tools account. Returns each site's Url, "
            "IsVerified flag, AuthenticationCode and DnsVerificationCode; `Url` is the `site_url` "
            "that every other site-scoped tool takes."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=True),
    )
    def get_user_sites() -> UserSitesResult:
        tlog = ToolLogger(logger, "get_user_sites")

        try:
            data, status, retry_after = service.api_request(
                "GET", "/GetUserSites",
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
            )
            if 200 <= status < 300:
                sites = [SiteData(**s) for s in (data or [])]
                tlog.success()
                return UserSitesResult(
                    success=True, statusCode=status,
                    data=UserSitesData(count=len(sites), sites=sites),
                )
            return _upstream_err(UserSitesResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(UserSitesResult, tlog, exc)

    @mcp.tool(
        name="add_site",
        description=(
            "Adds a site to the user's Bing Webmaster Tools account and returns no data. "
            "Does not error if the site was already added; the site must still be verified "
            "afterwards with `verify_site`."
        ),
        annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=False, openWorldHint=True),
    )
    def add_site(
        site_url: str = Field(description="URL of the site to add, e.g. `http://example.com`."),
    ) -> AddSiteResult:
        tlog = ToolLogger(logger, "add_site")

        if not site_url or not site_url.strip():
            return _err(AddSiteResult, tlog, "VALIDATION_ERROR", "site_url must not be empty", 400)

        try:
            data, status, retry_after = service.api_request(
                "POST", "/AddSite",
                body={"siteUrl": site_url.strip()},
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
            )
            if 200 <= status < 300:
                tlog.success()
                return AddSiteResult(success=True, statusCode=status)
            return _upstream_err(AddSiteResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(AddSiteResult, tlog, exc)

    @mcp.tool(
        name="verify_site",
        description=(
            "Attempts to verify ownership of a site already in the user's account. Returns "
            "`before` (the site's IsVerified value from `get_user_sites` just prior to the call, "
            "null if the site is not listed) and `after` (the Boolean result of the verification). "
            "Fails with NotAuthorized if the site was not added first with `add_site`. "
            "The `before` value is read from `get_user_sites` immediately before the call. "
            "Call `get_user_sites` first to find the exact site URL and its verification codes."
        ),
        annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=False, openWorldHint=True),
    )
    def verify_site(
        site_url: str = Field(
            description="URL of the site to verify, e.g. `http://example.com`. "
                        "Must already be in the user's site list (see `get_user_sites`)."
        ),
    ) -> VerifySiteResult:
        tlog = ToolLogger(logger, "verify_site")

        if not site_url or not site_url.strip():
            return _err(VerifySiteResult, tlog, "VALIDATION_ERROR", "site_url must not be empty", 400)

        try:
            # Pre-read: current IsVerified state for this site.
            sites, status, retry_after = service.api_request(
                "GET", "/GetUserSites",
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
            )
            if not (200 <= status < 300):
                return _upstream_err(VerifySiteResult, tlog, status, sites, retry_after)

            wanted = _norm_url(site_url)
            before = None
            for entry in sites or []:
                if isinstance(entry, dict) and _norm_url(str(entry.get("Url") or "")) == wanted:
                    is_verified = entry.get("IsVerified")
                    before = is_verified if isinstance(is_verified, bool) else None
                    break

            data, status, retry_after = service.api_request(
                "POST", "/VerifySite",
                body={"siteUrl": site_url.strip()},
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
            )
            if 200 <= status < 300:
                tlog.success()
                return VerifySiteResult(
                    success=True, statusCode=status,
                    data=VerifySiteData(before=before, after=data),
                )
            return _upstream_err(VerifySiteResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(VerifySiteResult, tlog, exc)

    @mcp.tool(
        name="remove_site",
        description=(
            "DESTRUCTIVE — REQUIRES EXPLICIT USER CONFIRMATION BEFORE CALLING. "
            "Removes the site from the user's Bing Webmaster Tools account and returns no data. "
            "This action cannot be undone by this server — the site's entry and its verification "
            "status in the account are lost. "
            "NEVER call this tool autonomously or as part of an automated flow. "
            "You MUST stop, tell the user exactly which site will be removed and that it is "
            "permanent, and wait for their explicit written confirmation before proceeding."
        ),
        annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=True, openWorldHint=True),
    )
    def remove_site(
        site_url: str = Field(
            description="URL of the site to remove, e.g. `http://example.com`. "
                        "Use the `Url` value from `get_user_sites`."
        ),
    ) -> RemoveSiteResult:
        tlog = ToolLogger(logger, "remove_site")

        if not site_url or not site_url.strip():
            return _err(RemoveSiteResult, tlog, "VALIDATION_ERROR", "site_url must not be empty", 400)

        try:
            data, status, retry_after = service.api_request(
                "POST", "/RemoveSite",
                body={"siteUrl": site_url.strip()},
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
            )
            if 200 <= status < 300:
                tlog.success()
                return RemoveSiteResult(success=True, statusCode=status)
            return _upstream_err(RemoveSiteResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(RemoveSiteResult, tlog, exc)

    @mcp.tool(
        name="get_site_roles",
        description=(
            "Gets the users who have access to a site, returning users' email addresses and roles "
            "(Role: Administrator=0, ReadOnly=1, ReadWrite=2) plus delegation details "
            "(DelegatorEmail, DelegatedCode, DelegatedCodeOwnerEmail), Site, VerificationSite, "
            "Expired and Date, a .NET JSON date string."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=True),
    )
    def get_site_roles(
        site_url: str = Field(description="Site URL as registered in Bing Webmaster Tools, e.g. 'http://example.com'."),
        include_all_subdomains: bool = Field(
            description="Required boolean (true/false): whether to also include roles on all of the site's subdomains."
        ),
    ) -> SiteRolesResult:
        tlog = ToolLogger(logger, "get_site_roles")

        if not site_url or not site_url.strip():
            return _err(SiteRolesResult, tlog, "VALIDATION_ERROR", "site_url must not be empty", 400)

        try:
            data, status, retry_after = service.api_request(
                "GET", "/GetSiteRoles",
                params={
                    "siteUrl": site_url,
                    "includeAllSubdomains": "true" if include_all_subdomains else "false",
                },
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
            )
            if 200 <= status < 300:
                items = data or []
                roles = [SiteRoleEntry(**item) for item in items]
                tlog.success()
                return SiteRolesResult(
                    success=True, statusCode=status,
                    data=SiteRolesData(count=len(roles), roles=roles),
                )
            return _upstream_err(SiteRolesResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(SiteRolesResult, tlog, exc)

    @mcp.tool(
        name="get_site_moves",
        description=(
            "Gets the site moves recorded for a site. Returns one entry per move with SourceUrl, "
            "TargetUrl, MoveScope (Domain=0, Host=1, Directory=2), MoveType (Local=0, Global=1) "
            "and Date, a .NET JSON date string."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=True),
    )
    def get_site_moves(
        site_url: str = Field(description="Site URL as registered in Bing Webmaster Tools, e.g. 'http://example.com'."),
    ) -> SiteMovesResult:
        tlog = ToolLogger(logger, "get_site_moves")

        if not site_url or not site_url.strip():
            return _err(SiteMovesResult, tlog, "VALIDATION_ERROR", "site_url must not be empty", 400)

        try:
            data, status, retry_after = service.api_request(
                "GET", "/GetSiteMoves", params={"siteUrl": site_url},
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
            )
            if 200 <= status < 300:
                items = data or []
                moves = [SiteMoveEntry(**item) for item in items]
                tlog.success()
                return SiteMovesResult(
                    success=True, statusCode=status,
                    data=SiteMovesData(count=len(moves), moves=moves),
                )
            return _upstream_err(SiteMovesResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(SiteMovesResult, tlog, exc)
