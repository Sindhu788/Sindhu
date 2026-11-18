"""P12 resumable downloader: Binance public archive (data.binance.vision), checksum-verified, own data folder.
Usage: python download.py   (safe to restart; finished (coin,file) pairs are skipped)."""
import hashlib, io, json, os, sys, time, zipfile, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
import pandas as pd

OUT = os.environ.get("P12_DATA", "D:/sindhu_p12_data")
BASE = "https://data.binance.vision/data"
COINS = "BTC ETH BNB XRP ADA DOGE SOL TRX DOT MATIC LINK LTC BCH AVAX UNI ATOM XLM ETC FIL NEAR ALGO VET ICP THETA EOS XTZ AAVE SAND MANA AXS FTM EGLD CHZ GRT KSM MKR SNX COMP YFI ZEC DASH NEO IOTA ONT QTUM BAT ENJ CRV 1INCH RUNE LUNA FTT HBAR APE SHIB FLOW KAVA ZIL ARB OP APT INJ SUI FET RNDR IMX LDO PEPE TIA AR STX GALA CAKE WAVES XMR POL RENDER".split()
FUND = "BTC ETH BNB SOL XRP ADA DOGE LINK LTC AVAX DOT MATIC ATOM NEAR FIL UNI TRX ETC".split()
START, END = (2019, 1), (2026, 10)
KL = ["open_time", "open", "high", "low", "close", "volume", "close_time", "quote_volume", "n", "tb", "tq", "ig"]


def months():
    y, m = START
    while (y, m) <= END:
        yield f"{y}-{m:02d}"
        m += 1
        if m == 13:
            y, m = y + 1, 1


def get(url):
    for k in range(4):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "p12-research"}), timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            time.sleep(2 * (k + 1))
        except Exception:
            time.sleep(2 * (k + 1))
    raise RuntimeError("fetch failed " + url)


def one(job):
    kind, sym, ym = job
    d = f"{OUT}/{kind}/{sym}"
    os.makedirs(d, exist_ok=True)
    f = f"{d}/{ym}.parquet"
    if os.path.exists(f) or os.path.exists(f + ".none"):
        return job, "skip"
    if kind == "kl":
        url = f"{BASE}/spot/monthly/klines/{sym}/1d/{sym}-1d-{ym}.zip"
    else:
        url = f"{BASE}/futures/um/monthly/fundingRate/{sym}/{sym}-fundingRate-{ym}.zip"
    z = get(url)
    if z is None:
        open(f + ".none", "w").close()
        return job, "404"
    chk = get(url + ".CHECKSUM")
    if chk is None or hashlib.sha256(z).hexdigest() != chk.decode().split()[0]:
        return job, "CHECKSUM_FAIL"
    raw = zipfile.ZipFile(io.BytesIO(z)).read(zipfile.ZipFile(io.BytesIO(z)).namelist()[0]).decode()
    if kind == "kl":
        df = pd.read_csv(io.StringIO(raw), header=None if raw[0].isdigit() else 0, names=KL if raw[0].isdigit() else None)
        df = df[KL[:8]] if list(df.columns)[:8] == KL[:8] else df.iloc[:, :8].set_axis(KL[:8], axis=1)
    else:
        df = pd.read_csv(io.StringIO(raw))
    df.to_parquet(f)
    return job, "ok"


if __name__ == "__main__":
    try:
        os.nice(10)
    except Exception:
        pass
    jobs = [("kl", c + "USDT", m) for c in COINS for m in months()] + [("fr", c + "USDT", m) for c in FUND for m in months()]
    log = open(f"{OUT}/progress.log", "a")
    st = {}
    with ThreadPoolExecutor(16) as ex:
        for i, (job, s) in enumerate(ex.map(one, jobs)):
            st[s] = st.get(s, 0) + 1
            if s == "CHECKSUM_FAIL":
                log.write(f"{job} CHECKSUM_FAIL\n")
            if i % 200 == 0:
                log.write(f"{i}/{len(jobs)} {st}\n"); log.flush()
    log.write(f"DONE {st}\n"); log.close()
