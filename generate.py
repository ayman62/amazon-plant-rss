import json, pathlib, re, datetime, xml.etree.ElementTree as ET
from email.utils import format_datetime
from urllib.parse import urlencode
ROOT=pathlib.Path(__file__).resolve().parent
TAG='yessoshop-20'
MEDIA='http://search.yahoo.com/mrss/'
ET.register_namespace('media',MEDIA)
def generate():
    products=json.loads((ROOT/'products.json').read_text())
    rss=ET.Element('rss',version='2.0'); c=ET.SubElement(rss,'channel')
    def add(parent,key,value): ET.SubElement(parent,key).text=str(value)
    add(c,'title','Indoor Plant Stand with Grow Lights'); add(c,'link','https://www.amazon.com/s?'+urlencode({'k':'Indoor Plant Stand with Grow Lights','tag':TAG})); add(c,'description','Curated indoor plant stands. As an Amazon Associate I earn from qualifying purchases.'); add(c,'ttl',1440); add(c,'lastBuildDate',format_datetime(datetime.datetime.now(datetime.timezone.utc)))
    seen=set()
    for p in products:
        asin=p['asin'].strip().upper()
        if not re.fullmatch(r'[A-Z0-9]{10}',asin): raise ValueError('Invalid ASIN: '+asin)
        if asin in seen: continue
        seen.add(asin)
        item=ET.SubElement(c,'item'); url=f'https://www.amazon.com/dp/{asin}?tag={TAG}'
        add(item,'title',p['title']); add(item,'link',url); ET.SubElement(item,'guid',isPermaLink='false').text='amazon-us:'+asin
        add(item,'description',p.get('description','')+' #ad — As an Amazon Associate I earn from qualifying purchases.')
        if p.get('image_url','').startswith('https://'): ET.SubElement(item,'{'+MEDIA+'}content',url=p['image_url'],medium='image')
        if len(seen)==10: break
    out=ROOT/'public'; out.mkdir(exist_ok=True); tmp=out/'feed.tmp'; ET.ElementTree(rss).write(tmp,encoding='utf-8',xml_declaration=True); tmp.replace(out/'feed.xml'); print(f'Generated {len(seen)} items in {out}/feed.xml')
if __name__=='__main__': generate()
