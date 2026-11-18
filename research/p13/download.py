"""P13 resumable downloader (2017-08 .. 2019-12 spot 1d klines, checksum verified). Reuses P12 downloader code."""
import os, sys
os.environ["P12_DATA"] = "D:/sindhu_p13_data"
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from concurrent.futures import ThreadPoolExecutor
from research.p12 import download as dl
dl.OUT = "D:/sindhu_p13_data"; dl.START, dl.END = (2017, 8), (2019, 12)
COINS = "BTC ETH BNB XRP LTC ADA EOS TRX BCH XLM NEO".split()
if __name__ == "__main__":
    os.makedirs(dl.OUT, exist_ok=True)
    jobs = [("kl", c + "USDT", m) for c in COINS for m in dl.months()]
    log = open(dl.OUT + "/progress.log", "a"); st = {}
    with ThreadPoolExecutor(8) as ex:
        for i, (job, s) in enumerate(ex.map(dl.one, jobs)):
            st[s] = st.get(s, 0) + 1
            if s == "CHECKSUM_FAIL": log.write(f"{job} CHECKSUM_FAIL\n")
    log.write(f"DONE {st}\n"); log.close()
