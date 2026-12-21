"""Official investment and personal-finance updates from Indian public authorities.

The module fetches official pages on demand. It does not claim guaranteed real-time
or push delivery; availability depends on each source website and the user's connection.
"""
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse
import requests

SOURCES = [
    {"organization": "SEBI — Regulations & Circulars", "category": "Capital markets", "url": "https://www.sebi.gov.in/sebiweb/home/HomeAction.do?doListingAll=yes&sid=1&smid=0&ssid=0", "home": "https://www.sebi.gov.in/"},
    {"organization": "SEBI — Press Releases", "category": "Investor protection", "url": "https://www.sebi.gov.in/sebiweb/home/HomeAction.do?doListing=yes&sid=6&ssid=23", "home": "https://www.sebi.gov.in/"},
    {"organization": "SEBI Investor", "category": "Investor education & alerts", "url": "https://investor.sebi.gov.in/", "home": "https://investor.sebi.gov.in/"},
    {"organization": "Reserve Bank of India — Notifications", "category": "Banking, deposits & monetary policy", "url": "https://www.rbi.org.in/Scripts/NotificationUser.aspx", "home": "https://www.rbi.org.in/"},
    {"organization": "Reserve Bank of India — Press Releases", "category": "Banking & financial system", "url": "https://www.rbi.org.in/Scripts/BS_PressReleaseDisplay.aspx", "home": "https://www.rbi.org.in/"},
    {"organization": "PFRDA", "category": "Pension & NPS", "url": "https://www.pfrda.org.in/", "home": "https://www.pfrda.org.in/"},
    {"organization": "IRDAI", "category": "Insurance", "url": "https://irdai.gov.in/", "home": "https://irdai.gov.in/"},
    {"organization": "AMFI", "category": "Mutual funds", "url": "https://www.amfiindia.com/", "home": "https://www.amfiindia.com/"},
    {"organization": "NSE — Exchange circulars", "category": "Exchange notices", "url": "https://www.nseindia.com/resources/exchange-communication-circulars", "home": "https://www.nseindia.com/"},
    {"organization": "BSE — Notices & circulars", "category": "Exchange notices", "url": "https://www.bseindia.com/markets/MarketInfo/NoticesCirculars.aspx", "home": "https://www.bseindia.com/"},
    {"organization": "Ministry of Finance", "category": "Government finance & schemes", "url": "https://www.finmin.gov.in/", "home": "https://www.finmin.gov.in/"},
    {"organization": "Income Tax Department", "category": "Tax & personal finance", "url": "https://incometaxindia.gov.in/Pages/communications/press-releases.aspx", "home": "https://incometaxindia.gov.in/"},
    {"organization": "National Savings Institute", "category": "Small savings schemes", "url": "https://nsiindia.gov.in/", "home": "https://nsiindia.gov.in/"},
    {"organization": "India Post — Savings Schemes", "category": "Small savings schemes", "url": "https://www.indiapost.gov.in/Financial/Pages/Content/Post-Office-Saving-Schemes.aspx", "home": "https://www.indiapost.gov.in/"},
    {"organization": "MCA — Ministry of Corporate Affairs", "category": "Companies & filings", "url": "https://www.mca.gov.in/", "home": "https://www.mca.gov.in/"},
    {"organization": "Investor Education and Protection Fund", "category": "Investor protection", "url": "https://www.iepf.gov.in/", "home": "https://www.iepf.gov.in/"},
]

KEYWORDS = ("circular", "notification", "regulation", "press release", "amendment", "guideline", "master circular", "investor", "scheme", "interest rate", "deposit", "pension", "insurance", "mutual fund", "tax", "alert", "notice", "update", "consultation", "fraud", "scam", "savings", "policy")

class AnchorParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links=[]; self._href=None; self._parts=[]
    def handle_starttag(self, tag, attrs):
        if tag.lower() == 'a':
            self._href = dict(attrs).get('href'); self._parts=[]
    def handle_data(self, data):
        if self._href is not None: self._parts.append(data.strip())
    def handle_endtag(self, tag):
        if tag.lower() == 'a' and self._href is not None:
            title=' '.join(x for x in self._parts if x).strip()
            if title and self._href and not self._href.lower().startswith(('javascript:', 'mailto:', '#')):
                self.links.append((title, self._href))
            self._href=None; self._parts=[]

def _host_allowed(link, source_url):
    a=(urlparse(link).hostname or '').lower().removeprefix('www.')
    b=(urlparse(source_url).hostname or '').lower().removeprefix('www.')
    return bool(a and b and (a == b or a.endswith('.'+b) or b.endswith('.'+a)))

def fetch_source(source, limit=8):
    result={**source, "items": [], "status": "", "checked_at": datetime.now().astimezone().strftime('%d %b %Y, %I:%M:%S %p %Z')}
    try:
        response=requests.get(source['url'], timeout=8, headers={"User-Agent":"InvestIQ Educational Updates/1.0 (official-source reader)"})
        response.raise_for_status()
        parser=AnchorParser(); parser.feed(response.text[:2_000_000])
        seen=set()
        for title, href in parser.links:
            full=urljoin(response.url, href)
            if urlparse(full).scheme not in ('http','https') or not _host_allowed(full, response.url):
                continue
            normalized=' '.join(title.split())
            if len(normalized)<8 or normalized.lower() in ('home','read more','click here','view all','more'):
                continue
            # Prefer links whose titles look like announcements, but keep other useful official links too.
            relevance=sum(1 for word in KEYWORDS if word in normalized.lower())
            if relevance == 0 and len(normalized) < 24:
                continue
            key=full.split('#')[0]
            if key in seen: continue
            seen.add(key)
            result['items'].append({"title": normalized[:220], "url": full, "relevance": relevance})
        result['items'].sort(key=lambda x: (x['relevance'], len(x['title'])), reverse=True)
        result['items']=result['items'][:limit]
        result['status_state']="successful"
        result['status']=f"Fetched page successfully ({response.status_code}); {len(result['items'])} relevant links found."
        if not result['items']:
            result['status_state']="partial"
            result['status']="Page loaded, but no relevant announcement links could be extracted. Open the official page directly."
    except Exception as exc:
        result['status_state']="failed"
        result['status']=f"Could not fetch this page ({type(exc).__name__}). Use the official-site link below."
    return result

def fetch_updates(selected_categories=None, per_source=6):
    chosen=[s for s in SOURCES if selected_categories is None or s['category'] in selected_categories]
    if not chosen: return []
    # Bound concurrency and preserve source ordering; a slow site cannot block every other source.
    with ThreadPoolExecutor(max_workers=5) as pool:
        futures=[pool.submit(fetch_source, source, per_source) for source in chosen]
        return [future.result() for future in futures]
