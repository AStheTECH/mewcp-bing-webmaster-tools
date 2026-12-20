"""MewCP Bing Webmaster Tools tool registration."""

from fastmcp import FastMCP

from .sites_tools import register_sites_tools
from .url_submission_tools import register_url_submission_tools
from .traffic_tools import register_traffic_tools
from .crawl_tools import register_crawl_tools
from .feeds_tools import register_feeds_tools
from .url_info_tools import register_url_info_tools


def register_tools(mcp: FastMCP) -> None:
    register_sites_tools(mcp)
    register_url_submission_tools(mcp)
    register_traffic_tools(mcp)
    register_crawl_tools(mcp)
    register_feeds_tools(mcp)
    register_url_info_tools(mcp)
