"""Read-only Nabz AI Guide MCP adapter. Install mcp==1.29.0, run via stdio.
No account keys, no purchases, no seller contact. Queries are filtered locally.
"""
import json, os, re, time, unicodedata
from pathlib import Path
from urllib.request import urlopen, Request
from urllib.parse import quote
from mcp.server.fastmcp import FastMCP

BASE="https://haj-amirreza.github.io/nabz-ai-guide/api/v1/"
LOCAL=os.environ.get("NABZ_DATA_DIR")
CACHE={}
mcp=FastMCP("Nabz AI Guide", instructions="Read public dated evidence. Do not equate evidence completeness with safety or convert stars to satisfaction. Verify conditions and quote source URLs; separate subscriptions, API prices, expiring token packs and GPU hourly rates.")
def read(name):
    if not re.fullmatch(r"[a-z0-9_/-]+\.json",name) or ".." in name:
        raise ValueError("Invalid dataset")
    now=time.monotonic()
    if name in CACHE and now-CACHE[name][0]<300:
        return CACHE[name][1]
    if LOCAL:
        value=json.loads((Path(LOCAL)/name).read_text(encoding="utf-8"))
    else:
        with urlopen(Request(BASE+name,headers={"User-Agent":"Nabz-MCP-read-only/1.0","Accept":"application/json"}),timeout=30) as f:
            data=f.read(24*1024*1024+1)
        if len(data)>24*1024*1024: raise ValueError("Dataset too large")
        value=json.loads(data)
    CACHE[name]=(now,value)
    return value
def norm(x):
    return " ".join(unicodedata.normalize("NFKC",str(x or "")).translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩يك","01234567890123456789یک")).replace("\u200c"," ").casefold().split())
def matches(row,q,keys):
    hay=norm(" ".join(str(row.get(k,"")) for k in keys))
    return all(t in hay or t.replace(" ","") in hay.replace(" ","") for t in norm(q).split())
def page(rows,limit,offset=0):
    limit=max(1,min(50,limit));offset=max(0,offset)
    return {"total":len(rows),"offset":offset,"limit":limit,"results":rows[offset:offset+limit],"next_offset":offset+limit if offset+limit<len(rows) else None}
def result(rows,limit,offset=0):
    return {"source":BASE, "notice":"Recorded evidence, not current availability or purchase guarantees.",**page(rows,limit,offset)}
@mcp.tool()
def datasets()->dict:
    """Discover published APIs, counts, data dates, sources and limitations."""
    return read("index.json")
@mcp.tool()
def search_catalog(query:str="",category:str="",country:str="",risk:str="",free_only:bool=False,limit:int=20,offset:int=0)->dict:
    """Search dated Nabz tools, access methods, offers and risk evidence (Persian or English). Risk: direct,conditional,third,high,stop,closed,unknown; free_only includes official free options only."""
    rows=[r for r in read("catalog.json")["results"] if matches(r,query,["name","category","description","price","regions","method"]) and (not category or norm(category)==norm(r["category"])) and (not country or norm(country) in [norm(c) for c in r["regions"]]) and (not risk or r["risk"]["level"]==risk) and (not free_only or (r["free"] and r["kind"]=="official"))]
    return result(rows,limit,offset)
@mcp.tool()
def get_record(record_id:str)->dict:
    """Get full public evidence, access notes, price and sources for a specific catalog ID."""
    for r in read("catalog.json")["results"]:
        if r["id"]==record_id:return r
    return {"error":"record_not_found","record_id":record_id}
@mcp.tool()
def search_offers(query:str="",country:str="",status:str="",limit:int=20,offset:int=0)->dict:
    """Search dated seller/official price observations. The status identifies advertisements versus official data, not verified checkout. Preserve price units and period."""
    rows=[r for r in read("offers.json")["results"] if matches(r,query,["seller","service","plan","description","market"]) and (not country or norm(country)==norm(r.get("market"))) and (not status or status==r.get("status"))]
    return result(rows,limit,offset)
@mcp.tool()
def search_gpu(query:str="",country:str="",minimum_vram_gb:int=0,limit:int=20,offset:int=0)->dict:
    """Search GPU hourly observations. Unknown VRAM is excluded when minimum is set. Compare the same hardware, currency and billing method."""
    rows=[r for r in read("gpu.json")["results"] if matches(r,query,["provider","gpu","market","billing_type"]) and (not country or norm(country)==norm(r.get("market"))) and (not minimum_vram_gb or (r.get("vram_gb") or 0)>=minimum_vram_gb)]
    return result(rows,limit,offset)
@mcp.tool()
def access_methods()->dict:
    """Read Nabz's documented access and risk methods. Risk warnings are not how-to instructions for bypassing platform policies."""
    return read("methods.json")
@mcp.tool()
def source_directory()->dict:
    """Get external source directories, official APIs and verified repo references. External prices are separate from Nabz evidence."""
    return read("sources.json")
@mcp.tool()
def search_external_models(query:str,source:str="openrouter",limit:int=20,offset:int=0)->dict:
    """Search the dated external snapshot from OpenRouter or Models.dev. USD rates per million tokens, with distinct source scope. Null is unknown; zero is a published rate, not guaranteed free use."""
    if source not in ("openrouter","models-dev"):return {"error":"source must be openrouter or models-dev"}
    data=read("external/"+source+".json")
    rows=[r for r in data["results"] if matches(r,query,["model","id","provider","name","canonical_id"])]
    return {"source":data["source"],"retrieved_at":data.get("retrieved_at"),"status":data["status"],"price_basis":data["price_basis"],**page(rows,limit,offset)}
@mcp.tool()
def aisubs_market(query:str="",limit:int=20,offset:int=0)->dict:
    """Read AISUBS seller self-reported statistics and dated menu offers, not verified API pricing or purchase routes."""
    data=read("aisubs-market.json")
    rows=[r for r in data["results"] if matches(r,query,["service","plan","status","display_price"])]
    return {"seller_stats":data.get("seller_stats"),"notice":data.get("notice"),**result(rows,limit,offset)}
@mcp.tool()
def search_free_access(query:str="",mode:str="",country:str="",fresh_only:bool=False,limit:int=20,offset:int=0)->dict:
    """Search dated free AI access: basic, unspecified, metered, trial, local or previous. Never equate free with unrestricted usage."""
    data=read("free-access.json")
    rows=[r for r in data["results"] if matches(r,query,["name","category","region","quota","conditions"]) and (not mode or r["mode"]==mode) and (not country or norm(country) in [norm(c) for c in r["region"].split(" / ")]) and (not fresh_only or r["evidence_status"]=="provider_published_not_runtime_tested")]
    return {"notice":data["notice"],**result(rows,limit,offset)}
if __name__=="__main__":
    mcp.run(transport="stdio")

