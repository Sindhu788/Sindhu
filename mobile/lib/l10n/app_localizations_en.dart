// ignore: unused_import
import 'package:intl/intl.dart' as intl;
import 'app_localizations.dart';

// ignore_for_file: type=lint

/// The translations for English (`en`).
class LEn extends L {
  LEn([String locale = 'en']) : super(locale);

  @override
  String get appName => 'SINDHU';

  @override
  String get tagline => 'Paper-trading research. Read only.';

  @override
  String get paperOnly => 'Paper only: no real money, no orders.';

  @override
  String get navHome => 'Home';

  @override
  String get navWallets => 'Wallets';

  @override
  String get navResults => 'Results';

  @override
  String get navLab => 'Lab';

  @override
  String get navMore => 'More';

  @override
  String get waking => 'Waking the server...';

  @override
  String get wakingHelp =>
      'The free server sleeps when nobody uses it. This can take up to 90 seconds.';

  @override
  String wakingProgress(int seconds, int max) {
    return '$seconds of $max seconds';
  }

  @override
  String get retry => 'Try again';

  @override
  String get refresh => 'Refresh';

  @override
  String lastUpdated(String time) {
    return 'Last updated $time';
  }

  @override
  String get offlineBanner => 'Offline: showing saved data';

  @override
  String get staleBanner => 'Saved data, may be old';

  @override
  String get errNetwork =>
      'Server not reachable. Check the internet and try again.';

  @override
  String get errServer => 'The server had a problem. Try again in a minute.';

  @override
  String get errAuth => 'This phone is no longer paired. Pair it again.';

  @override
  String get errRate => 'Too many requests. Wait a moment.';

  @override
  String get errLocked =>
      'Too many wrong tries from this network. Wait 15 minutes.';

  @override
  String get errUnknown => 'Something went wrong. Try again.';

  @override
  String get empty => 'Nothing here yet.';

  @override
  String get warming =>
      'Preparing this screen on the server. It refreshes by itself.';

  @override
  String get pairTitle => 'Pair this phone';

  @override
  String get pairHelp =>
      'On the web dashboard open Settings > Mobile app, press \"Pair mobile app\" and type the 6-digit code here. It works once, for 5 minutes.';

  @override
  String get pairDeviceName => 'Phone name';

  @override
  String get pairButton => 'Pair';

  @override
  String get pairWrong =>
      'Code is wrong, used or expired. Make a new one on the web.';

  @override
  String get pairLocked =>
      'Too many wrong codes. Wait 15 minutes, then make a new code.';

  @override
  String get pairSuccess => 'Paired';

  @override
  String get homeTitle => 'SINDHU brain';

  @override
  String get homeState => 'System state';

  @override
  String get homeRegime => 'Market gate';

  @override
  String get homeIdle => 'Why no trades';

  @override
  String get homeEquity => 'MAIN equity';

  @override
  String get homeOpen => 'Open positions';

  @override
  String get homeDayPnl => 'Today P&L';

  @override
  String get homeLastScan => 'Last scan';

  @override
  String get homeAlerts => 'Open alerts';

  @override
  String get homeStrategies => 'Strategies';

  @override
  String homeStrategiesValue(int active, int shadow, int paused) {
    return '$active active · $shadow shadow · $paused paused';
  }

  @override
  String get homeFeed => 'Latest events';

  @override
  String get engineRunning => 'Engine running';

  @override
  String get engineStopped => 'Engine stopped';

  @override
  String get walletsTitle => 'Wallets';

  @override
  String get walletMain => 'MAIN (trusted rules)';

  @override
  String get walletLab => 'LAB (experiments)';

  @override
  String get walletCash => 'Cash';

  @override
  String get walletEquity => 'Equity';

  @override
  String get walletPnl => 'P&L';

  @override
  String walletOpenClosed(int open, int closed) {
    return '$open open · $closed closed';
  }

  @override
  String walletEpoch(int epoch) {
    return 'Epoch $epoch';
  }

  @override
  String get walletEquityCurve => 'Equity curve';

  @override
  String get walletStats => 'Stats';

  @override
  String get walletWinPct => 'Win %';

  @override
  String get walletPf => 'Profit factor';

  @override
  String get walletMaxDd => 'Max drawdown';

  @override
  String get walletNetPnl => 'Net P&L';

  @override
  String get walletOpenPositions => 'Open positions';

