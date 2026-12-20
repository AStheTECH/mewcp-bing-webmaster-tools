**Manage your Bing Webmaster Tools sites, sitemaps, URL submissions and search traffic data from any MCP client.**

A Model Context Protocol (MCP) server that exposes Bing Webmaster Tools' API for site management, URL and sitemap submission, crawl diagnostics and search performance reporting.


## Overview

The mewcp-bing-webmaster-tools MCP Server provides OAuth-based access to a user's Bing Webmaster Tools account:

- Add, verify, list and remove sites in the account
- Submit URLs (single or batch) and feeds/sitemaps to Bing, and check the URL submission quota
- Read daily traffic, query and page statistics, crawl statistics and crawl issues, and per-URL index details

Perfect for:

- Getting new or updated pages indexed quickly by Bing
- Monitoring search clicks, impressions and average positions by query and by page
- Auditing crawl errors, index coverage and sitemap status for a site


## Tools

18 tools, grouped below by area.

### Sites

<details>
<summary><code>get_user_sites</code> — List the sites in the account</summary>

Gets the sites in the user's Bing Webmaster Tools account. Returns each site's Url, IsVerified flag, AuthenticationCode and DnsVerificationCode; `Url` is the `site_url` that every other site-scoped tool takes.

**Inputs:**
```
(none)
```

**Output `data` schema:**

```typescript
{
  count: number;
  sites: {
    AuthenticationCode: string | null;
    DnsVerificationCode: string | null;
    IsVerified: boolean | null;
    Url: string | null;
  }[];
}
```

</details>


<details>
<summary><code>add_site</code> — Add a site to the account</summary>

Adds a site to the user's Bing Webmaster Tools account and returns no data. Does not error if the site was already added; the site must still be verified afterwards with `verify_site`.

