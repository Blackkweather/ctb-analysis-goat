
# -*- coding: utf-8 -*-

import json, urllib.request, datetime



def fetch(url):

    try:

        with urllib.request.urlopen(url, timeout=10) as r:

            return json.loads(r.read())

    except Exception as e:

        print("Fetch error:", e)

        return {}



def send(msg):

    token = open("/home/ubuntu/.tg_token").read().strip()

    cfg = json.load(open("/home/ubuntu/.openclaw/openclaw.json"))

    chat_id = cfg.get("telegram", {}).get("chat_id") or cfg.get("chat_id")

    url = f"https://api.telegram.org/bot{token}/sendMessage"

    data = json.dumps({"chat_id": chat_id, "text": msg, "parse_mode": "Markdown"}).encode()

    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})

    urllib.request.urlopen(req, timeout=10)



def get_btc():

    d = fetch("https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd&include_24hr_change=true&include_market_cap=true")

    b = d.get("bitcoin", {})

    return b.get("usd", 0), b.get("usd_24h_change", 0), b.get("usd_market_cap", 0)



def get_top_altcoins():

    coins = fetch("https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&order=market_cap_desc&per_page=10&page=1")

    results = []

    for c in coins:

        if c["symbol"].upper() == "BTC":

            continue

        results.append({"symbol": c["symbol"].upper(), "price": c["current_price"], "change": c["price_change_percentage_24h"] or 0})

    return results[:5]



def get_fear_greed():

    d = fetch("https://api.alternative.me/fng/?limit=1")

    if d and d.get("data"):

        return int(d["data"][0]["value"]), d["data"][0]["value_classification"]

    return None, "Unknown"



def get_dominance():

    d = fetch("https://api.coingecko.com/api/v3/global")

    dom = d.get("data", {}).get("market_cap_percentage", {})

    return dom.get("btc", 0), dom.get("eth", 0)



def morning_briefing():

    now = datetime.datetime.utcnow().strftime("%d %b %Y %H:%M UTC")

    price, change, mcap = get_btc()

    alts = get_top_altcoins()

    fg, fg_label = get_fear_greed()

    btc_dom, eth_dom = get_dominance()

    arrow = "UP" if change >= 0 else "DOWN"

    mcap_b = f"${mcap/1e9:.1f}B" if mcap else "N/A"

    lines = [

        f"[MORNING BRIEFING] {now}", "",

        f"BTC {arrow} ${price:,.0f}  ({change:+.2f}%)",

        f"Market Cap: {mcap_b}",

        f"Dominance: BTC {btc_dom:.1f}%  ETH {eth_dom:.1f}%",

        "", "TOP ALTCOINS (24h)"

    ]

    for a in alts:

        sign = "+" if a["change"] >= 0 else ""

        lines.append(f"  {a['symbol']}: ${a['price']:,.4g}  ({sign}{a['change']:.1f}%)")

    lines += ["", f"Fear & Greed: {fg}/100 - {fg_label}" if fg else "Fear & Greed: N/A", "", "-- OpenClaw OS"]

    send("\n".join(lines))

    print("Briefing sent.")



if __name__ == "__main__":

    morning_briefing()