  @override
  String get walletHistory => 'Closed history';

  @override
  String get walletWhyNot => 'Why signals were not taken';

  @override
  String get journalTitle => 'Journal';

  @override
  String get journalAll => 'All';

  @override
  String get journalEvent => 'Event';

  @override
  String get journalWallet => 'Wallet';

  @override
  String get journalDate => 'Date';

  @override
  String get journalClear => 'Clear';

  @override
  String get journalWindow => 'Latest 500 events';

  @override
  String get posEntry => 'Entry';

  @override
  String get posExit => 'Exit';

  @override
  String get posStop => 'Stop';

  @override
  String get posTarget => 'Target';

  @override
  String get posReason => 'Reason';

  @override
  String get posGates => 'Gates';

  @override
  String get posStatus => 'Status';

  @override
  String get posSide => 'Side';

  @override
  String get posTime => 'Time (UTC)';

  @override
  String get resultsTitle => 'Results';

  @override
  String get resultsWhyCash => 'Why MAIN stays in cash';

  @override
  String get resultsVerdicts => 'Verdicts';

  @override
  String get resultsGroups => 'Strategy groups';

  @override
  String get resultsBest => 'Best';

  @override
  String get resultsWorst => 'Worst';

  @override
  String get resultsNames => 'Name ↔ Code';

  @override
  String resultsCount(int count) {
    return '$count strategies';
  }

  @override
  String get resultsLockbox => 'Lockbox tries';

  @override
  String get resultsEligible => 'MAIN eligible';

  @override
  String source(String name) {
    return 'Source: $name';
  }

  @override
  String get groupActive => 'Active';

  @override
  String get groupShadow => 'Shadow (watched, no money)';

  @override
  String get groupInactive => 'Off';

  @override
  String get groupPaused => 'Paused';

  @override
  String get labTitle => 'Portfolio Lab';

  @override
  String get labSub =>
      'S-A-vt shadow tracker vs BTC buy-and-hold (record only)';

  @override
  String get labDays => 'Days recorded';

  @override
  String get labInMarket => 'In market';

  @override
  String get labDecision => 'Decision date';

  @override
  String labCountdown(int days) {
    return '$days days left';
  }

  @override
  String get labEquity => 'Equity: \$1,000 accounts';

  @override
  String get labDrawdown => 'Drawdown %';

  @override
  String get labBackfilled => 'Backfilled days';

  @override
  String get labCaveatTitle => 'Honest note';

  @override
  String get labCaveat =>
      'S-A-vt is mostly in cash while BTC is below its 200-day average. This test checks that the machine records correctly every day; it does not prove an edge yet. Judge only on the decision date, no tuning before.';

  @override
  String get labRobust => 'P13 validation';

  @override
  String get labAccount => 'Account';

  @override
  String get labNone => 'none';

  @override
  String get schoolTitle => 'School';

  @override
  String get schoolUnits => 'Units';

  @override
  String get schoolToday => 'Today\'s lesson';

  @override
  String get schoolTrades => 'Trades';

  @override
  String get schoolWin => 'Win %';

  @override
  String get schoolPf => 'Profit factor';

  @override
  String get schoolExp => 'Expectancy (R)';

  @override
  String get schoolRandom => 'Better than random entries';

  @override
  String get schoolPrice => 'Price (closed candles)';

  @override
  String get healthTitle => 'System health';

  @override
  String get healthHeartbeat => 'Heartbeat';

  @override
  String get healthTracker => 'Last tracker record';

  @override
  String get healthBackup => 'Last backup';

  @override
  String get healthFresh => 'Fresh data (last candle)';

  @override
  String get healthCommit => 'Server version';

  @override
  String get healthCron => 'Keep-awake cron';

  @override
  String get healthChecks => 'Checks';

  @override
  String get healthOk => 'OK';

  @override
  String get healthProblem => 'Problem';

  @override
  String get alertsTitle => 'Alerts';

  @override
  String get alertsOpen => 'Open';

  @override
  String get alertsResolved => 'Fixed';

  @override
  String get alertsNone => 'No alerts. All quiet.';

  @override
  String get journalMenu => 'Journal';

  @override
  String get settingsTitle => 'Settings';

  @override
  String get settingsLanguage => 'Language';

  @override
  String get settingsLangEn => 'English';

  @override
  String get settingsLangHi => 'Hinglish';

