from __future__ import annotations
import asyncio, xml.etree.ElementTree as ET, requests
from apify import Actor

async def main() -> None:
    async with Actor:
        inp = await Actor.get_input() or {}
        urls = inp.get("sitemapUrls") or ["https://edgeandpower-alt.github.io/smart-calc-hub/sitemap.xml"]
        headers = {"User-Agent": "SmartCalcSitemapMonitor/1.0"}
        for u in urls:
            su = u["url"] if isinstance(u, dict) else str(u)
            try:
                r = requests.get(su, headers=headers, timeout=15)
                root = ET.fromstring(r.content)
                count = 0
                for el in root.iter():
                    if el.tag.endswith("url") or el.tag.endswith("item"):
                        loc, lm = "", ""
                        for c in el:
                            if c.tag.endswith("loc") or c.tag.endswith("link"): loc = (c.text or "").strip()
                            elif c.tag.endswith("lastmod") or c.tag.endswith("pubDate"): lm = (c.text or "").strip()
                        if loc:
                            count += 1
                            await Actor.push_data({"sitemap": su, "url": loc, "last_updated": lm})
                            if count >= 100:
                                break
            except Exception as exc:
                await Actor.push_data({"sitemap": su, "error": str(exc)})

if __name__ == "__main__":
    asyncio.run(main())
