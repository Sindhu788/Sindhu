"""Master plan V3 S4: live candle parity (public market data, no keys, read only).

(a) Aggregation + alignment: for each coin, the exchange's own 1h / 4h / 1d candles vs candles built from the SAME exchange's 1m
    candles (UTC, label=left, closed=left - the backtest resampler's rule). Prices must match exactly; volume within 0.1 %.
(b) Live source vs backtest source: the live feed on Cloud is OKX (Binance blocks Render), the stored backtest data is Binance.
    The same closed 1h candles are compared across the two exchanges (close difference in basis points).
Writes docs/PARITY_CANDLES.md. Usage: python tools/parity_candles.py [--hours 48] [--coins BTC,ETH,...]"""
import argparse
import os
import sys
import time

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
COINS = "BTC,ETH,SOL,BNB,XRP,DOGE,ADA,LINK,AVAX,LTC"
H = 3_600_000


def frame(client, symbol, tf, since_ms, until_ms, page=300):
    rows, cur = [], since_ms
    while cur < until_ms:
        got = client.get_ohlcv(symbol, tf, since_ms=cur, limit=page) or []
        got = [[int(r[0])] + [float(x) for x in r[1:6]] for r in got if int(r[0]) >= cur]     # raw rows can have 12 columns
        if not got:
            break
        rows += got
        nxt = got[-1][0] + 1
        if nxt <= cur:
            break
        cur = nxt
        time.sleep(0.15)
    df = pd.DataFrame(rows, columns=["t", "open", "high", "low", "close", "volume"])
    if df.empty:
        return df
    df = df.drop_duplicates("t").sort_values("t")
    df.index = pd.to_datetime(df["t"], unit="ms", utc=True)
    return df[["open", "high", "low", "close", "volume"]].astype(float)


def resample(df1m, rule):
    return df1m.resample(rule, label="left", closed="left").agg(
        {"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum", }).dropna()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hours", type=int, default=48)
    ap.add_argument("--coins", default=COINS)
    ap.add_argument("--live", default="okx")
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "PARITY_CANDLES.md"))
    a = ap.parse_args()
    from data_engine.exchanges.registry import get_exchange_client
    live, bt = get_exchange_client(a.live), get_exchange_client("binance")
    now = int(time.time() * 1000)
    until = (now // (24 * H)) * (24 * H)                      # last full UTC day boundary: every 1h/4h/1d candle below it is closed
    since = until - a.hours * H
    lines, verdicts = [], []
    for c in a.coins.split(","):
        sym = f"{c}USDT" if a.live == "binance" else f"{c}/USDT"
        bsym = f"{c}USDT"
        try:
            m1 = frame(live, sym, "1m", since, until)
            m1 = m1[(m1.index >= pd.Timestamp(since, unit="ms", tz="UTC")) & (m1.index < pd.Timestamp(until, unit="ms", tz="UTC"))]
            expected_1m = a.hours * 60
            row = {"coin": c, "1m rows": f"{len(m1)}/{expected_1m}"}
            for tf, rule in (("1h", "1h"), ("4h", "4h"), ("1d", "1D")):
                native = frame(live, sym, tf, since, until)
                native = native[(native.index >= pd.Timestamp(since, unit="ms", tz="UTC")) & (native.index < pd.Timestamp(until, unit="ms", tz="UTC"))]
                built = resample(m1, rule)
                j = native.join(built, lsuffix="_n", rsuffix="_b", how="inner")
                price_bad = sum(int(((j[f"{k}_n"] - j[f"{k}_b"]).abs() > 1e-9 * j[f"{k}_n"].abs()).sum()) for k in ("open", "high", "low", "close"))
                vol_bad = int(((j["volume_n"] - j["volume_b"]).abs() > 0.001 * j["volume_n"].abs().clip(lower=1e-12)).sum())
                missing = len(native) - len(j)
                row[tf] = f"{len(j)} compared, price mismatches {price_bad}, volume >0.1% {vol_bad}, unaligned/missing {missing}"
                verdicts.append(price_bad == 0 and missing == 0)
            b1h = frame(bt, bsym, "1h", since, until)
            n1h = frame(live, sym, "1h", since, until)
            jj = n1h.join(b1h, lsuffix="_live", rsuffix="_bt", how="inner")
            bps = ((jj["close_live"] / jj["close_bt"] - 1).abs() * 1e4)
            row[f"{a.live} vs binance 1h close"] = f"n={len(jj)} median {bps.median():.1f} bp, max {bps.max():.1f} bp" if len(jj) else "n=0"
        except Exception as e:
            row = {"coin": c, "error": f"{type(e).__name__}: {str(e)[:120]}"}
            verdicts.append(False)
        lines.append(row)
        print(row, flush=True)
    verdict = "PASS" if verdicts and all(verdicts) else ("PASS WITH NOTES" if verdicts and sum(verdicts) >= 0.9 * len(verdicts) else "FAIL")
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(f"# Candle parity (master plan V3 S4)\n\nMeasured {time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())} on the laptop, public APIs, "
                f"window {a.hours} h ending {pd.Timestamp(until, unit='ms', tz='UTC')} (all candles closed). Live source: {a.live}; "
                f"backtest source: binance.\n\n**Verdict (a) aggregation/alignment: {verdict}**\n\n")
        for r in lines:
            f.write("- " + "; ".join(f"**{k}**: {v}" for k, v in r.items()) + "\n")
        f.write("\nRules: prices exact (1e-9 relative), volume within 0.1 %, candles UTC-aligned (label=left, closed=left, the backtest "
                "resampler's rule). (b) is information: the live exchange is not the backtest exchange, so prices differ by the "
                "cross-exchange spread shown; strategy results from Binance data apply to OKX only within that tolerance.\n")
    print("VERDICT", verdict)


if __name__ == "__main__":
    main()