  @override
  String get settingsTheme => 'Theme';

  @override
  String get settingsThemeDark => 'Dark';

  @override
  String get settingsThemeLight => 'Light';

  @override
  String get settingsThemeSystem => 'Auto';

  @override
  String get settingsDevice => 'This phone';

  @override
  String get settingsPairedSince => 'Paired since';

  @override
  String get settingsUnpair => 'Unpair this phone';

  @override
  String get settingsUnpairConfirm =>
      'Unpair? You will need a new code from the web to pair again.';

  @override
  String get settingsPrivacy => 'Privacy policy';

  @override
  String get settingsVersion => 'App version';

  @override
  String get settingsCommit => 'Server version';

  @override
  String get settingsCopyDiag => 'Copy diagnostics';

  @override
  String get settingsCopied => 'Copied (no secrets inside)';

  @override
  String get settingsSecure => 'Block screenshots';

  @override
  String get settingsSecureHelp =>
      'Hides the app in screenshots and the recent-apps view.';

  @override
  String get cancel => 'Cancel';

  @override
  String get aboutTitle => 'About';

  @override
  String get aboutBody =>
      'SINDHU is a private research app. It shows paper-trading (simulated) results from the owner\'s own server. It cannot trade, holds no money and gives no financial advice.';

  @override
  String get aboutPublisher => 'SINDHU Intelligent Systems';

  @override
  String get aboutLicenses => 'Open-source licenses';

  @override
  String get moreTitle => 'More';

  @override
  String get chartRange7d => '7D';

  @override
  String get chartRange1m => '1M';

  @override
  String get chartRange3m => '3M';

  @override
  String get chartRangeAll => 'ALL';

  @override
  String chartSummary(
      String name, int count, String last, String min, String max) {
    return '$name: $count points, latest $last, lowest $min, highest $max';
  }

  @override
  String get demo => 'DEMO DATA (synthetic)';

  @override
  String get errForbidden => 'Not allowed. Nothing was changed.';

  @override
  String get labwEntry => '5 LAB research wallets';

  @override
  String get labwEntrySub =>
      'Strategies grouped by past backtest results (paper, research only)';

  @override
  String get labwTitle => 'LAB wallets';

  @override
  String get labwDisclaimer =>
      'Research only. These groups describe past backtests; they are not evidence of future edge. Most tested strategies failed robustness checks.';

  @override
  String get labwActive => 'Active';

  @override
  String get labwPaused => 'Paused';

  @override
  String get labwEmpty => 'Empty';

  @override
  String get labwNoEligible => 'No eligible strategy';

  @override
  String labwMembers(int n) {
    return '$n strategies';
  }

  @override
  String get labwEquity => 'Paper equity';

  @override
  String get labwPnl => 'P&L';

  @override
  String get labwOpen => 'Open positions';

  @override
  String get labwOverlap => 'Strategies in more than one wallet';

  @override
  String get labwIneligible => 'Not eligible (under 50 backtest trades)';

  @override
  String get labwSnapshot => 'Frozen snapshot';

  @override
  String get labwMembersTitle => 'Members';

  @override
  String get labwEquityTitle => 'Paper equity curve';

  @override
  String get labwEquityWaiting =>
      'The curve starts after the first hourly points are recorded.';

  @override
  String labwWin(String v) {
    return 'Backtest win $v';
  }

  @override
  String labwTrades(int n) {
    return '$n backtest trades';
  }

  @override
  String labwNet(String v) {
    return 'Net $v R';
  }

  @override
  String labwPaper(int n, String pnl) {
    return 'Paper: $n trades, $pnl';
  }

  @override
  String get labwSignalLive => 'Live signal from the research engine';

  @override
  String get labwSignalPaused =>
      'Paused in the research engine (no new signals now)';

  @override
  String get labwSignalNone => 'Backtest only: no live signal source';

  @override
  String get labwPause => 'Pause new entries';

  @override
  String get labwResume => 'Resume';

  @override
  String labwPauseTitle(String id) {
    return 'Pause $id?';
  }

  @override
  String labwResumeTitle(String id) {
    return 'Resume $id?';
  }

  @override
  String get labwPauseBody =>
      'This wallet will not open new paper positions. Open positions still close normally. MAIN and its forward test are not touched.';

  @override
  String get labwResumeBody =>
      'This wallet will mirror new research signals again. Paper only.';