**Inputs:**
```
- `site_url` (string, required) — URL of the site to add, e.g. `http://example.com`.
```

**Output `data` schema:**

```typescript
null  // no payload on success
```

</details>


<details>
<summary><code>verify_site</code> — Verify ownership of a site</summary>

Attempts to verify ownership of a site already in the user's account. Returns `before` (the site's IsVerified value from `get_user_sites` just prior to the call, null if the site is not listed) and `after` (the Boolean result of the verification). Fails with NotAuthorized if the site was not added first with `add_site`. The `before` value is read from `get_user_sites` immediately before the call. Call `get_user_sites` first to find the exact site URL and its verification codes.

**Inputs:**
```
- `site_url` (string, required) — URL of the site to verify, e.g. `http://example.com`. Must already be in the user's site list (see `get_user_sites`).
```

**Output `data` schema:**

```typescript
{
  before: boolean | null;
  after: boolean;
}
```

</details>


<details>
<summary><code>remove_site</code> — Remove a site from the account (destructive)</summary>

DESTRUCTIVE — REQUIRES EXPLICIT USER CONFIRMATION BEFORE CALLING. Removes the site from the user's Bing Webmaster Tools account and returns no data. This action cannot be undone by this server — the site's entry and its verification status in the account are lost. NEVER call this tool autonomously or as part of an automated flow. You MUST stop, tell the user exactly which site will be removed and that it is permanent, and wait for their explicit written confirmation before proceeding.

**Inputs:**
```
- `site_url` (string, required) — URL of the site to remove, e.g. `http://example.com`. Use the `Url` value from `get_user_sites`.
```

**Output `data` schema:**

```typescript
null  // no payload on success
```

</details>


### URL Submission

<details>
<summary><code>submit_url</code> — Submit one URL for indexing</summary>

Submits one URL to Bing for indexing and returns no data on success. Submissions are limited by the site's URL submission quota; call `get_url_submission_quota` first to see how many can be submitted.

**Inputs:**
```
- `site_url` (string, required) — URL of the verified site in Bing Webmaster Tools, e.g. 'http://example.com'.
- `url` (string, required) — Full URL to submit for indexing, e.g. 'http://example.com/url1.html'.
```

**Output `data` schema:**

```typescript
null  // no payload on success
```

</details>


<details>
<summary><code>submit_url_batch</code> — Submit a batch of URLs for indexing</summary>

Submits a batch of URLs to Bing for indexing and returns no data on success. A batch holds at most 500 URLs, and fewer if that exceeds the available quota; call `get_url_submission_quota` first to see how many can be submitted.

**Inputs:**
```
- `site_url` (string, required) — URL of the verified site in Bing Webmaster Tools, e.g. 'http://example.com'.
- `url_list` (string[], required) — Full URLs to submit for indexing, e.g. ['http://example.com/url1', 'http://example.com/url2']. Between 1 and 500 entries.
```

**Output `data` schema:**

```typescript
null  // no payload on success
```

</details>


<details>
<summary><code>get_url_submission_quota</code> — Check the URL submission quota</summary>

Returns the site's URL submission quota as DailyQuota and MonthlyQuota. Call it before `submit_url` or `submit_url_batch` to see how many URLs can be submitted.

**Inputs:**
```
- `site_url` (string, required) — URL of the verified site in Bing Webmaster Tools, e.g. 'http://example.com'.
```

**Output `data` schema:**

```typescript
{
  DailyQuota: number | null;
  MonthlyQuota: number | null;
}
```

</details>


### Traffic

<details>
<summary><code>get_rank_and_traffic_stats</code> — Daily clicks and impressions for a site</summary>

Gets daily traffic statistics for a site, returning a list of clicks and impressions by date. Updated daily; counts Web, Chat, News, Images, Videos and Knowledge Panel traffic from March 24th, 2023 onwards.

**Inputs:**
```
- `site_url` (string, required) — Site URL exactly as registered in Bing Webmaster Tools, e.g. 'http://example.com'.
```

**Output `data` schema:**

```typescript
{
  count: number;
  stats: {
    Clicks: number | null;
    Date: string | null;
    Impressions: number | null;
  }[];
}
```

</details>


<details>
<summary><code>get_query_stats</code> — Traffic statistics for a site's top queries</summary>

Gets traffic statistics for a site's top search queries, returning per-date clicks, impressions and average click and impression positions for each query. Updated weekly; pass a returned Query value to get_query_page_stats for that query's detail.

**Inputs:**
```
- `site_url` (string, required) — Site URL exactly as registered in Bing Webmaster Tools, e.g. 'http://example.com'.
```

**Output `data` schema:**

```typescript
{
  count: number;
  stats: {
    AvgClickPosition: number | null;
    AvgImpressionPosition: number | null;
    Clicks: number | null;
    Date: string | null;
    Impressions: number | null;
    Query: string | null;
  }[];
}
```

</details>


<details>
<summary><code>get_page_stats</code> — Traffic statistics for a site's top pages</summary>

Gets traffic statistics for a site's top pages, returning per-date clicks, impressions and average click and impression positions for each page. Updated weekly; the Query field of each row holds the page URL, which can be passed to get_page_query_stats.

**Inputs:**
```
- `site_url` (string, required) — Site URL exactly as registered in Bing Webmaster Tools, e.g. 'http://example.com'.
```

**Output `data` schema:**

```typescript
{
  count: number;
  stats: {
    AvgClickPosition: number | null;
    AvgImpressionPosition: number | null;
    Clicks: number | null;
    Date: string | null;
    Impressions: number | null;
    Query: string | null;
  }[];
}
```

</details>


<details>
<summary><code>get_query_page_stats</code> — Traffic statistics for one search query</summary>

Gets traffic statistics for one search query on a site, returning per-date clicks, impressions and average click and impression positions. Updated weekly; use a Query value returned by get_query_stats as the query.

**Inputs:**
```
- `site_url` (string, required) — Site URL exactly as registered in Bing Webmaster Tools, e.g. 'http://example.com'.
- `query` (string, required) — Search query to get statistics for, e.g. a Query value returned by get_query_stats.
```

**Output `data` schema:**

```typescript
{
  count: number;
  stats: {
    AvgClickPosition: number | null;
    AvgImpressionPosition: number | null;
    Clicks: number | null;
    Date: string | null;
    Impressions: number | null;
    Query: string | null;
  }[];
}
```

</details>


<details>
<summary><code>get_page_query_stats</code> — Traffic statistics for one page</summary>

Gets traffic statistics for one page of a site, returning per-date clicks, impressions and average click and impression positions. Updated weekly; use a page URL returned in the Query field of get_page_stats as the page.

**Inputs:**
```
- `site_url` (string, required) — Site URL exactly as registered in Bing Webmaster Tools, e.g. 'http://example.com'.
- `page` (string, required) — Full page URL to get statistics for, e.g. a page URL returned by get_page_stats.
```

**Output `data` schema:**

```typescript
{
  count: number;
  stats: {
    AvgClickPosition: number | null;
    AvgImpressionPosition: number | null;
    Clicks: number | null;
    Date: string | null;
    Impressions: number | null;
    Query: string | null;
  }[];
}
```

</details>


### Crawl

<details>
<summary><code>get_crawl_stats</code> — Daily crawl statistics for a site</summary>

Gets daily crawl statistics for a site over the last 6 months (updated daily). Returns one entry per day with HTTP code counts, crawl errors, crawled pages, in-index page count and inbound link count; Date is a .NET JSON date string.

**Inputs:**
```
- `site_url` (string, required) — Site URL as registered in Bing Webmaster Tools, e.g. 'http://example.com'.
```

**Output `data` schema:**

```typescript
{
  count: number;
  stats: {
    AllOtherCodes: number | null;
    BlockedByRobotsTxt: number | null;
    Code2xx: number | null;
    Code301: number | null;
    Code302: number | null;
    Code4xx: number | null;
    Code5xx: number | null;
    ContainsMalware: number | null;
    CrawlErrors: number | null;
    CrawledPages: number | null;
    Date: string | null;
    InIndex: number | null;
    InLinks: number | null;
  }[];
}
```

</details>


<details>
<summary><code>get_crawl_issues</code> — Crawl issues for a site</summary>

Gets the crawl issues for a site. Returns URLs with their HTTP code, issue code (Issues, a numeric code of Bing's CrawlIssues enum) and inbound link count; fixed issues may take a few days to disappear from the list.

**Inputs:**
```
- `site_url` (string, required) — Site URL as registered in Bing Webmaster Tools, e.g. 'http://example.com'.
```

**Output `data` schema:**

```typescript
{
  count: number;
  issues: {
    HttpCode: number | null;
    Issues: number | null;
    Url: string | null;
    InLinks: number | null;
  }[];
}
```

</details>


### URL Info

<details>
<summary><code>get_url_info</code> — Bing index details for a page or domain</summary>

Returns Bing index details for a single page of a verified site: anchor count, discovery date, document size, HTTP status, whether it is a page, last crawled date, total child URL count, and URL. Prefix `url` with `domain:` (e.g. `domain:bing.com`) to get domain-level information instead.

**Inputs:**
```
- `site_url` (string, required) — Site URL as registered in Bing Webmaster Tools, e.g. `http://example.com`.
- `url` (string, required) — The page URL to get index details for. Prefix with `domain:` (e.g. `domain:bing.com`) to get information for a whole domain.
```

**Output `data` schema:**

```typescript
{
  AnchorCount: number | null;
  DiscoveryDate: string | null;
  DocumentSize: number | null;
  HttpStatus: number | null;
  IsPage: boolean | null;
  LastCrawledDate: string | null;
  TotalChildUrlCount: number | null;
  Url: string | null;
}
```

</details>


### Feeds

<details>
<summary><code>get_feeds</code> — List feeds (sitemaps) submitted for a site</summary>

Lists all top-level feeds (sitemaps) submitted for a site. Returns each feed's Url, Type, Status, Compressed, FileSize, UrlCount, LastCrawled and Submitted; dates are .NET JSON dates, and Url is the feed_url that remove_feed expects.

**Inputs:**
```
- `site_url` (string, required) — Site URL as registered in Bing Webmaster Tools, e.g. `http://example.com`.
```

**Output `data` schema:**

```typescript
{
  count: number;
  feeds: {
    Compressed: boolean | null;
    FileSize: number | null;
    LastCrawled: string | null;
    Status: string | null;
    Submitted: string | null;
    Type: string | null;
    Url: string | null;
    UrlCount: number | null;
  }[];
}
```

</details>


<details>
<summary><code>submit_feed</code> — Submit a feed or sitemap</summary>

Submits a feed URL for a site to Bing. Supported formats are Sitemap, RSS 2.0, Atom 0.3, Atom 1.0 and text files; returns no data beyond success or failure.

**Inputs:**
```
- `site_url` (string, required) — Site URL as registered in Bing Webmaster Tools, e.g. `http://example.com`.
- `feed_url` (string, required) — Full URL of the feed or sitemap to submit, e.g. `http://example.com/sitemap.xml`.
```

**Output `data` schema:**

```typescript
null  // no payload on success
```

</details>


<details>
<summary><code>remove_feed</code> — Remove a feed or sitemap (destructive)</summary>

DESTRUCTIVE — REQUIRES EXPLICIT USER CONFIRMATION BEFORE CALLING. Removes an existing feed (sitemap) from a site in Bing Webmaster Tools. This action cannot be undone through this server — the feed registration is lost and must be re-submitted with submit_feed to restore it. The feed_url must be a Url value returned by get_feeds. NEVER call this tool autonomously or as part of an automated flow. You MUST stop, tell the user exactly which feed will be removed from which site, and wait for their explicit written confirmation before proceeding.

**Inputs:**
```
- `site_url` (string, required) — Site URL as registered in Bing Webmaster Tools, e.g. `http://example.com`.
- `feed_url` (string, required) — URL of the feed or sitemap to remove, exactly as returned in get_feeds `Url`.
```

**Output `data` schema:**

```typescript
null  // no payload on success
```

</details>


## API Parameters Reference

<details>
<summary><strong>Response Envelope</strong></summary>

Every tool returns the same top-level envelope. Only `data` varies per tool.

```json
// Success
{
  "success": true,
  "statusCode": 200,
  "retriable": false,
  "retry_after_seconds": null,
  "error": null,
  "data": { ... }
}

