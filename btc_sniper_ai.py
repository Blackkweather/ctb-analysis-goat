
import json, urllib.request, subprocess

from datetime import datetime



# --------------------

# DATA

# --------------------

def fetch(url):

    try:

        with urllib.request.urlopen(url, timeout=10) as r:

            return json.loads(r.read())

    except:

        return {}



def get_data():

    price_data = fetch("https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd&include_24hr_change=true")



    price = price_data.get("bitcoin", {}).get("usd", 0)

    change = price_data.get("bitcoin", {}).get("usd_24h_change", 0)



    funding = fetch("https://fapi.binance.com/fapi/v1/fundingRate?symbol=BTCUSDT&limit=1")

    funding = float(funding[0]["fundingRate"]) if funding else 0



    oi = fetch("https://fapi.binance.com/fapi/v1/openInterest?symbol=BTCUSDT")

    oi = float(oi.get("openInterest", 0))



    klines = fetch("https://api.binance.com/api/v3/klines?symbol=BTCUSDT&interval=1h&limit=50")

    closes = [float(k[4]) for k in klines] if klines else []



    return {

        "price": price,

        "change": change,

        "funding": funding,

        "oi": oi,

        "closes": closes

    }



# --------------------

# SCORING

# --------------------

def score(m):

    closes = m["closes"]

    if len(closes) < 10:

        return 0



    trend = 10 if closes[-1] > closes[0] else 5

    momentum = 15 if abs(m["change"]) < 5 else 10

    funding_score = 20 if m["funding"] < 0 else 10

    oi_score = 15 if m["oi"] > 50000 else 10



    high = max(closes)

    low = min(closes)

    compression = 20 if (high - low) / low < 0.03 else 10



    return trend + momentum + funding_score + oi_score + compression



# --------------------

# MAIN

# --------------------

data = get_data()

s = score(data)



print("Score:", s)



if s >= 75:

    msg = f"""

í ½íº¨ BTC SNIPER SIGNAL



Price: {data['price']}

Change: {data['change']}%

Funding: {data['funding']}

OI: {data['oi']}

Score: {s}



í ½í´¥ HIGH PROBABILITY SETUP

"""



    print(msg)

else:

    print("NO TRADE - LOW EDGE ENVIRONMENT")