  @override
  String labwPausedOk(String id) {
    return '$id paused.';
  }

  @override
  String labwResumedOk(String id) {
    return '$id running again.';
  }

  @override
  String get labwTradesTitle => 'Closed paper trades';

  @override
  String get labwNoTrades => 'No closed paper trades yet.';

  @override
  String get labwLoadMore => 'Load more';

  @override
  String controlFailed(String why) {
    return 'Not done: $why';
  }

  @override
  String get lockTitle => 'Enter your PIN';

  @override
  String get lockSubtitle => 'SINDHU is locked';

  @override
  String lockDigits(int n, int total) {
    return '$n of $total digits entered';
  }

  @override
  String get lockBackspace => 'Delete last digit';

  @override
  String lockLockedOut(String time) {
    return 'Too many wrong PINs. Try again in $time.';
  }

  @override
  String get lockUseBiometric => 'Use fingerprint';

  @override
  String get lockBiometricReason => 'Unlock SINDHU';

  @override
  String lockWrong(int left) {
    return 'Wrong PIN. $left tries left before a pause.';
  }

  @override
  String get lockSetTitle => 'Choose a 6-digit PIN';

  @override
  String get lockConfirmTitle => 'Type the PIN again';

  @override
  String get lockSetHelp =>
      'The PIN stays on this phone only (stored as a hash). Do not use your bank PIN.';

  @override
  String get lockMismatch => 'The two PINs were different. Start again.';

  @override
  String get lockNeedPin => 'Set an app PIN first (Settings).';

  @override
  String get lockConfirmOwner => 'Confirm it is you';

  @override
  String get lockConfirmOwnerHelp =>
      'Owner actions always need a fresh PIN or fingerprint.';

  @override
  String get lockPinChanged => 'PIN changed.';

  @override
  String get lockSettingsTitle => 'App lock';

  @override
  String get lockSettingsHelp =>
      'Locks when the app starts and after 60 seconds in the background. Works offline.';

  @override
  String get lockChangePin => 'Change PIN';

  @override
  String get lockBiometric => 'Fingerprint unlock';

  @override
  String get lockBiometricHelp => 'Optional. The PIN always works too.';

  @override
  String get lockBiometricMissing => 'No fingerprint is set up on this phone.';

  @override
  String get lockNow => 'Lock now';

  @override
  String get lockAuto => 'Auto-lock';

  @override
  String lockAutoValue(int s) {
    return 'after $s s in background';
  }

  @override
  String get updateTitle => 'Updates';

  @override
  String get updateThis => 'This app';

  @override
  String get updateLatest => 'Latest';

  @override
  String get updateChecked => 'Last checked';

  @override
  String get updateNone => 'You have the latest version.';

  @override
  String updateAvailable(String latest, String current) {
    return 'Update available: $latest (you have $current). See INSTALL_ON_PHONE.';
  }

  @override
  String get updateDismiss => 'Hide';

  @override
  String get updateCheckNow => 'Check for updates';

  @override
  String get updateNeededTitle => 'Update needed';

  @override
  String updateNeededBody(String current, String min, String latest) {
    return 'This app ($current) is older than the oldest supported version ($min). Install version $latest from the release folder.';
  }

  @override
  String get pushTitle => 'Push notifications';

  @override
  String get pushOff =>
      'Off. Needs the owner Firebase setup first (OWNER_TODO). Telegram alerts keep working.';

  @override
  String get pushOn => 'On: health alerts and the daily 08:00 PKT All OK.';
}

/// The translations for English, as used in India (`en_IN`).
class LEnIn extends LEn {
  LEnIn() : super('en_IN');

  @override
  String get appName => 'SINDHU';

  @override
  String get tagline => 'Paper trading research. Sirf dekhne ke liye.';

  @override
  String get paperOnly => 'Sirf paper: asli paisa nahi, koi order nahi.';

  @override
  String get navHome => 'Home';

  @override
  String get navWallets => 'Wallets';

  @override
  String get navResults => 'Nateeje';

  @override
  String get navLab => 'Lab';

  @override
  String get navMore => 'Aur';

  @override
  String get waking => 'Server jaag raha hai...';

  @override
  String get wakingHelp =>
      'Free server khaali hone par so jata hai. 90 second tak lag sakte hain.';

  @override
  String wakingProgress(int seconds, int max) {
    return '$seconds / $max second';
  }

