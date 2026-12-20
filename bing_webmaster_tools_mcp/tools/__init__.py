"""MewCP Bing Webmaster Tools tool registration."""

from fastmcp import FastMCP

from .sites_tools import register_sites_tools
from .url_submission_tools import register_url_submission_tools
from .traffic_tools import register_traffic_tools
from .crawl_tools import register_crawl_tools
from .feeds_tools import register_feeds_tools
from .url_info_tools import register_url_info_tools
from .keywords_tools import register_keywords_tools
from .links_tools import register_links_tools
from .blocking_tools import register_blocking_tools
from .site_settings_tools import register_site_settings_tools


def register_tools(mcp: FastMCP) -> None:
    register_sites_tools(mcp)
    register_url_submission_tools(mcp)
    register_traffic_tools(mcp)
    register_crawl_tools(mcp)
    register_feeds_tools(mcp)
    register_url_info_tools(mcp)
    register_keywords_tools(mcp)
    register_links_tools(mcp)
    register_blocking_tools(mcp)
    register_site_settings_tools(mcp)
