import news

RSS = """<rss><channel>
<item><title>Nvidia beats estimates</title><link>http://x/1</link><pubDate>Mon, 07 Dec 2026 10:00:00 GMT</pubDate></item>
<item><title>Older item</title><link>http://x/2</link><pubDate>Mon, 07 Dec 2026 08:00:00 GMT</pubDate></item>
<item><title></title><link>http://x/3</link></item>
</channel></rss>"""


def test_parse_feed():
    items = news.parse_feed(RSS, "Test")
    assert [i["title"] for i in items] == ["Nvidia beats estimates", "Older item"]
    assert items[0]["source"] == "Test" and items[0]["time"] > items[1]["time"]


def test_broken_feed_is_skipped(monkeypatch):
    def fake_fetch(url):
        if "cnbc" in url:
            raise OSError("down")
        return RSS.encode()

    monkeypatch.setattr(news, "fetch", fake_fetch)
    items = news.get_news()
    assert len(items) == 4 and items[0]["title"] == "Nvidia beats estimates"


def test_tags():
    assert news.tag_headline("Nvidia beats estimates, stock surges") == "positive"
    assert news.tag_headline("Intel misses targets and cuts outlook") == "negative"
    assert news.tag_headline("Fed meeting scheduled for Wednesday") == "neutral"
    assert news.tag_headline("Rally fades as stock falls") == "neutral"


def test_parsed_items_have_tag():
    assert news.parse_feed(RSS, "Test")[0]["tag"] == "positive"
