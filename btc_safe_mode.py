
import json

import urllib.request

import time



def fetch(url):

    try:

        with urllib.request.urlopen(url, timeout=10) as r:

            return json.loads(r.read().decode("utf-8"))

    except:

        return {}



def get_data():

    p = fetch("https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd&include_24hr_change=true")

    btc = p.get("bitcoin", {})



    price = btc.get("usd", 0)

    change = btc.get("usd_24h_change", 0)



    return price, change



def score(price, change):

    if price == 0:

        return 0



    trend = 10 if abs(change) < 3 else 5

    vol = 10 if abs(change) < 5 else 5



    return trend + vol



print("SAFE MODE RUNNING (NO LLM CALLS)")



while True:

    price, change = get_data()

    s = score(price, change)



    print("PRICE:", price)

    print("CHANGE:", change)

    print("SCORE:", s)



    if s >= 18:

        print("HIGH PROBABILITY SETUP")

    else:

        print("NO TRADE - LOW EDGE ENVIRONMENT")



    print("----------------------------")

    time.sleep(60)

