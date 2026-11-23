/// U4 glossary ("Ye kya hai?") and U20 offline Help & FAQ. Bundled in the app (works offline). Each entry: English + Hinglish.
class Term {
  const Term(this.key, this.en, this.hi, this.textEn, this.textHi);
  final String key, en, hi, textEn, textHi;
}

const glossary = <Term>[
  Term('paper', 'Paper trading', 'Paper trading', 'Pretend trades with pretend money, recorded as if real. Nothing is bought or sold.',
      'Nakli paise se nakli trade. Kuch khareeda ya becha nahi jata, sirf likha jata hai.'),
  Term('equity', 'Equity', 'Equity', 'Cash plus the current value of open positions.', 'Cash + khuli positions ki abhi ki qeemat.'),
  Term('drawdown', 'Drawdown', 'Drawdown', 'How far the money fell from its highest point, in percent. -20 % means it is 20 % below its peak.',
      'Sab se oonchi value se kitna neeche gira, percent mein. -20 % matlab peak se 20 % neeche.'),
  Term('sharpe', 'Sharpe ratio', 'Sharpe ratio', 'Return per unit of ups and downs. Higher is better; below 0 means it lost money on average.',
      'Har utaar-chadhaav ke badle kitna munafa. Zyada behtar; 0 se kam matlab ausatan nuksan.'),
  Term('dsr', 'Deflated Sharpe (DSR)', 'Deflated Sharpe (DSR)',
      'The chance that a strategy\'s Sharpe is real skill and not luck, after counting how many strategies were tried. We need 0.95 or more.',
      'Kitne chance hain ke Sharpe asli hunar hai, kismat nahi, jab yeh gina jaye ke kitni strategies try hui. 0.95 ya zyada chahiye.'),
  Term('pbo', 'Probability of backtest overfitting (PBO)', 'Overfitting ka chance (PBO)',
      'How often the best-looking choice in one half of the data is below average in the other half. 0.20 or less is wanted.',
      'Data ke ek hisse mein jo sab se acha lage, woh doosre hisse mein kitni baar ausat se neeche nikla. 0.20 ya kam chahiye.'),
  Term('walkforward', 'Walk-forward folds', 'Walk-forward folds', 'The history is cut into back-to-back pieces; each piece is judged on its own.',
      'Purane data ko lagatar tukdon mein kaata jata hai; har tukde ko alag se jaancha jata hai.'),
  Term('feedrag', 'Fee drag', 'Fee drag', 'The part of the gross result eaten by fees and slippage. Above 100 % means costs turned a gain into a loss.',
      'Gross nateeje ka woh hissa jo fees aur slippage kha gaye. 100 % se zyada matlab costs ne munafa ko nuksan bana diya.'),
  Term('lockbox', 'Lockbox', 'Lockbox', 'Data kept sealed while a strategy is built, opened once at the end to test it honestly.',
      'Woh data jo strategy banate waqt band rakha jata hai, aakhir mein sirf ek baar khol kar imaandari se test hota hai.'),
  Term('prereg', 'Pre-registration', 'Pehle se likhna (pre-registration)',
      'Writing the rules and the pass test down BEFORE looking at results, so nothing can be adjusted afterwards.',
      'Nateeje dekhne se PEHLE rules aur pass ki shart likh dena, taake baad mein kuch badla na ja sake.'),
  Term('forwardtest', 'Forward test', 'Forward test', 'Running a frozen strategy on new days as they happen, with paper money. S-A-vt decides on 2027-02-15.',
      'Jami hui strategy ko naye dinon par paper paise se chalana. S-A-vt ka faisla 2027-02-15 ko.'),
  Term('regime', 'Market weather', 'Market ka mausam', 'A simple label for BTC\'s daily trend: uptrend, downtrend, sideways or stormy (very jumpy).',
      'BTC ke rozana trend ka seedha label: upar, neeche, side mein ya toofani (bahut jhatke).'),
  Term('cusum', 'Decay monitor (CUSUM)', 'Decay monitor (CUSUM)', 'Adds up how much worse each paper trade is than the backtest promised; too much = alarm.',
      'Har paper trade backtest se kitna bura raha, woh jodta hai; had se zyada = alarm.'),
  Term('breaker', 'Circuit breaker', 'Circuit breaker', 'An automatic brake for LAB wallets: stop new entries after a bad day, smaller sizes after a big fall.',
      'LAB wallets ka khud-ba-khud brake: bura din = nayi entry band, bada girna = chhota size.'),
  Term('readiness', 'Readiness scorecard', 'Readiness scorecard', 'A checklist (forward days, trades, drawdown, DSR, PBO). READY never switches on real money.',
      'Ek checklist (forward din, trades, drawdown, DSR, PBO). READY kabhi asli paisa chalu nahi karta.'),
  Term('lab', 'LAB wallets', 'LAB wallets', 'Five research wallets that group old strategies by past results. Research only.',
      'Paanch research wallets jo purani strategies ko purane nateejon se group karte hain. Sirf research.'),
  Term('survivorship', 'Survivorship bias', 'Survivorship bias', 'Testing only coins that still exist makes history look better than it was.',
      'Sirf aaj zinda coins par test karne se purana waqt asal se behtar dikhta hai.'),
  Term('r', 'R (risk unit)', 'R (risk unit)', '1 R = the amount a trade risks if its stop is hit. +2 R = won twice the risk.',
      '1 R = stop lagne par jitna nuksan. +2 R = risk ka do guna jeeta.'),
];

