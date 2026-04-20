
#!/bin/bash

DATA=$(python3 -c "

import urllib.request, json

def fetch(url):

    try:

        with urllib.request.urlopen(url, timeout=10) as r:

            return json.loads(r.read())

    except:

        return {}

p = fetch('https://api.coingecko.com/api/v3/simple/price?ids=bitcoin,ethereum&vs_currencies=usd&include_24hr_change=true')

fg = fetch('https://api.alternative.me/fng/?limit=1')

btc = p.get('bitcoin', {})

eth = p.get('ethereum', {})

fear = fg.get('data', [{}])[0].get('value', 'N/A')

sentiment = fg.get('data', [{}])[0].get('value_classification', 'N/A')

print(f'BTC \${btc.get(\"usd\",0):,} ({btc.get(\"usd_24h_change\",0):+.2f}%) ETH \${eth.get(\"usd\",0):,} ({eth.get(\"usd_24h_change\",0):+.2f}%) Fear&Greed {fear}/100 ({sentiment})')

")

openclaw agent --agent sentinel --local -m "NEXUS CYCLE. Data: $DATA. Run all 5 steps." --channel telegram --reply-to 6471807619 --deliver --thinking off

