import time, json, urllib.request, subprocess



TG_TOKEN = open('/home/ubuntu/.tg_token').read().strip()

CHAT_ID = "6471807619"



def send(msg):

    payload = json.dumps({"chat_id": CHAT_ID, "text": msg})

    subprocess.run([

        "curl","-s","-X","POST",

        "https://api.telegram.org/bot"+TG_TOKEN+"/sendMessage",

        "-H","Content-Type: application/json",

        "-d",payload

    ])



def fetch(url):

    try:

        with urllib.request.urlopen(url, timeout=10) as r:

            return json.loads(r.read().decode("utf-8"))

    except:

        return {}



def get_data():

    p = fetch("https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd&include_24hr_change=true")

    btc = p.get("bitcoin", {})

    return btc.get("usd",0), btc.get("usd_24h_change",0)



def score(change):

    s = 0

    if change > 0: s += 5

    if change > 1: s += 5

    if change < -1: s -= 3

    return s



print("BTC ENGINE STARTED")



while True:

    price, change = get_data()

    s = score(change)



    print("Price:", price, "| Change:", round(change,2), "% | Score:", s)



    if s >= 7:

        msg = f"BTC SIGNAL\nPrice: ${price}\nChange: {change:.2f}%\nScore: {s}"

        send(msg)

        print("ALERT SENT")

    else:

        print("NO TRADE")



    time.sleep(180)