  @override
  String get retry => 'Dobara koshish';

  @override
  String get refresh => 'Taaza karo';

  @override
  String lastUpdated(String time) {
    return 'Aakhri update $time';
  }

  @override
  String get offlineBanner => 'Offline: save kiya hua data dikh raha hai';

  @override
  String get staleBanner => 'Save kiya hua data, purana ho sakta hai';

  @override
  String get errNetwork =>
      'Server tak nahi pahunch paye. Internet check karke dobara koshish karo.';

  @override
  String get errServer =>
      'Server mein masla hai. Ek minute baad dobara koshish karo.';

  @override
  String get errAuth => 'Ye phone ab juda hua nahi. Dobara jodo.';

  @override
  String get errRate => 'Bahut zyada requests. Thoda ruko.';

  @override
  String get errLocked =>
      'Is network se bahut galat koshishein. 15 minute ruko.';

  @override
  String get errUnknown => 'Kuch gadbad hui. Dobara koshish karo.';

  @override
  String get empty => 'Abhi yahan kuch nahi.';

  @override
  String get warming =>
      'Server ye screen tayyar kar raha hai. Khud taaza ho jayegi.';

  @override
  String get pairTitle => 'Is phone ko jodo';

  @override
  String get pairHelp =>
      'Web dashboard par Settings > Mobile app kholo, \"Pair mobile app\" dabao aur 6 number ka code yahan likho. Code 5 minute tak, sirf ek baar chalta hai.';

  @override
  String get pairDeviceName => 'Phone ka naam';

  @override
  String get pairButton => 'Jodo';

  @override
  String get pairWrong =>
      'Code galat, istemal shuda ya purana hai. Web par naya code banao.';

  @override
  String get pairLocked =>
      'Bahut galat codes. 15 minute ruko, phir naya code banao.';

  @override
  String get pairSuccess => 'Jud gaya';

  @override
  String get homeTitle => 'SINDHU ka dimaagh';

  @override
  String get homeState => 'System ki halat';

  @override
  String get homeRegime => 'Market gate';

  @override
  String get homeIdle => 'Trade kyun nahi';

  @override
  String get homeEquity => 'MAIN equity';

  @override
  String get homeOpen => 'Khule trades';

  @override
  String get homeDayPnl => 'Aaj ka P&L';

  @override
  String get homeLastScan => 'Aakhri scan';

  @override
  String get homeAlerts => 'Khule alerts';

  @override
  String get homeStrategies => 'Strategies';

  @override
  String homeStrategiesValue(int active, int shadow, int paused) {
    return '$active chalu · $shadow shadow · $paused ruki';
  }

  @override
  String get homeFeed => 'Taaza waqiat';

  @override
  String get engineRunning => 'Engine chal raha hai';

  @override
  String get engineStopped => 'Engine band hai';

  @override
  String get walletsTitle => 'Wallets';

  @override
  String get walletMain => 'MAIN (bharosemand rules)';

  @override
  String get walletLab => 'LAB (tajurbe)';

  @override
  String get walletCash => 'Cash';

  @override
  String get walletEquity => 'Equity';

  @override
  String get walletPnl => 'P&L';

  @override
  String walletOpenClosed(int open, int closed) {
    return '$open khule · $closed band';
  }

  @override
  String walletEpoch(int epoch) {
    return 'Epoch $epoch';
  }

  @override
  String get walletEquityCurve => 'Equity ka graph';

  @override
  String get walletStats => 'Hisaab';

  @override
  String get walletWinPct => 'Jeet %';

  @override
  String get walletPf => 'Profit factor';

  @override
  String get walletMaxDd => 'Sabse badi girawat';

  @override
  String get walletNetPnl => 'Kul P&L';

  @override
  String get walletOpenPositions => 'Khule trades';

  @override
  String get walletHistory => 'Band trades';

  @override
  String get walletWhyNot => 'Signals kyun nahi liye';

  @override
  String get journalTitle => 'Journal';

  @override
  String get journalAll => 'Sab';

  @override
  String get journalEvent => 'Waqiya';

  @override
  String get journalWallet => 'Wallet';

  @override
  String get journalDate => 'Tareekh';

  @override
  String get journalClear => 'Saaf karo';

  @override
  String get journalWindow => 'Aakhri 500 waqiat';

