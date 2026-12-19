import os, json, urllib.request, urllib.error, pathlib, datetime, re, html
import xml.etree.ElementTree as ET
from email.utils import format_datetime
from urllib.parse import urlparse, parse_qs
ROOT = pathlib.Path(__file__).resolve().parent
TAG = 'yessoshop-20'
KEYWORD = 'Indoor Plant Stand with Grow Lights'
MARKET = 'www.amazon.com'
MEDIA = 'http://search.yahoo.com/mrss/'
ET.register_namespace('media', MEDIA)

def post(url, payload, headers=None):
    req = urllib.request.Request(url, data=json.dumps(payload).encode(), headers={'Content-Type':'application/json', **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            return json.load(response)
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f'Amazon HTTP {exc.code} at {url}; check credentials, eligibility or rate limits.') from None

def fetch():
    version = os.environ['AMAZON_CREDENTIAL_VERSION'].strip()
    endpoints = {'3.1':'api.amazon.com','3.2':'api.amazon.co.uk','3.3':'api.amazon.co.jp'}
    if version not in endpoints:
        raise RuntimeError('Expected current credential version 3.1, 3.2 or 3.3; obtain current credentials if necessary.')
    token = post('https://'+endpoints[version]+'/auth/o2/token', {'grant_type':'client_credentials','client_id':os.environ['AMAZON_CREDENTIAL_ID'],'client_secret':os.environ['AMAZON_CREDENTIAL_SECRET'],'scope':'creatorsapi::default'})['access_token']
    result = post('https://creatorsapi.amazon/catalog/v1/searchItems', {'keywords':KEYWORD,'marketplace':MARKET,'partnerTag':TAG,'itemCount':10,'resources':['images.primary.large','itemInfo.title']}, {'Authorization':'Bearer '+token,'x-marketplace':MARKET})
    return result.get('searchResult',{}).get('items',[])

def generate(products, out):
    dates = {}
    if out.exists():
        for item in ET.parse(out).findall('./channel/item'):
            dates[item.findtext('guid')] = item.findtext('pubDate')
    now = format_datetime(datetime.datetime.now(datetime.timezone.utc))
    rss = ET.Element('rss',version='2.0'); channel = ET.SubElement(rss,'channel')
    def add(parent,key,value): ET.SubElement(parent,key).text = value
    add(channel,'title',KEYWORD); add(channel,'link','https://ayman62.github.io/amazon-plant-rss/'); add(channel,'description','As an Amazon Associate I earn from qualifying purchases.'); add(channel,'lastBuildDate',now); add(channel,'ttl','1440')
    seen=set()
    for p in products:
        asin=p.get('asin',''); title=p.get('itemInfo',{}).get('title',{}).get('displayValue'); image=p.get('images',{}).get('primary',{}).get('large',{}).get('url',''); link=p.get('detailPageURL','')
        parsed=urlparse(link)
        if not re.fullmatch(r'[A-Z0-9]{10}',asin) or asin in seen or not title or not image.startswith('https://') or parsed.scheme!='https' or parsed.hostname!=MARKET or TAG not in parse_qs(parsed.query).get('tag',[]): continue
        seen.add(asin); item=ET.SubElement(channel,'item'); guid='amazon-us:'+asin
        add(item,'title',title); add(item,'link',link); ET.SubElement(item,'guid',isPermaLink='false').text=guid; add(item,'pubDate',dates.get(guid) or now)
        add(item,'description','#ad — As an Amazon Associate I earn from qualifying purchases. '+html.escape(title)+'<br><img src="'+html.escape(image,quote=True)+'">')
        ET.SubElement(item,'{'+MEDIA+'}content',url=image,medium='image')
        if len(seen)==10: break
    if not seen: raise RuntimeError('No valid products returned; no feed published.')
    out.parent.mkdir(parents=True,exist_ok=True); tmp=out.with_suffix('.tmp'); ET.ElementTree(rss).write(tmp,encoding='utf-8',xml_declaration=True); tmp.replace(out)
    print(f'Generated {len(seen)} products.')

if __name__=='__main__': generate(fetch(),ROOT/'public'/'feed.xml')