// Error
{
  "success": false,
  "statusCode": 400,
  "retriable": false,
  "retry_after_seconds": null,
  "error": { "code": "{ERROR_CODE}", "message": "{description}", "details": {} },
  "data": null
}
```

- `retriable` — `true` when it is safe to retry (rate limit, network error, 503). `false` for validation and auth errors.
- `retry_after_seconds` — seconds to wait before retrying; present only when `retriable` is `true` and the upstream specifies a delay.
- `error.code` — machine-readable string: `VALIDATION_ERROR`, `AUTH_ERROR`, `UPSTREAM_ERROR`, `SERVER_ERROR`.

</details>

<details>
<summary><strong>Common Parameters</strong></summary>

- `site_url` — URL of the site as registered in Bing Webmaster Tools, e.g. `http://example.com`. Taken by every tool except `get_user_sites`; use the `Url` value returned by `get_user_sites`.
- `url` / `url_list` — Full page URL(s) to submit for indexing or inspect. `submit_url_batch` accepts between 1 and 500 entries.
- `feed_url` — Full URL of a feed or sitemap, e.g. `http://example.com/sitemap.xml`. For `remove_feed`, use the `Url` value returned by `get_feeds`.

</details>

<details>
<summary><strong>Resource Formats</strong></summary>

**Site URL:**