  @override
  String get posEntry => 'Entry';

  @override
  String get posExit => 'Exit';

  @override
  String get posStop => 'Stop';

  @override
  String get posTarget => 'Target';

  @override
  String get posReason => 'Wajah';

  @override
  String get posGates => 'Gates';

  @override
  String get posStatus => 'Halat';

  @override
  String get posSide => 'Taraf';

  @override
  String get posTime => 'Waqt (UTC)';

  @override
  String get resultsTitle => 'Nateeje';

  @override
  String get resultsWhyCash => 'MAIN cash mein kyun hai';

  @override
  String get resultsVerdicts => 'Faisle';

  @override
  String get resultsGroups => 'Strategy groups';

  @override
  String get resultsBest => 'Sabse acchi';

  @override
  String get resultsWorst => 'Sabse buri';

  @override
  String get resultsNames => 'Naam ↔ Code';

  @override
  String resultsCount(int count) {
    return '$count strategies';
  }

  @override
  String get resultsLockbox => 'Lockbox koshishein';

  @override
  String get resultsEligible => 'MAIN ke laayak';

  @override
  String source(String name) {
    return 'Source: $name';
  }

  @override
  String get groupActive => 'Chalu';

  @override
  String get groupShadow => 'Shadow (sirf dekhna, paisa nahi)';

  @override
  String get groupInactive => 'Band';

  @override
  String get groupPaused => 'Ruki hui';

  @override
  String get labTitle => 'Portfolio Lab';

  @override
  String get labSub =>
      'S-A-vt shadow tracker bamuqabla BTC buy-and-hold (sirf record)';

  @override
  String get labDays => 'Record ke din';

  @override
  String get labInMarket => 'Market mein';

  @override
  String get labDecision => 'Faisle ki tareekh';

  @override
  String labCountdown(int days) {
    return '$days din baaki';
  }

  @override
  String get labEquity => 'Equity: \$1,000 wale accounts';

  @override
  String get labDrawdown => 'Girawat %';

  @override
  String get labBackfilled => 'Baad mein bhare gaye din';

  @override
  String get labCaveatTitle => 'Sachi baat';

  @override
  String get labCaveat =>
      'Jab tak BTC apni 200 din ki average se neeche hai, S-A-vt zyada tar cash mein rehti hai. Ye test check karta hai ke machine roz sahi record kare; ye abhi edge prove nahi karta. Faisla sirf faisle ki tareekh par, us se pehle koi tuning nahi.';

  @override
  String get labRobust => 'P13 jaanch';

  @override
  String get labAccount => 'Account';

  @override
  String get labNone => 'koi nahi';

  @override
  String get schoolTitle => 'School';

  @override
  String get schoolUnits => 'Units';

  @override
  String get schoolToday => 'Aaj ka sabaq';

  @override
  String get schoolTrades => 'Trades';

  @override
  String get schoolWin => 'Jeet %';

  @override
  String get schoolPf => 'Profit factor';

  @override
  String get schoolExp => 'Expectancy (R)';

  @override
  String get schoolRandom => 'Random entries se behtar';

  @override
  String get schoolPrice => 'Keemat (band candles)';

  @override
  String get healthTitle => 'System ki sehat';

  @override
  String get healthHeartbeat => 'Heartbeat';

  @override
  String get healthTracker => 'Tracker ka aakhri record';

  @override
  String get healthBackup => 'Aakhri backup';

  @override
  String get healthFresh => 'Fresh data (aakhri candle)';

  @override
  String get healthCommit => 'Server version';

  @override
  String get healthCron => 'Jagane wala cron';

  @override
  String get healthChecks => 'Jaanch';

  @override
  String get healthOk => 'Theek';

  @override
  String get healthProblem => 'Masla';

  @override
  String get alertsTitle => 'Alerts';

  @override
  String get alertsOpen => 'Khule';

  @override
  String get alertsResolved => 'Theek ho gaye';

  @override
  String get alertsNone => 'Koi alert nahi. Sab sukoon.';

  @override
  String get journalMenu => 'Journal';

  @override
  String get settingsTitle => 'Settings';

  @override
  String get settingsLanguage => 'Zabaan';

  @override
  String get settingsLangEn => 'English';

  @override
  String get settingsLangHi => 'Hinglish';

  @override
  String get settingsTheme => 'Theme';

  @override
  String get settingsThemeDark => 'Dark';

