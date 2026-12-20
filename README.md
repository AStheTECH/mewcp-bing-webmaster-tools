**Manage your Bing Webmaster Tools sites, sitemaps, URL submissions and search traffic data from any MCP client.**

A Model Context Protocol (MCP) server that exposes Bing Webmaster Tools' API for site management, URL and sitemap submission, crawl diagnostics, search performance and keyword reporting, and inbound link data.


## Overview

The mewcp-bing-webmaster-tools MCP Server provides OAuth-based access to a user's Bing Webmaster Tools account:

- Add, verify, list and remove sites, and review the users and roles recorded for each site
- Submit URLs (single or batch), full page content and feeds/sitemaps to Bing, and check the URL and content submission quotas
- Read daily traffic, query and page statistics, crawl statistics, crawl issues and settings, per-URL index and traffic details, and the pages under a URL; ask Bing to fetch a URL and update crawl settings
- Look up keyword impressions, historical keyword statistics and related keywords
- Read inbound link counts and links, and add, enable/disable and remove URL normalization parameters and country/region targeting settings
- List, block and unblock pages and directories of a site in Bing, and list, add and remove page preview blocks

Perfect for:

- Getting new or updated pages indexed quickly by Bing
- Monitoring search clicks, impressions and average positions by query and by page
- Auditing crawl errors, index coverage, sitemap status and inbound links for a site
- Researching keyword demand on Bing


## Tools

50 tools, grouped below by area.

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


<details>
<summary><code>get_site_roles</code> — List users and roles with access to a site</summary>

Gets the users who have access to a site, returning users' email addresses and roles (Role: Administrator=0, ReadOnly=1, ReadWrite=2) plus delegation details (DelegatorEmail, DelegatedCode, DelegatedCodeOwnerEmail), Site, VerificationSite, Expired and Date, a .NET JSON date string.

**Inputs:**
```
- `site_url` (string, required) — Site URL as registered in Bing Webmaster Tools, e.g. 'http://example.com'.
- `include_all_subdomains` (boolean, required) — Required boolean (true/false): whether to also include roles on all of the site's subdomains.
```

**Output `data` schema:**

```typescript
{
  count: number;
  roles: {
    Date: string | null;
    DelegatedCode: string | null;
    DelegatedCodeOwnerEmail: string | null;
    DelegatorEmail: string | null;
    Email: string | null;
    Expired: boolean | null;
    Role: number | null;
    Site: string | null;
    VerificationSite: string | null;
  }[];
}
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


<details>
<summary><code>get_content_submission_quota</code> — Check the content submission quota</summary>

Returns the site's remaining content submission quota as DailyQuota and MonthlyQuota. This quota covers content submission only and is separate from the URL submission quota returned by `get_url_submission_quota`.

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


<details>
<summary><code>submit_content</code> — Submit a URL's full HTTP response for indexing</summary>

Submits a URL's full HTTP response (status line, headers and body, base64-encoded) plus optional structured data to Bing for indexing, up to 10 MB of uncompressed content per request, and returns no data on success. Submissions are limited by the site's content submission quota; call `get_content_submission_quota` first to see how many can be submitted.

**Inputs:**
```
- `site_url` (string, required) — URL of the verified site in Bing Webmaster Tools, e.g. 'http://example.com'.
- `url` (string, required) — Full URL whose content is submitted, e.g. 'http://example.com/url1.html'.
- `http_message` (string, required) — Base64-encoded HTTP response as bingbot would receive it for this URL: the status line (e.g. 'HTTP/1.1 200 OK'), the headers, an empty line, then the optional body. The status line and every header must end with CRLF ('\r\n'), and the empty line must be only CRLF with no other whitespace.
- `structured_data` (string, optional, default: "") — Base64-encoded structured data (typically JSON-LD), mainly for non-HTML content such as images or PDF files. Optional, default empty (no structured data).
- `dynamic_serving` (integer, optional, default: 0) — Device type the content is served for: 0 = none, 1 = PC/laptop, 2 = mobile, 3 = AMP, 4 = tablet, 5 = non-visual browser. Use a value above 0 only if the site dynamically serves different content based on the visitor's device. Optional, default 0.
```

**Output `data` schema:**

```typescript
null  // no payload on success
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


<details>
<summary><code>get_query_traffic_stats</code> — Daily clicks and impressions for one top query</summary>