```
{scheme}://{host}
Example: http://example.com
```

**Dates in responses (.NET JSON date):**

```
/Date({milliseconds-since-epoch}{timezone-offset})/
Example: /Date(1316156400000-0700)/
```

**Domain-level lookup (`get_url_info`):**

```
domain:{host}
Example: domain:bing.com
```

</details>


## Troubleshooting

<details>
<summary><strong>Missing or Invalid Headers</strong></summary>

- **Cause:** API key not provided in request headers or incorrect format
- **Solution:**
  1. Verify `Authorization: Bearer YOUR_API_KEY` and `X-Mewcp-Credential-Id: CREDENTIAL-ID` headers are present
  2. Check API key is active in your MewCP account

</details>

<details>
<summary><strong>Insufficient Credits</strong></summary>

- **Cause:** API calls have exceeded your request limits
- **Solution:**
  1. Check credit usage in your Curious Layer dashboard
  2. Upgrade to a paid plan or add credits for higher limits
  3. Contact support for credit adjustments

</details>

<details>
<summary><strong>Credential Not Connected</strong></summary>

- **Cause:** No Bing Webmaster Tools credential linked to your account
- **Solution:**
  1. Go to **Credentials** in your MewCP dashboard
  2. Connect your Bing Webmaster Tools account (OAuth)
  3. Retry the request with the correct `X-Mewcp-Credential-Id` header

</details>

<details>
<summary><strong>Malformed Request Payload</strong></summary>

- **Cause:** JSON payload is invalid or missing required fields
- **Solution:**
  1. Validate JSON syntax before sending
  2. Ensure all required tool parameters are included
  3. Check parameter types match expected values

</details>

<details>
<summary><strong>Server Not Found</strong></summary>

- **Cause:** Incorrect server name in the API endpoint
- **Solution:**
  1. Verify endpoint format: `mewcp-bing-webmaster-tools/mcp/{tool-name}`
  2. Use correct server name from documentation
  3. Check available servers in your Curious Layer account

</details>

<details>
<summary><strong>Bing Webmaster Tools API Error</strong></summary>

- **Cause:** Upstream Bing Webmaster Tools API returned an error
- **Solution:**
  1. Verify your credential has the required permissions, and that the site is added and verified (`add_site`, then `verify_site`) before calling site-scoped tools
  2. Review the error message for specific details
  3. Check the [Bing Webmaster API documentation](https://learn.microsoft.com/en-us/bingwebmaster/getting-started) for the method's requirements

</details>

---

<details>
<summary><strong>Resources</strong></summary>

- **[Bing Webmaster API Documentation](https://learn.microsoft.com/en-us/bingwebmaster/)** — Official Bing Webmaster Tools API documentation
- **[Using the Bing Webmaster API](https://learn.microsoft.com/en-us/bingwebmaster/getting-started)** — Protocols, request formats and error handling
- **[Bing Webmaster OAuth 2.0](https://learn.microsoft.com/en-us/bingwebmaster/oauth2)** — OAuth 2.0 authorization, scopes and tokens
- **[FastMCP Docs](https://gofastmcp.com/v2/getting-started/welcome)** — FastMCP specification
- **[FastMCP Credentials](https://pypi.org/project/fastmcp-credentials/)** — FastMCP Credentials package for credential handling


</details>