  @override
  String get settingsThemeLight => 'Light';

  @override
  String get settingsThemeSystem => 'Auto';

  @override
  String get settingsDevice => 'Ye phone';

  @override
  String get settingsPairedSince => 'Kab se juda';

  @override
  String get settingsUnpair => 'Is phone ko hatao';

  @override
  String get settingsUnpairConfirm =>
      'Hatana hai? Dobara jodne ke liye web se naya code chahiye.';

  @override
  String get settingsPrivacy => 'Privacy policy';

  @override
  String get settingsVersion => 'App version';

  @override
  String get settingsCommit => 'Server version';

  @override
  String get settingsCopyDiag => 'Diagnostics copy karo';

  @override
  String get settingsCopied => 'Copy ho gaya (koi secret nahi)';

  @override
  String get settingsSecure => 'Screenshot band karo';

  @override
  String get settingsSecureHelp =>
      'Screenshot aur recent apps mein app chhup jati hai.';

  @override
  String get cancel => 'Rehne do';

  @override
  String get aboutTitle => 'Baare mein';

  @override
  String get aboutBody =>
      'SINDHU ek private research app hai. Ye owner ke apne server se paper trading (nakli) nateeje dikhati hai. Ye trade nahi kar sakti, paisa nahi rakhti aur koi financial mashwara nahi deti.';

  @override
  String get aboutPublisher => 'SINDHU Intelligent Systems';

  @override
  String get aboutLicenses => 'Open-source licenses';

  @override
  String get moreTitle => 'Aur';

  @override
  String get chartRange7d => '7D';

  @override
  String get chartRange1m => '1M';

  @override
  String get chartRange3m => '3M';

  @override
  String get chartRangeAll => 'SAB';

  @override
  String chartSummary(
      String name, int count, String last, String min, String max) {
    return '$name: $count points, aakhri $last, kam se kam $min, zyada se zyada $max';
  }

  @override
  String get demo => 'DEMO DATA (nakli)';

  @override
  String get errForbidden => 'Ijazat nahi. Kuch nahi badla.';

  @override
  String get labwEntry => '5 LAB research wallets';

  @override
  String get labwEntrySub =>
      'Strategies purane backtest results ke hisaab se groups mein (paper, sirf research)';

  @override
  String get labwTitle => 'LAB wallets';

  @override
  String get labwDisclaimer =>
      'Sirf research. Yeh groups purane backtests batate hain; yeh future edge ka saboot nahi. Zyada tar test ki gayi strategies robustness checks mein fail hui.';

  @override
  String get labwActive => 'Chalu';

  @override
  String get labwPaused => 'Ruka hua';

  @override
  String get labwEmpty => 'Khali';

  @override
  String get labwNoEligible => 'Koi eligible strategy nahi';

  @override
  String labwMembers(int n) {
    return '$n strategies';
  }

  @override
  String get labwEquity => 'Paper equity';

  @override
  String get labwPnl => 'Nafa/nuqsan';

  @override
  String get labwOpen => 'Khuli positions';

  @override
  String get labwOverlap => 'Ek se zyada wallet mein strategies';

  @override
  String get labwIneligible => 'Eligible nahi (50 se kam backtest trades)';

  @override
  String get labwSnapshot => 'Frozen snapshot';

  @override
  String get labwMembersTitle => 'Members';

  @override
  String get labwEquityTitle => 'Paper equity curve';

  @override
  String get labwEquityWaiting =>
      'Pehle hourly points record hone ke baad curve dikhega.';

  @override
  String labwWin(String v) {
    return 'Backtest jeet $v';
  }

  @override
  String labwTrades(int n) {
    return '$n backtest trades';
  }

  @override
  String labwNet(String v) {
    return 'Net $v R';
  }

  @override
  String labwPaper(int n, String pnl) {
    return 'Paper: $n trades, $pnl';
  }

  @override
  String get labwSignalLive => 'Research engine se live signal';

  @override
  String get labwSignalPaused =>
      'Research engine mein ruka hua (abhi naye signal nahi)';

  @override
  String get labwSignalNone => 'Sirf backtest: koi live signal source nahi';

  @override
  String get labwPause => 'Nayi entries roko';

  @override
  String get labwResume => 'Dobara chalao';

  @override
  String labwPauseTitle(String id) {
    return '$id rokna hai?';
  }

