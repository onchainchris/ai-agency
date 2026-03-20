from ai_seo_platform.domains.site_intelligence.service import (
    extract_internal_links,
    normalize_url,
    parse_robots_txt,
    parse_sitemap_xml,
)


def test_normalize_url_strips_fragment_and_trailing_slash() -> None:
    assert normalize_url("HTTPS://Example.COM/path/#frag") == "https://example.com/path"
    assert normalize_url("https://example.com/") == "https://example.com/"


def test_parse_robots_txt_collects_sitemaps_and_crawl_delay() -> None:
    body = """
    User-agent: *
    Crawl-delay: 5
    Disallow: /private
    Sitemap: https://example.com/sitemap.xml
    Sitemap: https://example.com/news.xml
    """

    parsed = parse_robots_txt(body)

    assert parsed["crawl_delay_by_agent"] == {"*": "5"}
    assert parsed["disallow_count"] == 1
    assert parsed["sitemaps"] == [
        "https://example.com/news.xml",
        "https://example.com/sitemap.xml",
    ]


def test_parse_sitemap_xml_supports_urlset_and_index() -> None:
    urlset = """
    <urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
      <url><loc>https://example.com/</loc></url>
      <url><loc>https://example.com/about</loc></url>
    </urlset>
    """
    parsed_urlset = parse_sitemap_xml(urlset)
    assert parsed_urlset["sitemap_type"] == "urlset"
    assert parsed_urlset["page_urls"] == [
        "https://example.com/",
        "https://example.com/about",
    ]

    sitemap_index = """
    <sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
      <sitemap><loc>https://example.com/sitemap-a.xml</loc></sitemap>
    </sitemapindex>
    """
    parsed_index = parse_sitemap_xml(sitemap_index)
    assert parsed_index["sitemap_type"] == "sitemap_index"
    assert parsed_index["nested_sitemaps"] == ["https://example.com/sitemap-a.xml"]


def test_extract_internal_links_filters_external_and_duplicates() -> None:
    html = """
    <html>
      <body>
        <a href="/about">About</a>
        <a href="https://example.com/about#team">Team</a>
        <a href="https://other.com/">Other</a>
      </body>
    </html>
    """

    links = extract_internal_links(html, "https://example.com/", "example.com")

    assert links == ["https://example.com/about"]
