# Walk-forward results (train 4m / test 2m / step 2m, purge = max holding)

## ST01
```
{
 "windows": [
  {
   "train": [
    1761955200000,
    1772323200000
   ],
   "test": [
    1773792000000,
    1777593600000
   ],
   "chosen": {
    "L": 150,
    "buffer": 0.0
   },
   "is_pf": null,
   "is_n": 0,
   "oos_pf": null,
   "oos_n": 0,
   "oos_net_return": 0.0
  },
  {
   "train": [
    1767225600000,
    1777593600000
   ],
   "test": [
    1779062400000,
    1782864000000
   ],
   "chosen": {
    "L": 150,
    "buffer": 0.0
   },
   "is_pf": null,
   "is_n": 0,
   "oos_pf": 0.0,
   "oos_n": 2,
   "oos_net_return": -0.04654968515759672
  }
 ],
 "oos_trades": [
  {
   "entry_i": 201,
   "entry_price": 77552.24,
   "entry_time": 1779321600000,
   "exit_i": 203,
   "exit_price": 75539.5,
   "exit_time": 1779494400000,
   "reason_exit": "ma_exit",
   "stop_price": 71564.75950956083,
   "symbol": "BTCUSDT",
   "net": -0.02887110780266211
  },
  {
   "entry_i": 205,
   "entry_price": 77064.96,
   "entry_time": 1779667200000,
   "exit_i": 207,
   "exit_price": 75930.01,
   "exit_time": 1779840000000,
   "reason_exit": "ma_exit",
   "stop_price": 70962.72790406516,
   "symbol": "BTCUSDT",
   "net": -0.01767857735493461
  }
 ],
 "is_pf_mean": null,
 "oos_pf": 0.0,
 "oos_n": 2,
 "overfit": false,
 "verdict_line": "walk-forward: 2 windows, OOS trades 2, IS PF None, OOS PF 0.0"
}
```
## ST02
```
{
 "windows": [
  {
   "train": [
    1761955200000,
    1772323200000
   ],
   "test": [
    1772323200000,
    1777593600000
   ],
   "chosen": {
    "lookback": 30,
    "K": 4
   },
   "is_pf": null,
   "is_n": 0,
   "oos_pf": null,
   "oos_n": 0,
   "oos_net_return": 0.0
  },
  {
   "train": [
    1767225600000,
    1777593600000
   ],
   "test": [
    1777593600000,
    1782864000000
   ],
   "chosen": {
    "lookback": 30,
    "K": 4
   },
   "is_pf": null,
   "is_n": 0,
   "oos_pf": null,
   "oos_n": 0,
   "oos_net_return": 0.0
  }
 ],
 "oos_trades": [],
 "is_pf_mean": null,
 "oos_pf": null,
 "oos_n": 0,
 "overfit": false,
 "verdict_line": "walk-forward: 2 windows, OOS trades 0, IS PF None, OOS PF None"
}
```
## ST03
```
{
 "windows": [
  {
   "train": [
    1761955200000,
    1772323200000
   ],
   "test": [
    1772395200000,
    1777593600000
   ],
   "chosen": {
    "T": 5
   },
   "is_pf": 0.7639694033837193,
   "is_n": 417,
   "oos_pf": 0.4281741978163439,
   "oos_n": 489,
   "oos_net_return": -1.8122778185463195
  },
  {
   "train": [
    1767225600000,
    1777593600000
   ],
   "test": [
    1777665600000,
    1782864000000
   ],
   "chosen": {
    "T": 5
   },
   "is_pf": 0.6050417972735168,
   "is_n": 794,
   "oos_pf": 0.7566736004299127,
   "oos_n": 299,
   "oos_net_return": -0.49678125233985704
  }
 ],
 "oos_trades": [
  {
   "entry_i": 2975,
   "entry_price": 0.2761,
   "entry_time": 1772665200000,
   "exit_i": 2981,
   "exit_price": 0.2754,
   "exit_time": 1772686800000,
   "reason_exit": "rsi_exit",
   "stop_price": 0.2672416009951439,
   "symbol": "ADAUSDT",
   "net": -0.005523225484120875
  },
  {
   "entry_i": 3270,
   "entry_price": 0.2835,
   "entry_time": 1773727200000,
   "exit_i": 3272,
   "exit_price": 0.2865,
   "exit_time": 1773734400000,
   "reason_exit": "rsi_exit",
   "stop_price": 0.2752099848616427,
   "symbol": "ADAUSDT",
   "net": 0.007554805358100269
  },
  {
   "entry_i": 3301,
   "entry_price": 0.2764,
   "entry_time": 1773838800000,
   "exit_i": 3308,
   "exit_price": 0.2724,
   "exit_time": 1773864000000,
   "reason_exit": "rsi_exit",
   "stop_price": 0.26905069324534975,
   "symbol": "ADAUSDT",
   "net": -0.017423936454218913
  },
  {
   "entry_i": 3483,
   "entry_price": 0.2675,
   "entry_time": 1774494000000,
   "exit_i": 3485,
   "exit_price": 0.2628659572467001,
   "exit_time": 1774501200000,
   "reason_exit": "stop",
   "stop_price": 0.2628659572467001,
   "symbol": "ADAUSDT",
   "net": -0.02026713831745841
  },
  {
   "entry_i": 3761,
   "entry_price": 0.2528,
   "entry_time": 1775494800000,
   "exit_i": 3766,
   "exit_price": 0.24798861710698247,
   "exit_time": 1775512800000,
   "reason_exit": "stop",
   "stop_price": 0.24798861710698247,
   "symbol": "ADAUSDT",
   "net": -0.021970864188993522
  },
  {
   "entry_i": 3767,
   "entry_price": 0.2474,
   "entry_time": 1775516400000,
   "exit_i": 3773,
   "exit_price": 0.2456,
   "exit_time": 1775538000000,
   "reason_exit": "rsi_exit",
   "stop_price": 0.24286092101153867,
   "symbol": "ADAUSDT",
   "net": -0.010249379366681577
  },
  {
   "entry_i": 3802,
   "entry_price": 0.259,
   "entry_time": 1775642400000,
   "exit_i": 3806,
   "exit_price": 0.25347406600356764,
   "exit_time": 1775656800000,
   "reason_exit": "stop",
   "stop_price": 0.25347406600356764,
   "symbol": "ADAUSDT",
   "net": -0.024267248144916653
  },
  {
   "entry_i": 3807,
   "entry_price": 0.2525,
   "entry_time": 1775660400000,
   "exit_i": 3810,
   "exit_price": 0.2558,
   "exit_time": 1775671200000,
   "reason_exit": "rsi_exit",
   "stop_price": 0.24679794614718317,
   "symbol": "ADAUSDT",
   "net": 0.010034650993806293
  },
  {
   "entry_i": 3842,
   "entry_price": 0.2528,
   "entry_time": 177
```
## ST04
```
{
 "windows": [
  {
   "train": [
    1761955200000,
    1772323200000
   ],
   "test": [
    1773057600000,
    1777593600000
   ],
   "chosen": {
    "P": 20
   },
   "is_pf": 1.2445526085947674,
   "is_n": 84,
   "oos_pf": 0.5639904771618501,
   "oos_n": 92,
   "oos_net_return": -0.8337301987229491
  },
  {
   "train": [
    1767225600000,
    1777593600000
   ],
   "test": [
    1778328000000,
    1782864000000
   ],
   "chosen": {
    "P": 20
   },
   "is_pf": 1.0952551432466642,
   "is_n": 145,
   "oos_pf": 1.1162896744639976,
   "oos_n": 33,
   "oos_net_return": 0.06803380059106534
  }
 ],
 "oos_trades": [
  {
   "entry_i": 777,
   "entry_price": 0.2643,
   "entry_time": 1773144000000,
   "exit_i": 787,
   "exit_price": 0.259,
   "exit_time": 1773288000000,
   "reason_exit": "mid_exit",
   "stop_price": 0.255495,
   "symbol": "ADAUSDT",
   "net": -0.022988408042495134
  },
  {
   "entry_i": 793,
   "entry_price": 0.2717,
   "entry_time": 1773374400000,
   "exit_i": 799,
   "exit_price": 0.26214,
   "exit_time": 1773460800000,
   "reason_exit": "stop",
   "stop_price": 0.26214,
   "symbol": "ADAUSDT",
   "net": -0.03807597400366147
  },
  {
   "entry_i": 811,
   "entry_price": 0.2774,
   "entry_time": 1773633600000,
   "exit_i": 825,
   "exit_price": 0.2795,
   "exit_time": 1773835200000,
   "reason_exit": "mid_exit",
   "stop_price": 0.26637,
   "symbol": "ADAUSDT",
   "net": 0.004552111990629992
  },
  {
   "entry_i": 936,
   "entry_price": 0.2509,
   "entry_time": 1775433600000,
   "exit_i": 941,
   "exit_price": 0.244855,
   "exit_time": 1775505600000,
   "reason_exit": "stop",
   "stop_price": 0.244855,
   "symbol": "ADAUSDT",
   "net": -0.027016599453152046
  },
  {
   "entry_i": 995,
   "entry_price": 0.2489,
   "entry_time": 1776283200000,
   "exit_i": 1011,
   "exit_price": 0.251,
   "exit_time": 1776513600000,
   "reason_exit": "mid_exit",
   "stop_price": 0.241175,
   "symbol": "ADAUSDT",
   "net": 0.00541634314297923
  },
  {
   "entry_i": 1033,
   "entry_price": 0.2543,
   "entry_time": 1776830400000,
   "exit_i": 1038,
   "exit_price": 0.2483,
   "exit_time": 1776902400000,
   "reason_exit": "mid_exit",
   "stop_price": 0.24782500000000002,
   "symbol": "ADAUSDT",
   "net": -0.0265190103166133
  },
  {
   "entry_i": 793,
   "entry_price": 0.716,
   "entry_time": 1773374400000,
   "exit_i": 796,
   "exit_price": 0.70225,
   "exit_time": 1773417600000,
   "reason_exit": "stop",
   "stop_price": 0.70225,
   "symbol": "ASTERUSDT",
   "net": -0.02214189191073701
  },
  {
   "entry_i": 898,
   "entry_price": 0.687,
   "entry_time": 1774886400000,
   "exit_i": 902,
   "exit_price": 0.6681056319188884,
   "exit_time": 1774944000000,
   "reason_exit": "stop",
   "stop_price": 0.6681056319188884,
   "symbol": "ASTERUSDT",
   "net": -0.03041584134568165
  },
  {
   "entry_i": 948,
   "entry_price": 0.682,
   "entry_time": 1775606400000,
   "exit_i": 952,
   "exit_price": 0.66695,
   "exit_time": 1775664000000,
   "reason_exit": "stop",
 
```
## ST05
```
{
 "windows": [
  {
   "train": [
    1761955200000,
    1772323200000
   ],
   "test": [
    1774382400000,
    1777593600000
   ],
   "chosen": {
    "period": 10,
    "multiplier": 2
   },
   "is_pf": 0.18116429018872163,
   "is_n": 17,
   "oos_pf": 1.26999142468591,
   "oos_n": 33,
   "oos_net_return": 0.1825380833481659
  },
  {
   "train": [
    1767225600000,
    1777593600000
   ],
   "test": [
    1779652800000,
    1782864000000
   ],
   "chosen": {
    "period": 10,
    "multiplier": 3
   },
   "is_pf": 0.9983572874765234,
   "is_n": 21,
   "oos_pf": 1.1904576923762722,
   "oos_n": 7,
   "oos_net_return": 0.10054078531874333
  }
 ],
 "oos_trades": [
  {
   "entry_i": 1063,
   "entry_price": 638.27,
   "entry_time": 1777262400000,
   "exit_i": 1064,
   "exit_price": 625.87,
   "exit_time": 1777276800000,
   "reason_exit": "supertrend_flip",
   "stop_price": 627.6117746429844,
   "symbol": "BNBUSDT",
   "net": -0.0223648264892522
  },
  {
   "entry_i": 948,
   "entry_price": 71924.22,
   "entry_time": 1775606400000,
   "exit_i": 973,
   "exit_price": 71593.18,
   "exit_time": 1775966400000,
   "reason_exit": "supertrend_flip",
   "stop_price": 68540.95974384507,
   "symbol": "BTCUSDT",
   "net": -0.007584341592028143
  },
  {
   "entry_i": 983,
   "entry_price": 73322.0,
   "entry_time": 1776110400000,
   "exit_i": 1016,
   "exit_price": 75252.33,
   "exit_time": 1776585600000,
   "reason_exit": "supertrend_flip",
   "stop_price": 70746.62862870742,
   "symbol": "BTCUSDT",
   "net": 0.0232523817993584
  },
  {
   "entry_i": 1025,
   "entry_price": 76296.97,
   "entry_time": 1776715200000,
   "exit_i": 1066,
   "exit_price": 76793.1,
   "exit_time": 1777305600000,
   "reason_exit": "supertrend_flip",
   "stop_price": 73907.44802303867,
   "symbol": "BTCUSDT",
   "net": 0.003487631964584459
  },
  {
   "entry_i": 1075,
   "entry_price": 0.10137,
   "entry_time": 1777435200000,
   "exit_i": 1078,
   "exit_price": 0.10339,
   "exit_time": 1777478400000,
   "reason_exit": "supertrend_flip",
   "stop_price": 0.0974500508560241,
   "symbol": "DOGEUSDT",
   "net": 0.016871801895656846
  },
  {
   "entry_i": 948,
   "entry_price": 2240.01,
   "entry_time": 1775606400000,
   "exit_i": 973,
   "exit_price": 2213.7,
   "exit_time": 1775966400000,
   "reason_exit": "supertrend_flip",
   "stop_price": 2095.576739269741,
   "symbol": "ETHUSDT",
   "net": -0.014705806344657124
  },
  {
   "entry_i": 983,
   "entry_price": 2262.33,
   "entry_time": 1776110400000,
   "exit_i": 1013,
   "exit_price": 2348.59,
   "exit_time": 1776542400000,
   "reason_exit": "supertrend_flip",
   "stop_price": 2159.341431216961,
   "symbol": "ETHUSDT",
   "net": 0.035019109867155285
  },
  {
   "entry_i": 1033,
   "entry_price": 2363.63,
   "entry_time": 1776830400000,
   "exit_i": 1041,
   "exit_price": 2328.96,
   "exit_time": 1776945600000,
   "reason_exit": "supertrend_flip",
   "stop_price": 2266.196782076197,
   "symbol": "ETHUSDT",
   "net": -0.017619684712469663
  }
```
## ST06
```
{
 "windows": [
  {
   "train": [
    1761955200000,
    1772323200000
   ],
   "test": [
    1772323200000,
    1777593600000
   ],
   "chosen": {
    "v_target": 0.3
   },
   "is_pf": null,
   "is_n": 0,
   "oos_pf": null,
   "oos_n": 0,
   "oos_net_return": 0.0
  },
  {
   "train": [
    1767225600000,
    1777593600000
   ],
   "test": [
    1777593600000,
    1782864000000
   ],
   "chosen": {
    "v_target": 0.3
   },
   "is_pf": null,
   "is_n": 0,
   "oos_pf": null,
   "oos_n": 0,
   "oos_net_return": 0.0
  }
 ],
 "oos_trades": [],
 "is_pf_mean": null,
 "oos_pf": null,
 "oos_n": 0,
 "overfit": false,
 "verdict_line": "walk-forward: 2 windows, OOS trades 0, IS PF None, OOS PF None"
}
```
## ST07
```
{
 "windows": [
  {
   "train": [
    1761955200000,
    1772323200000
   ],
   "test": [
    1772337600000,
    1777593600000
   ],
   "chosen": {
    "rsi_band": [
     30.0,
     45.0
    ],
    "target_r": 1.5
   },
   "is_pf": 0.486969432019724,
   "is_n": 144,
   "oos_pf": 0.25034924042747253,
   "oos_n": 126,
   "oos_net_return": -0.5024749447992093
  },
  {
   "train": [
    1767225600000,
    1777593600000
   ],
   "test": [
    1777608000000,
    1782864000000
   ],
   "chosen": {
    "rsi_band": [
     30.0,
     45.0
    ],
    "target_r": 2.0
   },
   "is_pf": 0.38634730999361633,
   "is_n": 196,
   "oos_pf": 0.4885227695055718,
   "oos_n": 103,
   "oos_net_return": -0.23872299432903732
  }
 ],
 "oos_trades": [
  {
   "entry_i": 173581,
   "entry_price": 1978.77,
   "entry_time": 1772370060000,
   "exit_i": 173600,
   "exit_price": 1974.2489415198045,
   "exit_time": 1772371200000,
   "reason_exit": "stop",
   "stop_price": 1974.2489415198045,
   "symbol": "ETHUSDT",
   "net": -0.005273444862585852
  },
  {
   "entry_i": 173687,
   "entry_price": 0.711,
   "entry_time": 1772376420000,
   "exit_i": 173772,
   "exit_price": 0.7221052243864889,
   "exit_time": 1772381520000,
   "reason_exit": "target",
   "stop_price": 0.7035965170756739,
   "symbol": "ASTERUSDT",
   "net": 0.012576868241813477
  },
  {
   "entry_i": 175996,
   "entry_price": 2010.73,
   "entry_time": 1772514960000,
   "exit_i": 176028,
   "exit_price": 1994.8994687714494,
   "exit_time": 1772516880000,
   "reason_exit": "stop",
   "stop_price": 1994.8994687714494,
   "symbol": "ETHUSDT",
   "net": -0.0108449498603288
  },
  {
   "entry_i": 176034,
   "entry_price": 67966.6,
   "entry_time": 1772517240000,
   "exit_i": 176053,
   "exit_price": 67835.530686937,
   "exit_time": 1772518380000,
   "reason_exit": "stop",
   "stop_price": 67835.530686937,
   "symbol": "BTCUSDT",
   "net": -0.004918167194471468
  },
  {
   "entry_i": 176116,
   "entry_price": 68234.29,
   "entry_time": 1772522160000,
   "exit_i": 176185,
   "exit_price": 67853.59607580413,
   "exit_time": 1772526300000,
   "reason_exit": "stop",
   "stop_price": 67853.59607580413,
   "symbol": "BTCUSDT",
   "net": -0.008558011354213746
  },
  {
   "entry_i": 176143,
   "entry_price": 1996.59,
   "entry_time": 1772523780000,
   "exit_i": 176174,
   "exit_price": 1987.5,
   "exit_time": 1772525640000,
   "reason_exit": "stop",
   "stop_price": 1987.5,
   "symbol": "ETHUSDT",
   "net": -0.007534631369250366
  },
  {
   "entry_i": 178845,
   "entry_price": 0.09711,
   "entry_time": 1772685900000,
   "exit_i": 178897,
   "exit_price": 0.09604281390294564,
   "exit_time": 1772689020000,
   "reason_exit": "stop",
   "stop_price": 0.09604281390294564,
   "symbol": "DOGEUSDT",
   "net": -0.01395204400595873
  },
  {
   "entry_i": 178846,
   "entry_price": 239.01,
   "entry_time": 1772685960000,
   "exit_i": 178875,
   "exit_price": 237.38,
   "exit_time": 1772687700000,
   "reason_exit": "stop",
   "stop_price": 237.38
```
## ST08
```
{
 "windows": [
  {
   "train": [
    1761955200000,
    1772323200000
   ],
   "test": [
    1772357400000,
    1777593600000
   ],
   "chosen": {
    "target_r": 2.0,
    "sessions": [
     "london",
     "new_york"
    ]
   },
   "is_pf": 0.6171455994964307,
   "is_n": 530,
   "oos_pf": 0.4029591066989629,
   "oos_n": 242,
   "oos_net_return": -0.8614681338959088
  },
  {
   "train": [
    1767225600000,
    1777593600000
   ],
   "test": [
    1777627800000,
    1782864000000
   ],
   "chosen": {
    "target_r": 2.0,
    "sessions": [
     "london",
     "new_york"
    ]
   },
   "is_pf": 0.5883409862076016,
   "is_n": 521,
   "oos_pf": 0.39536578674954515,
   "oos_n": 219,
   "oos_net_return": -0.6719059525968849
  }
 ],
 "oos_trades": [
  {
   "entry_i": 11586,
   "entry_price": 628.98,
   "entry_time": 1772382600000,
   "exit_i": 11587,
   "exit_price": 625.439338971083,
   "exit_time": 1772383500000,
   "reason_exit": "stop",
   "session": "new_york",
   "stop_price": 625.439338971083,
   "symbol": "BNBUSDT",
   "net": -0.008607855232594774
  },
  {
   "entry_i": 11652,
   "entry_price": 66281.99,
   "entry_time": 1772442000000,
   "exit_i": 11668,
   "exit_price": 65790.59785065972,
   "exit_time": 1772456400000,
   "reason_exit": "stop",
   "session": "london",
   "stop_price": 65790.59785065972,
   "symbol": "BTCUSDT",
   "net": -0.01038695924222166
  },
  {
   "entry_i": 11653,
   "entry_price": 1956.07,
   "entry_time": 1772442900000,
   "exit_i": 11660,
   "exit_price": 1936.6249390311038,
   "exit_time": 1772449200000,
   "reason_exit": "stop",
   "session": "london",
   "stop_price": 1936.6249390311038,
   "symbol": "ETHUSDT",
   "net": -0.012906610717614009
  },
  {
   "entry_i": 11653,
   "entry_price": 83.8,
   "entry_time": 1772442900000,
   "exit_i": 11672,
   "exit_price": 82.90722267179832,
   "exit_time": 1772460000000,
   "reason_exit": "stop",
   "session": "london",
   "stop_price": 82.90722267179832,
   "symbol": "SOLUSDT",
   "net": -0.013617261008360582
  },
  {
   "entry_i": 11675,
   "entry_price": 628.05,
   "entry_time": 1772462700000,
   "exit_i": 11676,
   "exit_price": 636.5124848168987,
   "exit_time": 1772463600000,
   "reason_exit": "target",
   "session": "new_york",
   "stop_price": 623.8187575915506,
   "symbol": "BNBUSDT",
   "net": 0.010438352644861704
  },
  {
   "entry_i": 11675,
   "entry_price": 66626.05,
   "entry_time": 1772462700000,
   "exit_i": 11676,
   "exit_price": 67644.19874559798,
   "exit_time": 1772463600000,
   "reason_exit": "target",
   "session": "new_york",
   "stop_price": 66116.97562720101,
   "symbol": "BTCUSDT",
   "net": 0.012240258762767242
  },
  {
   "entry_i": 11675,
   "entry_price": 1966.23,
   "entry_time": 1772462700000,
   "exit_i": 11676,
   "exit_price": 2005.8718028881171,
   "exit_time": 1772463600000,
   "reason_exit": "target",
   "session": "new_york",
   "stop_price": 1946.4090985559415,
   "symbol": "ETHUSDT",
   "net": 0.017105425297757604
  },
  {
   "entr
```
## ST09
```
{
 "windows": [
  {
   "train": [
    1761955200000,
    1772323200000
   ],
   "test": [
    1772323200000,
    1777593600000
   ],
   "chosen": {
    "breakout_window": 20,
    "exit_window": 10
   },
   "is_pf": null,
   "is_n": 0,
   "oos_pf": null,
   "oos_n": 0,
   "oos_net_return": 0.0
  },
  {
   "train": [
    1767225600000,
    1777593600000
   ],
   "test": [
    1777593600000,
    1782864000000
   ],
   "chosen": {
    "breakout_window": 20,
    "exit_window": 10
   },
   "is_pf": null,
   "is_n": 0,
   "oos_pf": null,
   "oos_n": 0,
   "oos_net_return": 0.0
  }
 ],
 "oos_trades": [],
 "is_pf_mean": null,
 "oos_pf": null,
 "oos_n": 0,
 "overfit": false,
 "verdict_line": "walk-forward: 2 windows, OOS trades 0, IS PF None, OOS PF None"
}
```
## ST10
```
{
 "windows": [
  {
   "train": [
    1761955200000,
    1772323200000
   ],
   "test": [
    1772334000000,
    1777593600000
   ],
   "chosen": {
    "k": 2.0
   },
   "is_pf": 0.5461230259089086,
   "is_n": 201,
   "oos_pf": 0.3547207638346349,
   "oos_n": 117,
   "oos_net_return": -0.4841262721886064
  },
  {
   "train": [
    1767225600000,
    1777593600000
   ],
   "test": [
    1777604400000,
    1782864000000
   ],
   "chosen": {
    "k": 2.0
   },
   "is_pf": 0.493795500041566,
   "is_n": 199,
   "oos_pf": 0.6937276743961632,
   "oos_n": 95,
   "oos_net_return": -0.13059792429126027
  }
 ],
 "oos_trades": [
  {
   "entry_i": 11856,
   "entry_price": 1.338,
   "entry_time": 1772625600000,
   "exit_i": 11865,
   "exit_price": 1.3711981140911542,
   "exit_time": 1772633700000,
   "reason_exit": "vwap",
   "stop_price": 1.3143071695694137,
   "symbol": "NEARUSDT",
   "net": 0.021741913975089178
  },
  {
   "entry_i": 11869,
   "entry_price": 1.328,
   "entry_time": 1772637300000,
   "exit_i": 11881,
   "exit_price": 1.316,
   "exit_time": 1772648100000,
   "reason_exit": "time",
   "stop_price": 1.3055265128454452,
   "symbol": "NEARUSDT",
   "net": -0.012004583486216358
  },
  {
   "entry_i": 11969,
   "entry_price": 184.4,
   "entry_time": 1772727300000,
   "exit_i": 11981,
   "exit_price": 186.3,
   "exit_time": 1772738100000,
   "reason_exit": "time",
   "stop_price": 181.2731368979305,
   "symbol": "TAOUSDT",
   "net": 0.007277316129926659
  },
  {
   "entry_i": 12086,
   "entry_price": 0.2846,
   "entry_time": 1772832600000,
   "exit_i": 12097,
   "exit_price": 0.2847333333333333,
   "exit_time": 1772842500000,
   "reason_exit": "vwap",
   "stop_price": 0.2841745241121071,
   "symbol": "TRXUSDT",
   "net": -0.0025284163237458968
  },
  {
   "entry_i": 12379,
   "entry_price": 1.224,
   "entry_time": 1773096300000,
   "exit_i": 12385,
   "exit_price": 1.2286666666666668,
   "exit_time": 1773101700000,
   "reason_exit": "vwap",
   "stop_price": 1.2086968564514144,
   "symbol": "NEARUSDT",
   "net": 0.0008057086483563847
  },
  {
   "entry_i": 12441,
   "entry_price": 2014.62,
   "entry_time": 1773152100000,
   "exit_i": 12442,
   "exit_price": 2040.3043117146424,
   "exit_time": 1773153000000,
   "reason_exit": "vwap",
   "stop_price": 1997.2628099282504,
   "symbol": "ETHUSDT",
   "net": 0.00971526461440586
  },
  {
   "entry_i": 12441,
   "entry_price": 8.88,
   "entry_time": 1773152100000,
   "exit_i": 12442,
   "exit_price": 9.029655642946647,
   "exit_time": 1773153000000,
   "reason_exit": "vwap",
   "stop_price": 8.796968490862474,
   "symbol": "LINKUSDT",
   "net": 0.013807122591138699
  },
  {
   "entry_i": 12441,
   "entry_price": 85.2,
   "entry_time": 1773152100000,
   "exit_i": 12442,
   "exit_price": 86.38841531259587,
   "exit_time": 1773153000000,
   "reason_exit": "vwap",
   "stop_price": 84.42036061895384,
   "symbol": "SOLUSDT",
   "net": 0.010911246857729484
  },
  {
   "entry_i": 12441,
   "entry_price": 196.2,
   "
```