Term? termFor(String key) {
  for (final t in glossary) {
    if (t.key == key) return t;
  }
  return null;
}

class Faq {
  const Faq(this.qEn, this.qHi, this.aEn, this.aHi);
  final String qEn, qHi, aEn, aHi;
}

const faqs = <Faq>[
  Faq('Is real money used?', 'Kya asli paisa lagta hai?', 'No. SINDHU is paper trading only. The app cannot place orders.',
      'Nahi. SINDHU sirf paper trading hai. App koi order nahi de sakti.'),
  Faq('Why is the MAIN wallet not trading?', 'MAIN wallet trade kyun nahi kar raha?',
      'MAIN only trades when its gates allow it (for example BTC above its 200-day average). Home shows the reason in plain words.',
      'MAIN tab hi trade karta hai jab uske gates ijazat dein (jaise BTC 200-din average se upar). Home par wajah likhi hoti hai.'),
  Faq('What happens on 2027-02-15?', '2027-02-15 ko kya hoga?', 'The S-A-vt forward test reaches its decision date. The result is reviewed; nothing switches automatically.',
      'S-A-vt forward test ki faisle ki tareekh. Nateeja dekha jayega; kuch khud-ba-khud chalu nahi hota.'),
  Faq('Why did S43 and S44 fail?', 'S43 aur S44 fail kyun hui?', 'They did not beat BTC buy-and-hold on Sharpe and failed the luck (DSR) and overfitting (PBO) tests that were written down before the run.',
      'Woh Sharpe mein BTC buy-and-hold ko nahi hara sakin aur pehle se likhe kismat (DSR) aur overfitting (PBO) tests mein fail hui.'),
  Faq('The app says offline. Is that a problem?', 'App offline keh rahi hai. Masla hai?', 'No. You see the last saved data. Pull down to refresh when the internet is back.',
      'Nahi. Aakhri save data dikhta hai. Internet aane par neeche kheench kar taaza karein.'),
  Faq('The server is waking up. Why?', 'Server jaag raha hai. Kyun?', 'The free server sleeps when idle and needs up to 90 seconds to start.',
      'Free server khaali hone par so jata hai, jaagne mein 90 second tak lagte hain.'),
  Faq('How do I lock the app?', 'App ko lock kaise karein?', 'More > Settings > Security: set a 6-digit PIN and, if you like, fingerprint.',
      'Aur > Settings > Security: 6-digit PIN rakhein, chahein to fingerprint bhi.'),
  Faq('How do quiet hours work?', 'Quiet hours kaise kaam karte hain?', 'Alerts from the research monitors wait during quiet hours (PKT) and arrive together afterwards.',
      'Quiet hours (PKT) mein research monitors ki alerts ruk jati hain aur baad mein ikathi aati hain.'),
  Faq('Can I share a summary?', 'Kya summary share kar sakta hoon?', 'Yes: More > Summary > PDF or CSV export. The demo app can never export.',
      'Haan: Aur > Summary > PDF ya CSV export. Demo app kabhi export nahi kar sakti.'),
];
