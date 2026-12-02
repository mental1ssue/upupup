from dataclasses import dataclass


@dataclass(frozen=True)
class Source:
    name: str
    url: str


SOURCES = (
    Source("Counter-Strike Blog", "https://blog.counter-strike.net/index.php/feed/"),
    Source("HLTV", "https://www.hltv.org/rss/news"),
    Source("Steam CS2", "https://store.steampowered.com/feeds/news/app/730/"),
    Source("Dust2.us", "https://dust2.us/rss"),
)
