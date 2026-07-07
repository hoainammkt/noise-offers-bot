#!/usr/bin/env python3
"""Noise Offers Bot - Offers + Slideshow CPM Scanner"""
import json, urllib.request, time, os

TOKEN = "8347004597:AAGJWXc2Hk6DRYA1L2cHykOhHpZErZtQtV0"
CHAT_ID = "5455452867"
AUTH_FILE = os.path.expanduser("~/.hermes/scripts/gemstreak_auth.json")

H = {
    "x-gs-platform": "ios", "x-gs-version": "1.8.1",
    "user-agent": "NoiseApp/68 CFNetwork/3860.600.12 Darwin/25.5.0",
    "accept": "application/json",
}

def load_auth():
    for p in [AUTH_FILE, "/tmp/gemstreak_auth.json"]:
        try:
            with open(p) as f:
                return json.load(f)
        except: pass
    raise SystemExit(1)

def api(path):
    auth = load_auth()
    req = urllib.request.Request(f"https://api.gemstreak.com{path}")
    req.add_header("x-gs-token", auth["x_gs_token"])
    req.add_header("x-device-id", auth["x_device_id"])
    req.add_header("x-session-id", auth["x_session_id"])
    for k, v in H.items():
        req.add_header(k, v)
    return json.loads(urllib.request.urlopen(req).read())

def supabase(path):
    auth = load_auth()
    req = urllib.request.Request(f"https://esavypkvidvfvdqvcucx.supabase.co{path}")
    req.add_header("apikey", auth["supabase_anon_key"])
    req.add_header("Authorization", auth["supabase_bearer"])
    return json.loads(urllib.request.urlopen(req).read())

def tg_send(text):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    data = json.dumps({"chat_id": CHAT_ID, "text": text, "parse_mode": "Markdown"}).encode()
    urllib.request.urlopen(urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"}))

def scan_slideshow():
    """Scan for slideshow brands with CPM > $0.5"""
    # Get offers with payout from API
    api_offers = api("/api/app/offers")
    payout_map = {}
    for o in api_offers:
        p = o.get("payout", {})
        payout_map[o["id"]] = {
            "cpm": p.get("views", 0),
            "cap": p.get("cap", "?"),
            "per_post": p.get("per_post", 0),
        }
    
    # Get active offers with "slide" in name
    try:
        offs = supabase("/rest/v1/offers?select=id,organization_id,campaign_name,min_creator_level&active=eq.true&limit=500")
    except:
        offs = []
    
    slides = [o for o in offs if "slide" in (o.get("campaign_name") or "").lower()]
    
    # Get brand names
    joined = api("/api/app/brands/joined")
    brand_map = {b["id"]: b["name"] for b in joined}
    
    results = []
    for o in slides[:25]:
        org = o["organization_id"]
        name = o.get("campaign_name", "?")
        level = o.get("min_creator_level", "?")
        
        # Get brand name
        if org not in brand_map:
            try:
                b = api(f"/api/app/brands/{org}")
                brand_map[org] = b.get("brand", {}).get("name", f"Org#{org}")
            except:
                brand_map[org] = f"Org#{org}"
        
        # Check if slideshow content & get ACTUAL offer_id
        try:
            post = api(f"/api/app/content/post?forceNew=true&orgId={org}")
            slides_count = len(post.get("content_templates", {}).get("content_template_slides", []))
            actual_offer_id = post.get("content_templates", {}).get("offer_id")
        except:
            continue
        
        if not slides_count:
            continue
        
        # Get payout using ACTUAL offer_id from content
        p = payout_map.get(actual_offer_id, {})
        cpm = p.get("cpm", 0)
        cap = p.get("cap", "?")
        desc = (post.get("description") or "")[:80]
        
        results.append({
            "brand": brand_map[org], "org": org, "offer_id": actual_offer_id,
            "cpm": cpm, "cap": cap, "level": level,
            "slides": slides_count, "desc": desc,
        })
    
    return results

def main():
    results = scan_slideshow()
    
    # Filter high CPM
    high = [r for r in results if r["cpm"] >= 0.5]
    all_slides = [r for r in results if r["cpm"] > 0]
    
    # Get earnings
    try:
        earnings = api("/api/app/earnings")
        total = earnings.get("total", 0)
        wd = earnings.get("withdrawableEarnings", 0)
    except:
        total = wd = 0
    
    lines = [f"📊 *NOISE SLIDESHOW REPORT*"]
    lines.append(f"💰 Earnings: *${total:.4f}* | Rút được: *${wd:.4f}*\n")
    
    if high:
        lines.append(f"🔥 *{len(high)} BRANDS CPM >$0.5:*")
        for r in sorted(high, key=lambda x: -x["cpm"]):
            lines.append(f"  • *{r['brand']}* — ${r['cpm']:.2f} CPM | cap={r['cap']} | {r['slides']} slides")
        lines.append("")
    
    if all_slides:
        lines.append(f"📋 *{len(all_slides)} slideshow có CPM:*")
        for r in sorted(all_slides, key=lambda x: -x["cpm"])[:10]:
            mark = "🔥" if r["cpm"] >= 0.5 else "  "
            lines.append(f"  {mark} {r['brand']}: ${r['cpm']:.2f} CPM | {r['slides']} slides")
    
    # Also show no-CPM slideshow brands
    no_cpm = [r for r in results if r["cpm"] == 0]
    if no_cpm and len(no_cpm) <= 10:
        lines.append(f"\n❓ *{len(no_cpm)} chưa có CPM:*")
        for r in no_cpm:
            lines.append(f"  • {r['brand']} ({r['slides']} slides)")
    
    lines.append(f"\n🕐 {time.strftime('%Y-%m-%d %H:%M')}")
    
    tg_send("\n".join(lines))
    print(f"Sent: {len(high)} high CPM, {len(all_slides)} with CPM, {len(no_cpm)} no CPM")

if __name__ == "__main__":
    main()
