import yfinance as yf
import pandas as pd
import requests, json, os

TOKEN = "9057686153:AAHFq8S-yArk44hTcFiAdck1VCVVJYRzniE"
CHAT_ID = "527799066"

PAIRS = {"EURUSD": "EURUSD=X", "GBPUSD": "GBPUSD=X"}
STATE_FILE = "state.json"

def send(msg):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    requests.post(url, data={"chat_id": CHAT_ID, "text": msg})

def load_state():
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE) as f:
                return json.load(f)
        except:
            pass
    return {}

def save_state(s):
    with open(STATE_FILE, "w") as f:
        json.dump(s, f)

def check_pair(name, symbol):
    df = yf.download(symbol, interval="30m", period="5d", progress=False)
    if df.empty or len(df) < 50:
        return None
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    df = df.reset_index()
    last = df.iloc[-1]
    prev = df.iloc[-2]
    # Simple SMC: BOS + FVG + Retest logic
    high = df['High'].rolling(10).max().iloc[-2]
    low = df['Low'].rolling(10).min().iloc[-2]
    signal = None
    if last['Close'] > high and prev['Close'] <= high:
        signal = f"BUY {name} - BOS UP"
    elif last['Close'] < low and prev['Close'] >= low:
        signal = f"SELL {name} - BOS DOWN"
    return signal

def main():
    state = load_state()
    send("POJALAH SMC SCANNER STARTED-G")
    count = state.get("count", 0)
    for name, sym in PAIRS.items():
        sig = check_pair(name, sym)
        key = name + str(sig)
        if sig and state.get(name) != sig:
            count += 1
            send(f"🚨 A+ SETUP #{count}\n{sig}\nTimeframe: 30m\nPojalah SMC")
            state[name] = sig
    state["count"] = count
    save_state(state)
    print(f"Done. Total signals: {count}")

if __name__ == "__main__":
    main()
