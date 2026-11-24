# SINDHU Glossary (English + Hinglish)

For the app help screen and the book. The longer book list is `docs/book/19_glossary.md`. All terms are about **paper-trading research**; nothing here is advice.

| Term | English meaning | Hinglish (seedhi baat) |
|---|---|---|
| Paper trading | Simulated trading with fake money | Nakli paise se practice; asli order kabhi nahi |
| MAIN_WALLET | The one official paper wallet that only a passed strategy may use | Asli test waala nakli wallet; jab tak strategy pass na ho, khali baithta hai |
| LAB wallet | Experiment wallets, separate from MAIN | Experiment wallet, MAIN se alag |
| Idle | MAIN_WALLET deliberately takes no trades | Jaan-boojh kar khali (safety, kharabi nahi) |
| Edge | A gain that survives luck, fees and slippage | Aisa faida jo kismat aur fees ke baad bhi bache |
| Backtest | Run a rule on past data | Purane data par rule chalana |
| Forward test | Test on new, unseen data as it arrives | Naye data par aage-aage imtihaan (S-A-vt ka test 2027-02-15 tak) |
| Pre-registration | A written, hash-locked test plan made before running | Test se pehle likh kar lock kiya plan; baad mein badal nahi sakte |
| Trial counter | Append-only count of every variant tried | Ab tak kitne tests chale; sirf badhta hai |
| DSR (Deflated Sharpe) | Sharpe adjusted for how many things were tried | Kitni cheezein try hui, uska hisaab laga kar Sharpe |
| PSR | Probability that the true Sharpe is above zero | Sharpe sach-much zero se upar hai, iski sambhavna |
| PBO | Probability that the "best" variant is just overfit | Sabse achha dikhne waala sirf fit hua hai, iska chance |
| CPCV | Combinatorial purged cross-validation (many train/test splits with gaps) | Data ko kai tukdon mein baant kar, beech mein gap rakh kar baar-baar jaanch |
| Overfitting | Fitting noise in past data | Purane data ke shor ko pakad lena |
| Lockbox | Data kept sealed for one final test | Ek hi baar kholne waala sealed data |
| Sealed data | Data research code may not read | Band data; research ise nahi padh sakta |
| Gate (10 checks) | The 10 tests a strategy must pass for MAIN | MAIN ke liye 10 imtihaan |
| Gross edge vs cost | Profit per trade before fees must be at least 2x the round-trip cost | Fee se pehle ka fayda, poore round-trip kharche ka kam se kam 2 guna |
| Slippage | Price moves between signal and fill | Order ka bhaav thoda khisak jaana |
| Fee (per side) | Cost on each buy or sell (0.15% in our model) | Har khareed/bechne par kharcha |
| Drawdown | Fall from a peak | Peak se kitna gira |
| Sharpe ratio | Return per unit of risk | Risk ke hisaab se return |
| Buy-and-hold | Buy once and wait | Ek baar khareed kar rakh dena (benchmark) |
| DCA | Buy a fixed amount every month | Har mahine thoda thoda kharidna |
| Benchmark | Simple strategy to beat | Muqabla karne ka seedha tareeqa |
| Trend following | Ride rising prices, exit on falls | Tezi ke saath chalna, girawat par nikalna |
| Donchian channel | Highest high / lowest low over N days | N din ka sabse upar / neeche; breakout ka rule |
| TSMOM | Time-series momentum: past return of an asset decides long or flat | Apne hi pichle return se tay hona: long ya cash |
| Vol targeting | Size positions so portfolio risk stays steady | Risk ek jaisa rakhne ke liye size badalna |
| Funding rate | Periodic payment between longs and shorts on perpetual futures | Perpetual futures mein long/short ke beech ka periodic bhugtan |
| Regime filter | Rule that sits out choppy or bad markets | Kharab market mein trade na lena |
| Long-only | Only buys, never shorts | Sirf khareedna, short nahi |
| Shadow mode | Signals recorded but no trade taken | Signal likhte hain, trade nahi |
| Safe-stop | System halts entries when data looks bad | Data kharab ho to naye trade khud ruk jaate hain |
| Feed guard | Pauses after stale data, resumes after fresh checks | Data purana to pause; 2 taaze check ke baad resume |
| Heartbeat | Regular "I am alive" check | Har kuch minute mein "main zinda hoon" jaanch |
| Cold start | A sleeping free server needs up to a minute to wake | Soya server jaagne mein 20-60 second |
| Scan | One pass that checks all coins for setups | Sab coins par ek baar jaanch |
| Slot-idempotent | A 5-minute slot runs at most once even if called twice | Ek slot sirf ek baar chalta hai, dobara bulane par bhi |
| Outbox | Messages queued locally until Telegram is configured | Telegram set hone tak local line mein ruke message |
| Ops bot | Telegram bot that only sends run reports | Sirf reports bhejne waala Telegram bot |
| Epoch | A numbered era of the MAIN wallet | MAIN wallet ka daur |
| Frozen config | A configuration that must never change | Jo kabhi badalna nahi |
| md5 baseline | Fingerprint of a file used to detect changes | File ki pehchaan; badli to pata chal jaata hai |
| UNVERIFIED | Claim without proof | Saboot nahi; sach mat maano |
| Secret | Token, password or key | Token, password ya key; kabhi share nahi, sirf naam batao |
| `.env.master` | The one git-ignored file holding secrets | Saare secrets ki ek git-ignored file |
| Brand mark (logo) | The SINDHU "S + river" symbol | SINDHU ka "S + nadi" ka nishaan |
| Wordmark | The logo as text | Naam ka likha hua roop |