  @override
  String labwResumeTitle(String id) {
    return '$id dobara chalana hai?';
  }

  @override
  String get labwPauseBody =>
      'Yeh wallet nayi paper positions nahi kholega. Khuli positions normal tareeqe se band hongi. MAIN aur uska forward test bilkul nahi chhuye jayenge.';

  @override
  String get labwResumeBody =>
      'Yeh wallet phir se naye research signals copy karega. Sirf paper.';

  @override
  String labwPausedOk(String id) {
    return '$id ruk gaya.';
  }

  @override
  String labwResumedOk(String id) {
    return '$id phir chal raha hai.';
  }

  @override
  String get labwTradesTitle => 'Band paper trades';

  @override
  String get labwNoTrades => 'Abhi koi band paper trade nahi.';

  @override
  String get labwLoadMore => 'Aur dikhao';

  @override
  String controlFailed(String why) {
    return 'Nahi hua: $why';
  }

  @override
  String get lockTitle => 'Apna PIN daalo';

  @override
  String get lockSubtitle => 'SINDHU locked hai';

  @override
  String lockDigits(int n, int total) {
    return '$total mein se $n digits daale';
  }

  @override
  String get lockBackspace => 'Aakhri digit mitao';

  @override
  String lockLockedOut(String time) {
    return 'Bohat galat PIN. $time baad dobara try karo.';
  }

  @override
  String get lockUseBiometric => 'Fingerprint use karo';

  @override
  String get lockBiometricReason => 'SINDHU kholo';

  @override
  String lockWrong(int left) {
    return 'Galat PIN. Rukawat se pehle $left try baaki.';
  }

  @override
  String get lockSetTitle => '6-digit PIN chuno';

  @override
  String get lockConfirmTitle => 'PIN dobara likho';

  @override
  String get lockSetHelp =>
      'PIN sirf is phone par rehta hai (hash ki shakal mein). Bank wala PIN mat rakhna.';

  @override
  String get lockMismatch => 'Dono PIN alag the. Dobara shuru karo.';

  @override
  String get lockNeedPin => 'Pehle app PIN set karo (Settings).';

  @override
  String get lockConfirmOwner => 'Tasdeeq karo ke aap hi ho';

  @override
  String get lockConfirmOwnerHelp =>
      'Owner actions ke liye hamesha naya PIN ya fingerprint chahiye.';

  @override
  String get lockPinChanged => 'PIN badal gaya.';

  @override
  String get lockSettingsTitle => 'App lock';

  @override
  String get lockSettingsHelp =>
      'App khulte waqt aur 60 second background ke baad lock hota hai. Offline bhi chalta hai.';

  @override
  String get lockChangePin => 'PIN badlo';

  @override
  String get lockBiometric => 'Fingerprint se kholo';

  @override
  String get lockBiometricHelp => 'Marzi ki baat. PIN hamesha chalta hai.';

  @override
  String get lockBiometricMissing => 'Is phone par fingerprint set nahi.';

  @override
  String get lockNow => 'Abhi lock karo';

  @override
  String get lockAuto => 'Khud lock';

  @override
  String lockAutoValue(int s) {
    return 'background mein $s s baad';
  }

  @override
  String get updateTitle => 'Updates';

  @override
  String get updateThis => 'Yeh app';

  @override
  String get updateLatest => 'Sab se naya';

  @override
  String get updateChecked => 'Aakhri check';

  @override
  String get updateNone => 'Aap ke paas sab se naya version hai.';

  @override
  String updateAvailable(String latest, String current) {
    return 'Update mojood: $latest (aap ke paas $current). INSTALL_ON_PHONE dekho.';
  }

  @override
  String get updateDismiss => 'Chhupao';

  @override
  String get updateCheckNow => 'Updates check karo';

  @override
  String get updateNeededTitle => 'Update zaroori hai';

  @override
  String updateNeededBody(String current, String min, String latest) {
    return 'Yeh app ($current) sab se purane supported version ($min) se bhi purani hai. Release folder se version $latest install karo.';
  }

  @override
  String get pushTitle => 'Push notifications';

  @override
  String get pushOff =>
      'Band. Pehle owner ka Firebase setup chahiye (OWNER_TODO). Telegram alerts chalte rahenge.';

  @override
  String get pushOn => 'Chalu: health alerts aur roz 08:00 PKT All OK.';
}