Gets daily traffic statistics for one of a site's top search queries, returning a list of clicks and impressions by date. Updated daily; only top queries are stored, so use a Query value returned by get_query_stats as the query.

**Inputs:**
```
- `site_url` (string, required) — Site URL exactly as registered in Bing Webmaster Tools, e.g. 'http://example.com'.
- `query` (string, required) — Top search query to get daily statistics for, e.g. a Query value returned by get_query_stats.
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
<summary><code>get_query_page_detail_stats</code> — Traffic statistics for one query and page pair</summary>

Gets traffic statistics for one search query and page pair on a site, returning per-date clicks, impressions and position. Updated weekly.

**Inputs:**
```
- `site_url` (string, required) — Site URL exactly as registered in Bing Webmaster Tools, e.g. 'http://example.com'.
- `query` (string, required) — Search query to get statistics for, e.g. a Query value returned by get_query_stats.
- `page` (string, required) — Full page URL to get statistics for, e.g. 'http://example.com/url1.html'.
```

**Output `data` schema:**

```typescript
{
  count: number;
  stats: {
    Clicks: number | null;
    Date: string | null;
    Impressions: number | null;
    Position: number | null;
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


<details>
<summary><code>get_crawl_settings</code> — Crawl settings for a site</summary>

Gets a site's crawl settings. Returns CrawlBoostAvailable, CrawlBoostEnabled and CrawlRate, an array of 24 integers whose positions and values Bing does not document.

**Inputs:**
```
- `site_url` (string, required) — Site URL as registered in Bing Webmaster Tools, e.g. 'http://example.com'.
```

**Output `data` schema:**

```typescript
{
  CrawlBoostAvailable: boolean | null;
  CrawlBoostEnabled: boolean | null;
  CrawlRate: number[] | null;
}
```

</details>


<details>
<summary><code>get_fetched_urls</code> — List URLs requested for fetching</summary>

Lists the URLs of a site that the owner asked Bing to fetch with Bing's FetchUrl method. Returns each entry's Url, Date (a .NET JSON date), Fetched and Expired; Url is the url input for get_fetched_url_details.

**Inputs:**
```
- `site_url` (string, required) — Site URL as registered in Bing Webmaster Tools, e.g. 'http://example.com'.
```

**Output `data` schema:**

```typescript
{
  count: number;
  urls: {
    Url: string | null;
    Date: string | null;
    Fetched: boolean | null;
    Expired: boolean | null;
  }[];
}
```

</details>


<details>
<summary><code>get_fetched_url_details</code> — Fetch result for one requested URL</summary>

Gets the result of Bing fetching one URL previously requested with Bing's FetchUrl method. Returns Url, Date (a .NET JSON date), Status, Headers and Document as strings; Bing does not document the format of Headers or Document.

**Inputs:**
```
- `site_url` (string, required) — Site URL as registered in Bing Webmaster Tools, e.g. 'http://example.com'.
- `url` (string, required) — Fetched URL, exactly as returned in get_fetched_urls `Url`, e.g. 'http://example.com/page'.
```

**Output `data` schema:**

```typescript
{
  Url: string | null;
  Date: string | null;
  Status: string | null;
  Headers: string | null;
  Document: string | null;
}
```

</details>


<details>
<summary><code>fetch_url</code> — Ask Bing to fetch one URL</summary>

Asks Bing to fetch one URL of a site and returns no data; read the fetch result afterwards with `get_fetched_urls` and `get_fetched_url_details`.

**Inputs:**
```
- `site_url` (string, required) — Site URL as registered in Bing Webmaster Tools, e.g. `http://example.com`.
- `url` (string, required) — Full URL on that site for Bing to fetch, e.g. `http://example.com/page`.
```

**Output `data` schema:**

```typescript
null  // no payload on success
```

</details>


<details>
<summary><code>save_crawl_settings</code> — Update crawl settings for a site</summary>

Saves a site's crawl settings (CrawlBoostAvailable, CrawlBoostEnabled and CrawlRate, an array of 24 integers whose positions and valid values Bing does not document) and returns `before` and `after`, the settings read from `get_crawl_settings` just before and after the save (`after` is null if that re-read fails). Bing does not say whether omitted fields keep their value, so call `get_crawl_settings` first and send back the whole object with only the intended change.

**Inputs:**
```
- `site_url` (string, required) — Site URL as registered in Bing Webmaster Tools, e.g. `http://example.com`.
- `crawl_settings` (object, required) — CrawlSettings object with `CrawlBoostAvailable` (bool), `CrawlBoostEnabled` (bool) and `CrawlRate` (array of exactly 24 integers; position/value meanings and valid ranges not documented). Take the object returned by `get_crawl_settings`, change only the intended field, and send the whole object back. The `__type` hint `CrawlSettings:#Microsoft.Bing.Webmaster.Api` is added if omitted.
```

**Output `data` schema:**

```typescript
{
  before: {
    CrawlBoostAvailable: boolean | null;
    CrawlBoostEnabled: boolean | null;
    CrawlRate: number[] | null;
  } | null;
  after: {
    CrawlBoostAvailable: boolean | null;
    CrawlBoostEnabled: boolean | null;
    CrawlRate: number[] | null;
  } | null;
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


<details>
<summary><code>get_feed_details</code> — List child feeds of a sitemap index</summary>

Lists the child feeds of a sitemap index submitted for a site; feed_url must be a sitemap index Url returned by get_feeds. Returns each child feed's Url, Type, Status, Compressed, FileSize, UrlCount, LastCrawled and Submitted; dates are .NET JSON dates.

**Inputs:**
```
- `site_url` (string, required) — Site URL as registered in Bing Webmaster Tools, e.g. `http://example.com`.
- `feed_url` (string, required) — URL of a sitemap index, exactly as returned in get_feeds `Url`, e.g. `http://example.com/sitemap.xml`.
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


<details>
<summary><code>get_url_traffic_info</code> — Click and impression totals for a page or domain</summary>

Returns Bing click and impression totals for a single page of a verified site, along with the URL and whether it is a page. Prefix `url` with `domain:` (e.g. `domain:bing.com`) to get domain-level totals instead.

**Inputs:**
```
- `site_url` (string, required) — Site URL as registered in Bing Webmaster Tools, e.g. `http://example.com`.
- `url` (string, required) — The page URL to get traffic totals for. Prefix with `domain:` (e.g. `domain:bing.com`) to get information for a whole domain.
```

**Output `data` schema:**

```typescript
{
  Clicks: number | null;
  Impressions: number | null;
  IsPage: boolean | null;
  Url: string | null;
}
```

</details>


<details>
<summary><code>get_children_url_info</code> — Index details for pages under a URL</summary>

Returns Bing index details (anchor count, discovery and last crawled dates, document size, HTTP status, child URL count) for the pages and directories under a URL of a verified site, one result page at a time. Read-only despite using POST; to get every child, call with page 0, 1, 2, ... until an empty list is returned.

**Inputs:**
```
- `site_url` (string, required) — Site URL as registered in Bing Webmaster Tools, e.g. `http://example.com`.
- `url` (string, required) — The directory URL whose child pages and directories to list. Prefix with `domain:` (e.g. `domain:bing.com`) to get information for a whole domain.
- `page` (integer, optional, default: 0) — Zero-based result page (0–65535). Defaults to 0; increase until an empty list is returned.
- `filter_properties` (object, optional) — Optional FilterProperties object with integer keys `CrawlDateFilter`, `DiscoveredDateFilter`, `DocFlagsFilters` and `HttpCodeFilters`, e.g. `{"CrawlDateFilter": 1}`. Microsoft does not document what the values mean. Omit to send an empty FilterProperties object (no filtering).
```

**Output `data` schema:**

```typescript
{
  count: number;
  urls: {
    AnchorCount: number | null;
    DiscoveryDate: string | null;
    DocumentSize: number | null;
    HttpStatus: number | null;
    IsPage: boolean | null;
    LastCrawledDate: string | null;
    TotalChildUrlCount: number | null;
    Url: string | null;
  }[];
}
```

</details>


<details>
<summary><code>get_children_url_traffic_info</code> — Traffic totals for pages under a URL</summary>

Returns Bing click and impression totals for the pages and directories under a URL of a verified site, with each child's URL and whether it is a page, one result page at a time.

**Inputs:**
```
- `site_url` (string, required) — Site URL as registered in Bing Webmaster Tools, e.g. `http://example.com`.
- `url` (string, required) — The directory URL whose child pages and directories to get traffic totals for, e.g. `example.com`.
- `page` (integer, optional, default: 0) — Zero-based result page (0–65535). Defaults to 0.
```

**Output `data` schema:**

```typescript
{
  count: number;
  urls: {
    Clicks: number | null;
    Impressions: number | null;
    IsPage: boolean | null;
    Url: string | null;
  }[];
}
```

</details>


### Keywords

<details>
<summary><code>get_keyword</code> — Impressions for one keyword</summary>

Gets Bing impressions for one keyword in a country and language over a date range. Returns the keyword's Query, Impressions and BroadImpressions; it is not tied to any site. Use a country code like `us`, a language like `en-US` and dates as YYYY-MM-DD.

**Inputs:**
```
- `query` (string, required) — Keyword to look up, as plain text (e.g. `seo tools`).
- `country` (string, required) — Country to get keyword data for, as a lowercase country code, e.g. `us`.
- `language` (string, required) — Language to get keyword data for, as a language-region code, e.g. `en-US`.
- `start_date` (string, required) — Start of the period, as YYYY-MM-DD, e.g. `2026-11-01`.
- `end_date` (string, required) — End of the period, as YYYY-MM-DD, e.g. `2026-11-30`.
```

**Output `data` schema:**

```typescript
{
  Query: string | null;
  Impressions: number | null;
  BroadImpressions: number | null;
}
```

</details>


<details>
<summary><code>get_keyword_stats</code> — Historical statistics for one keyword</summary>

Gets historical Bing statistics for one keyword in a country and language. Returns one entry per week with Query, Date (a .NET JSON date string), Impressions and BroadImpressions; it is not tied to any site.

**Inputs:**
```
- `query` (string, required) — Keyword to look up, as plain text (e.g. `seo tools`).
- `country` (string, required) — Country to get keyword data for, as a lowercase country code, e.g. `us`.
- `language` (string, required) — Language to get keyword data for, as a language-region code, e.g. `en-US`.
```

**Output `data` schema:**

```typescript
{
  count: number;
  stats: {
    Query: string | null;
    Date: string | null;
    Impressions: number | null;
    BroadImpressions: number | null;
  }[];
}
```

</details>


<details>
<summary><code>get_related_keywords</code> — Keywords related to a keyword</summary>

Gets keywords related to a keyword in a country and language over a date range. Returns one entry per related keyword with Query, Impressions and BroadImpressions; it is not tied to any site. Use a country code like `us`, a language like `en-US` and dates as YYYY-MM-DD.

**Inputs:**
```
- `query` (string, required) — Keyword to find related keywords for, as plain text (e.g. `seo tools`).
- `country` (string, required) — Country to get keyword data for, as a lowercase country code, e.g. `us`.
- `language` (string, required) — Language to get keyword data for, as a language-region code, e.g. `en-US`.
- `start_date` (string, required) — Start of the period, as YYYY-MM-DD, e.g. `2026-11-01`.
- `end_date` (string, required) — End of the period, as YYYY-MM-DD, e.g. `2026-11-30`.
```

**Output `data` schema:**

```typescript
{
  count: number;
  keywords: {
    Query: string | null;
    Impressions: number | null;
    BroadImpressions: number | null;
  }[];
}
```

</details>


### Links

<details>
<summary><code>get_link_counts</code> — Site pages with inbound link counts</summary>

Gets one page of the site's pages that have inbound links, returning each page Url with its inbound link Count plus TotalPages. Paging starts at page 0; request further pages while page is less than TotalPages.

**Inputs:**
```
- `site_url` (string, required) — Site URL as registered in Bing Webmaster Tools, e.g. `http://example.com`.
- `page` (integer, optional, default: 0) — Optional zero-based result page (0–32767); defaults to 0. Request further pages while `page` is less than the TotalPages returned.
```

**Output `data` schema:**

```typescript
{
  count: number;
  Links: {
    Count: number | null;
    Url: string | null;
  }[];
  TotalPages: number | null;
}
```

</details>


<details>
<summary><code>get_url_links</code> — Inbound links to one URL</summary>

Gets one page of the inbound links to a single URL of the site, returning each linking Url with its AnchorText plus TotalPages. Paging starts at page 0; request further pages while page is less than TotalPages.

**Inputs:**
```
- `site_url` (string, required) — Site URL as registered in Bing Webmaster Tools, e.g. `http://example.com`.
- `link` (string, required) — Full URL of the site page to get inbound links for, e.g. a Url returned by get_link_counts.
- `page` (integer, optional, default: 0) — Optional zero-based result page (0–32767); defaults to 0. Request further pages while `page` is less than the TotalPages returned.
```

**Output `data` schema:**

```typescript
{
  count: number;
  Details: {
    AnchorText: string | null;
    Url: string | null;
  }[];
  TotalPages: number | null;
}
```

</details>


### Blocking

<details>
<summary><code>get_blocked_urls</code> — Pages and directories blocked from Bing results</summary>

Gets the pages and directories blocked from Bing search results for a site. Returns one entry per block with Url, EntityType (0 = page, 1 = directory), RequestType (0 = cache only, 1 = full removal), DaysToExpire and Date (a .NET JSON date string).

**Inputs:**
```
- `site_url` (string, required) — Site URL as registered in Bing Webmaster Tools, e.g. 'http://example.com'.
```

**Output `data` schema:**

```typescript
{
  count: number;
  blocked_urls: {
    Url: string | null;
    Date: string | null;
    DaysToExpire: number | null;
    EntityType: number | null;
    RequestType: number | null;
  }[];
}
```

</details>


<details>
<summary><code>add_blocked_url</code> — Block a page or directory from Bing</summary>

Blocks a page or directory of a site from Bing and returns no data. In `blocked_url`, `EntityType` says what is blocked (Page=0, Directory=1) and `RequestType` how (CacheOnly=0, FullRemoval=1); Microsoft does not describe these options. Bing sets the block's `Date` and `DaysToExpire` itself (90 days in a test). List current blocks with `get_blocked_urls`.

**Inputs:**
```
- `site_url` (string, required) — Site URL as registered in Bing Webmaster Tools, e.g. `http://example.com`.
- `blocked_url` (object, required) — BlockedUrl object with `Url` (required, non-empty string: page or directory URL, e.g. `http://example.com/url1` or `http://example.com/directory1/`), `EntityType` (integer: Page=0, Directory=1) and `RequestType` (integer: CacheOnly=0, FullRemoval=1). `Date` and `DaysToExpire` are optional: Bing sets both itself when they are left out. The `__type` hint `BlockedUrl:#Microsoft.Bing.Webmaster.Api` is added as the first key if omitted; otherwise sent to Bing exactly as given.
```

**Output `data` schema:**

```typescript
null  // no payload on success
```

</details>


<details>
<summary><code>remove_blocked_url</code> — Unblock a page or directory (destructive)</summary>

DESTRUCTIVE — REQUIRES EXPLICIT USER CONFIRMATION BEFORE CALLING. Unblocks a page or directory of a site in Bing Webmaster Tools and returns no data. This action cannot be undone through this server — the block is lost and must be re-added with `add_blocked_url` to restore it. Take the entry from `get_blocked_urls` and pass it unchanged as `blocked_url`; how Bing matches the entry to remove is not documented, so pass all its fields `Url`, `EntityType`, `RequestType`, `Date` and `DaysToExpire`. NEVER call this tool autonomously or as part of an automated flow. You MUST stop, tell the user exactly which blocked URL (Url, EntityType and RequestType) will be unblocked on which site, and wait for their explicit written confirmation before proceeding.

**Inputs:**
```
- `site_url` (string, required) — Site URL as registered in Bing Webmaster Tools, e.g. `http://example.com`.
- `blocked_url` (object, required) — Blocked URL to remove: one entry exactly as returned by get_blocked_urls, with `Url` (non-empty string), `EntityType` (integer: Page=0, Directory=1), `RequestType` (integer: CacheOnly=0, FullRemoval=1), `Date` (.NET JSON date) and `DaysToExpire` (integer). Microsoft does not state whether Bing matches on Url only or on Url + EntityType + RequestType. The `__type` hint `BlockedUrl:#Microsoft.Bing.Webmaster.Api` is added as the first key if omitted; otherwise sent to Bing exactly as given.
```

**Output `data` schema:**

```typescript
null  // no payload on success
```

</details>


<details>
<summary><code>add_page_preview_block</code> — Block the page preview for one URL</summary>

Blocks Bing from showing a page preview for one URL of a site, with a reason (Unknown=0, ContentNeedsToBeRemoved=1, PoorQualityAndIncorrect=2), and returns no data; Microsoft does not describe the block's effect or duration. List active blocks with `get_active_page_preview_blocks`.

**Inputs:**
```
- `site_url` (string, required) — Site URL as registered in Bing Webmaster Tools, e.g. `http://example.com`.
- `url` (string, required) — Full URL of the page whose preview to block, e.g. `http://example.com/page1`.
- `reason` (integer, required) — Reason code as an integer: 0 = Unknown, 1 = ContentNeedsToBeRemoved, 2 = PoorQualityAndIncorrect. These are the only values with known names (Microsoft documents none), so only 0, 1 and 2 are accepted.
```

**Output `data` schema:**

```typescript
null  // no payload on success
```

</details>


<details>
<summary><code>remove_page_preview_block</code> — Remove a page preview block (destructive)</summary>

DESTRUCTIVE — REQUIRES EXPLICIT USER CONFIRMATION BEFORE CALLING. Removes the page preview block from one URL of a site in Bing Webmaster Tools and returns no data. This action cannot be undone through this server — the block and its reason are lost and must be re-added with `add_page_preview_block` to restore it. Take the `Url` from `get_active_page_preview_blocks` and pass it exactly. NEVER call this tool autonomously or as part of an automated flow. You MUST stop, tell the user exactly which URL's preview block will be removed from which site, and wait for their explicit written confirmation before proceeding.

**Inputs:**
```
- `site_url` (string, required) — Site URL as registered in Bing Webmaster Tools, e.g. `http://example.com`.
- `url` (string, required) — Page URL whose preview block to remove, exactly as returned in get_active_page_preview_blocks `Url`.
```

**Output `data` schema:**

```typescript
null  // no payload on success
```

</details>


<details>
<summary><code>get_active_page_preview_blocks</code> — Active page preview blocks</summary>

Gets the site's active page preview blocks. Returns one entry per block with Url, SiteUrl, BlockReason (the reason number), Reason (its name, or the number as text when it has no name), Action and RefreshReason (meanings not documented), SubmitDate (a .NET JSON date string) and UserId.

**Inputs:**
```
- `site_url` (string, required) — Site URL as registered in Bing Webmaster Tools, e.g. 'http://example.com'.
```

**Output `data` schema:**

```typescript
{
  count: number;
  blocks: {
    Url: string | null;
    SiteUrl: string | null;
    BlockReason: number | null;
    Reason: string | null;
    Action: number | null;
    RefreshReason: number | null;
    SubmitDate: string | null;
    UserId: string | null;
  }[];
}
```

</details>


### Site Settings

<details>
<summary><code>get_query_parameters</code> — URL normalization (query) parameters</summary>

Gets the site's URL normalization (query) parameters. Returns one entry per parameter with Parameter, IsEnabled, Source (a numeric code Bing does not document) and Date, a .NET JSON date string.

**Inputs:**
```
- `site_url` (string, required) — Site URL as registered in Bing Webmaster Tools, e.g. 'http://example.com'.
```

**Output `data` schema:**

```typescript
{
  count: number;
  parameters: {
    Date: string | null;
    IsEnabled: boolean | null;
    Parameter: string | null;
    Source: number | null;
  }[];
}
```

</details>


<details>
<summary><code>get_country_region_settings</code> — Country/region targeting settings</summary>

Gets the site's country/region targeting settings. Returns one entry per setting with Url, Type (Page=0, Directory=1, Domain=2, Subdomain=3), TwoLetterIsoCountryCode and Date, a .NET JSON date string.

**Inputs:**
```
- `site_url` (string, required) — Site URL as registered in Bing Webmaster Tools, e.g. 'http://example.com'.
```

**Output `data` schema:**

```typescript
{
  count: number;
  settings: {
    Date: string | null;
    TwoLetterIsoCountryCode: string | null;
    Type: number | null;
    Url: string | null;
  }[];
}
```

</details>


<details>
<summary><code>add_query_parameter</code> — Add a URL normalization (query) parameter</summary>

Adds a URL normalization (query) parameter to a site and returns no data. The name may contain only unreserved letters and the colon (:), and a site can hold only a limited number of these parameters; list existing ones with `get_query_parameters`.

**Inputs:**
```
- `site_url` (string, required) — Site URL as registered in Bing Webmaster Tools, e.g. `http://example.com`.
- `query_parameter` (string, required) — Query parameter name to add, e.g. `FROM`. May contain only unreserved letters and the colon symbol (:); a site can have only a limited number of URL normalization parameters.
```

**Output `data` schema:**

```typescript
null  // no payload on success
```

</details>


<details>
<summary><code>remove_query_parameter</code> — Remove a URL normalization (query) parameter (destructive)</summary>

DESTRUCTIVE — REQUIRES EXPLICIT USER CONFIRMATION BEFORE CALLING. Removes a URL normalization (query) parameter from a site in Bing Webmaster Tools and returns no data. This action cannot be undone through this server — the parameter and its enabled state are lost and must be re-added with `add_query_parameter` to restore it. Confirm the parameter exists first with `get_query_parameters` and pass its `Parameter` value exactly. NEVER call this tool autonomously or as part of an automated flow. You MUST stop, tell the user exactly which parameter will be removed from which site, and wait for their explicit written confirmation before proceeding.

**Inputs:**
```
- `site_url` (string, required) — Site URL as registered in Bing Webmaster Tools, e.g. `http://example.com`.
- `query_parameter` (string, required) — Query parameter name to remove, e.g. `ref:link`, exactly as returned in get_query_parameters `Parameter`.
```

**Output `data` schema:**

```typescript
null  // no payload on success
```

</details>


<details>
<summary><code>enable_disable_query_parameter</code> — Enable or disable a URL normalization (query) parameter</summary>

Enables or disables an existing URL normalization (query) parameter on a site. Returns `before` and `after`: the parameter's `get_query_parameters` entry (Parameter, IsEnabled, Source, Date) read immediately before and after the call, each null if the parameter is not listed. NOTE: this overwrites the current IsEnabled value — the original state is not stored after the call. Call `get_query_parameters` first to find the exact parameter name and its current state.

**Inputs:**
```
- `site_url` (string, required) — Site URL as registered in Bing Webmaster Tools, e.g. `http://example.com`.
- `query_parameter` (string, required) — Query parameter name, e.g. `hello`, exactly as returned in get_query_parameters `Parameter` (case-sensitive). May contain only unreserved letters and the colon symbol (:); a site can have only a limited number of URL normalization parameters.
- `is_enabled` (boolean, required) — Required boolean: `true` to enable the parameter, `false` to disable it.
```

**Output `data` schema:**

```typescript
{
  before: {
    Date: string | null;
    IsEnabled: boolean | null;
    Parameter: string | null;
    Source: number | null;
  } | null;
  after: {
    Date: string | null;
    IsEnabled: boolean | null;
    Parameter: string | null;
    Source: number | null;
  } | null;
}
```

</details>


<details>
<summary><code>add_country_region_settings</code> — Add a country/region targeting setting</summary>

Adds a country/region targeting setting for a page, directory, domain or subdomain of a site and returns no data. Microsoft does not document the exact body shape, so pass `settings` with the fields `Url`, `TwoLetterIsoCountryCode`, `Type` (Page=0, Directory=1, Domain=2, Subdomain=3) and `Date`; it is sent to Bing unchanged. List existing settings with `get_country_region_settings`.

**Inputs:**
```
- `site_url` (string, required) — Site URL as registered in Bing Webmaster Tools, e.g. `http://example.com`.
- `settings` (object, required) — Country/region setting to add, as a CountryRegionSettings object with fields `Url` (string), `TwoLetterIsoCountryCode` (string), `Type` (integer: Page=0, Directory=1, Domain=2, Subdomain=3) and `Date` (DateTime). Microsoft does not document these fields further, whether a `__type` hint is needed, or the input format of `Date`. Sent to Bing exactly as given.
```

**Output `data` schema:**

```typescript
null  // no payload on success
```

</details>


<details>
<summary><code>remove_country_region_settings</code> — Remove a country/region targeting setting (destructive)</summary>

DESTRUCTIVE — REQUIRES EXPLICIT USER CONFIRMATION BEFORE CALLING. Removes a country/region targeting setting from a site in Bing Webmaster Tools and returns no data. This action cannot be undone through this server — the targeting setting is lost and must be re-added with `add_country_region_settings` to restore it. Take the entry from `get_country_region_settings` and pass it unchanged as `settings`; Microsoft does not document the exact body shape or how the entry to remove is matched, so pass all its fields `Url`, `TwoLetterIsoCountryCode`, `Type` (0–3) and `Date`. NEVER call this tool autonomously or as part of an automated flow. You MUST stop, tell the user exactly which setting (Url, Type and country code) will be removed from which site, and wait for their explicit written confirmation before proceeding.

**Inputs:**
```
- `site_url` (string, required) — Site URL as registered in Bing Webmaster Tools, e.g. `http://example.com`.
- `settings` (object, required) — Country/region setting to remove: one entry exactly as returned by get_country_region_settings, with fields `Url`, `TwoLetterIsoCountryCode`, `Type` (Page=0, Directory=1, Domain=2, Subdomain=3) and `Date`. Microsoft does not document whether a `__type` hint is needed, the input format of `Date`, or whether Bing matches on all fields or Url + Type only. Sent to Bing exactly as given.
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

- `site_url` — URL of the site as registered in Bing Webmaster Tools, e.g. `http://example.com`. Taken by every tool except `get_user_sites` and the keyword tools (`get_keyword`, `get_keyword_stats`, `get_related_keywords`); use the `Url` value returned by `get_user_sites`.
- `url` / `url_list` — Full page URL(s) to submit for indexing, have Bing fetch (`fetch_url`) or inspect, or whose page preview to block (`add_page_preview_block`) or unblock (`remove_page_preview_block`, using the `Url` value returned by `get_active_page_preview_blocks` exactly). `submit_url_batch` accepts between 1 and 500 entries. `get_url_info`, `get_url_traffic_info` and `get_children_url_info` also accept a `domain:` prefix for domain-level results.
- `feed_url` — Full URL of a feed or sitemap, e.g. `http://example.com/sitemap.xml`. For `remove_feed` and `get_feed_details`, use the `Url` value returned by `get_feeds`.
- `page` — Zero-based result page for paged tools, default `0`. For `get_link_counts` and `get_url_links` (0–32767), request further pages while `page` is less than the `TotalPages` returned. `get_children_url_info` and `get_children_url_traffic_info` take 0–65535; for `get_children_url_info`, increase until an empty list is returned. In the traffic tools `get_page_query_stats` and `get_query_page_detail_stats`, `page` is instead a full page URL.
- `query`, `country`, `language`, `start_date`, `end_date` — Inputs of the keyword tools. Use a lowercase country code (`us`), a language-region code (`en-US`) and dates as YYYY-MM-DD.
- `http_message`, `structured_data`, `dynamic_serving` — Inputs of `submit_content`. `http_message` is the base64-encoded HTTP response as bingbot would receive it (status line, headers, an empty line, then the optional body; the status line and every header end with CRLF, and the empty line is only CRLF). `structured_data` is optional base64-encoded structured data (typically JSON-LD). `dynamic_serving` is the device type, 0–5, default `0`. Up to 10 MB of uncompressed content per request, limited by the content submission quota (`get_content_submission_quota`).
- `crawl_settings` — CrawlSettings object for `save_crawl_settings`: `CrawlBoostAvailable` (bool), `CrawlBoostEnabled` (bool) and `CrawlRate` (exactly 24 integers). Take the object returned by `get_crawl_settings`, change only the intended field and send the whole object back; the `__type` hint is added if omitted.
- `query_parameter` — URL normalization parameter name, containing only unreserved letters and the colon (:). For `remove_query_parameter` and `enable_disable_query_parameter`, use the `Parameter` value returned by `get_query_parameters` exactly (case-sensitive).
- `settings` — CountryRegionSettings object for `add_country_region_settings` and `remove_country_region_settings`, with `Url`, `TwoLetterIsoCountryCode`, `Type` (Page=0, Directory=1, Domain=2, Subdomain=3) and `Date`; sent to Bing exactly as given. To remove a setting, pass an entry from `get_country_region_settings` unchanged.
- `blocked_url` — BlockedUrl object for `add_blocked_url` and `remove_blocked_url`, with `Url` (page or directory URL), `EntityType` (Page=0, Directory=1), `RequestType` (CacheOnly=0, FullRemoval=1), `Date` (.NET JSON date) and `DaysToExpire` (integer; meaning not documented). The `__type` hint `BlockedUrl:#Microsoft.Bing.Webmaster.Api` is added as the first key if omitted; otherwise sent to Bing exactly as given. To unblock, pass an entry from `get_blocked_urls` unchanged.
- `reason` — Reason code for `add_page_preview_block`: 0 = Unknown, 1 = ContentNeedsToBeRemoved, 2 = PoorQualityAndIncorrect. Only 0, 1 and 2 are accepted.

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

