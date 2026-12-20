"""Configuration for MewCP Bing Webmaster Tools MCP Server."""

import logging
import os

SERVER_VERSION = "v1.2.0"
BREAKING_CHANGES: list[dict] = []

# `webmaster.manage` grants read AND write access. The server's write tools (add/verify/remove
# site, submit URL/feed, remove feed) need it, and it already covers every read tool, so
# `webmaster.read` would be redundant.
SCOPES = [
    "webmaster.manage",
]

BING_WEBMASTER_API_BASE = "https://ssl.bing.com/webmaster/api.svc/json"

CONNECT_TIMEOUT = 5    # TCP connection — fixed across all servers
# Bing publishes no latency SLA. Every method is a synchronous JSON call (no async job
# endpoints); the heaviest ones return aggregated traffic/crawl statistics for a whole site,
# so 30s leaves headroom for those without letting a hung call stall a tool indefinitely.
READ_TIMEOUT = 30


def configure_logging() -> None:
    log_level = os.environ.get("LOG_LEVEL", "INFO").upper()
    try:
        from pythonjsonlogger import jsonlogger
        handler = logging.StreamHandler()
        handler.setFormatter(
            jsonlogger.JsonFormatter(fmt="%(asctime)s %(name)s %(levelname)s %(message)s")
        )
    except ImportError:
        handler = logging.StreamHandler()
    root = logging.getLogger()
    root.handlers.clear()
    root.addHandler(handler)
    root.setLevel(log_level)
