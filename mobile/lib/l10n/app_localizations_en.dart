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

  @override
  String get gAlarm => 'ALARM';

  @override
  String get gAlertSettings => 'Quiet hours & alerts';

  @override
  String get gAll => 'All';

  @override
  String get gAvgCorr => 'Average correlation';

  @override
  String get gBackup => 'Backup status';

  @override
  String get gBreakers => 'Circuit breakers';

  @override
  String get gBtcMaxDd => 'BTC max drawdown';

  @override
  String get gBtcReturn => 'BTC buy-and-hold';

  @override
  String get gChanges => 'What changed?';

  @override
  String get gCommit => 'Code commit';

  @override
  String get gCompare => 'Compare';

  @override
  String get gCompareSub => 'Two wallets or strategies side by side';

  @override
  String get gConfigId => 'Config id';

  @override
  String get gDaily => 'Daily';

  @override
  String get gDailyStop => 'daily stop';

  @override
  String get gDataAlerts => 'Price-data alerts';

  @override
  String get gDataOk => 'Price data looks healthy.';

  @override
  String get gDataQuality => 'Data quality';

  @override
  String get gDd => 'DD';

  @override
  String get gDecay => 'Decay monitor';

  @override
  String get gDecayAlerts => 'Decay alerts';

  @override
  String get gDecayNone => 'No strategy has enough paper trades to judge yet.';

  @override
  String get gEdit => 'Edit';

  @override
  String get gEmergencyOn => 'LAB emergency stop is ON: no new LAB entries.';

  @override
  String get gEquityCurve => 'Equity curve (backtest, after costs)';

  @override
  String get gExpertHelp =>
      'Show every section on Home (strategies, latest events, all traffic lights).';

  @override
  String get gExpertMode => 'Expert mode';

  @override
  String get gExportCsv => 'CSV';

  @override
  String get gExportFailed => 'Export failed. Try again.';

  @override
  String get gExportPdf => 'PDF';

  @override
  String get gFavHint => 'Pin the screens you use most (Edit).';

  @override
  String get gFavourites => 'Favourites';

  @override
  String get gFeeDrag => 'Fee drag';

  @override
  String get gFolds => 'Walk-forward folds';

  @override
  String get gForward => 'S-A-vt forward test';

  @override
  String get gForwardEarly =>
      'The forward test has just started; the chart appears after a few days.';

  @override
  String get gForwardSub => 'Days left, equity and drawdown vs BTC';

  @override
  String get gForwardTrades => 'Forward paper trades';

  @override
  String get gFrom => 'From';

  @override
  String get gFrozenSettings => 'Frozen settings';

  @override
  String get gGlossary => 'Glossary (School mode)';

  @override
  String get gGrossNet => 'Gross / net (R4 costs)';

  @override
  String get gHealthCard => 'Strategy health card';

  @override
  String get gHealthCards => 'Strategy health cards';

  @override
  String get gHealthCardsSub =>
      'Verdict, why, DSR, fee drag for every strategy';

  @override
  String get gHelp => 'Help & FAQ';

  @override
  String get gHelpOffline => 'This help works offline.';

  @override
  String get gIntegrity => 'Research integrity';

  @override
  String get gIntegritySub =>
      '42 strategies through DSR, PBO, walk-forward and strict costs';

  @override
  String get gLabDailyLoss => 'LAB daily loss limit';

  @override
  String get gLastBackup => 'Last backup';

  @override
  String get gLastDrill => 'Last restore drill';

  @override
  String get gLastTrades => 'Last backtest trades';

  @override
  String get gLedger => 'Experiments ledger';

  @override
  String get gLedgerIds => 'Ledger rows';

  @override
  String get gLedgerSub =>
      'Every research run with commit, config, data window, costs';

  @override
  String get gLibraryPbo => 'Library PBO';

  @override
  String get gListen => 'Listen';

  @override
  String get gMaxDd => 'Max drawdown';

  @override
  String get gNext => 'Next';

  @override
  String get gNextSlide => 'Next';

  @override
  String get gNo => 'No';

  @override
  String get gNoChanges => 'Nothing changed since your last visit.';

  @override
  String get gNoResults => 'No results.';

  @override
  String get gNotYet => 'not yet';

  @override
  String get gNote => 'Note';

  @override
  String get gOff => 'Off';

  @override
  String get gOk => 'OK';

  @override
  String get gOpenCard => 'Open health card';

  @override
  String get gPlainSummary => 'Plain summary';

  @override
  String get gPortfolio => 'Portfolio risk (shadow)';

  @override
  String get gPrereg => 'Pre-registered S43 / S44';

  @override
  String get gPreregSub =>
      'Rules written before the data was run; one run each';

  @override
  String get gPrev => 'Previous';

  @override
  String get gQuietHours => 'Quiet hours (PKT)';

  @override
  String get gQuietNote =>
      'During quiet hours research alerts wait and arrive together afterwards. MAIN\'s own safety alerts are not affected.';

  @override
  String get gReadOnly =>
      'Read-only. Nothing here changes a strategy, MAIN or LAB.';

  @override
  String get gReadiness => 'Live-readiness scorecard';

  @override
  String get gReadinessSub =>
      'Checklist per strategy; never enables real money';

  @override
  String get gReasons => 'reasons';

  @override
  String get gRecords => 'Tracker records';

  @override
  String get gReportOnly =>
      'Report only: no verdict, config, MAIN or LAB row was changed.';

  @override
  String get gResearchHub => 'Research hub';

  @override
  String get gResearchHubSub =>
      'Integrity, pre-registered tests, forward test, readiness, risk';

  @override
  String get gResearchOnly => 'Research only. Paper trading, no real money.';

  @override
  String get gRetries => 'Retry attempts';

  @override
  String get gReturn => 'S-A-vt return';

  @override
  String get gRisk => 'Risk & monitoring';

  @override
  String get gRiskSub => 'Breakers, decay, weather, portfolio, data';

  @override
  String get gS43 => 'S43 relative-strength rotation';

  @override
  String get gS44 => 'S44 dip-in-uptrend';

  @override
  String get gSave => 'Save';

  @override
  String get gSearch => 'Search';

  @override
  String get gSearchHelp =>
      'Search strategies, wallets, trades, screens, glossary and help.';

  @override
  String get gSearchHint => 'Search...';

  @override
  String get gSeed => 'Seed';

  @override
  String get gShadow => 'shadow';

  @override
  String get gShowExpert => 'Show more (expert mode)';

  @override
  String get gSignals => 'Market data signals (research)';

  @override
  String get gSize => 'Size';

  @override
  String get gSkip => 'Skip';

  @override
  String get gStart => 'Start';

  @override
  String get gStop => 'Stop';

  @override
  String get gSummary => 'Daily / weekly summary';

  @override
  String get gSurvivorship => 'Survivorship risk';

  @override
  String get gTables => 'Tables checked';

  @override
  String get gTo => 'To';

  @override
  String get gToday => 'Aaj ka haal';

  @override
  String get gTour1T => 'Welcome to SINDHU';

  @override
  String get gTour1B =>
      'A paper-trading research system. It watches, tests and learns. No real money, no orders.';

  @override
  String get gTour2T => 'Wallets';

  @override
  String get gTour2B =>
      'MAIN is the strict paper wallet. LAB wallets group old strategies for research.';

  @override
  String get gTour3T => 'Research you can trust';

  @override
  String get gTour3B =>
      'Rules are written down before tests. Luck and overfitting are measured. Failures are shown plainly.';

  @override
  String get gTour4T => 'The forward test';

  @override
  String get gTour4B =>
      'S-A-vt runs on new days until 2027-02-15. Home shows the days left.';

  @override
  String get gTour5T => 'Your phone, your lock';

  @override
  String get gTour5B =>
      'Set a PIN in Settings. Tap ? next to any number to see what it means.';

  @override
  String get gTourAgain => 'Show the tour again';

  @override
  String get gTrades => 'Trades';

  @override
  String get gTrials => 'Trials counted';

  @override
  String get gVoiceUnavailable => 'Voice is not available on this phone.';

  @override
  String get gVsBtc => 'S-A-vt vs BTC buy-and-hold';

  @override
  String get gWeather => 'Market weather';

  @override
  String get gWeekly => 'Weekly';

  @override
  String get gWf70 => 'Positive in 70 %+ of folds';

  @override
  String get gWfPositive => 'Positive folds';

  @override
  String get gWhen => 'When';

  @override
  String get gWindow => 'Data window';

  @override
  String get gYes => 'Yes';

  @override
  String get gExplain => 'What is this?';

  @override
  String gIntegrityLine(int pass, int n, int net, int gross) {
    return '$pass of $n strategies pass the luck test (DSR). After strict costs $net are net positive; before costs $gross were positive.';
  }

  @override
  String gPreregIntro(String commit) {
    return 'Both strategies were written down (commit $commit) before any data was run. One run each. Results are shown as they came out.';
  }

  @override
  String gDaysLeft(int n) {
    return '$n days left';
  }

  @override
  String gDecision(String date) {
    return 'Decision date $date';
  }

  @override
  String gReadyCount(int ready, int total) {
    return '$ready of $total READY';
  }

  @override
  String gWouldDo(String what) {
    return 'Would trigger (shadow only): $what';
  }

  @override
  String gChangesSince(String time) {
    return 'Since $time';
  }

  @override
  String gQuietRange(int start, int end) {
    return '$start:00 to $end:00 PKT';
  }

  @override
  String get zEdgeTitle => 'Edge status';

  @override
  String get zPass => 'Pass strategies';

  @override
  String zForwardDay(int day, int total) {
    return 'Forward test: day $day/$total';
  }

  @override
  String get zLabAfterFees => 'LAB (after fees)';

  @override
  String zVsBtc(String v) {
    return 'vs BTC $v';
  }

  @override
  String get zPerfTitle => 'Performance (after fees)';

  @override
  String get zToday => 'Today';

  @override
  String get zYesterday => 'Yesterday';

  @override
  String get z7d => '7 days';

  @override
  String get z15d => '15 days';

  @override
  String get z1m => '1 month';

  @override
  String get zFew => 'Too little data: not reliable';

  @override
  String get zSeparate =>
      'MAIN, LAB and the forward test are always separate. All numbers after fees. Paper only.';

  @override
  String zTradesLine(int n, String win, String rr, String pf) {
    return '$n trades · win $win · RR $rr · PF $pf';
  }

  @override
  String zPrevDelta(String d) {
    return '$d vs previous period';
  }

  @override
  String get zPerWallet => 'Each LAB wallet';

  @override
  String get zScorecard => 'Scorecard';

  @override
  String get zScorecardSub =>
      'Every strategy before and after fees (report only)';

  @override
  String get zScorecardNote => 'Report only: this never changes MAIN.';

  @override
  String zPassOf(int p, int t) {
    return 'Pass: $p / $t';
  }

  @override
  String get zDailyGroup => 'Daily allocation (S-A-vt, S43, S44)';

  @override
  String get zLibraryGroup => '42 library strategies';

  @override
  String zBeforeAfter(String b, String a) {
    return 'before $b → after $a';
  }

  @override
  String get zFeeKillers => 'Fee-killers';

  @override
  String get zFeeKillersSub => 'Positive before fees, negative after';

  @override
  String get zLeaderboard => 'Leaderboard';

  @override
  String get zLeaderboardSub => 'Paper trades 7 / 30 / 90 days (not advice)';

  @override
  String get zNotAdvice =>
      'What happened in paper trading. Not a recommendation.';

  @override
  String get zHeatmap => 'Monthly heatmap';

  @override
  String get zHeatmapSub => 'Each wallet\'s month after fees, streaks';

  @override
  String zStreaks(int w, int l) {
    return 'Longest win $w · loss $l';
  }

  @override
  String get zAlertsTitle => 'Alerts & Errors';

  @override
  String get zAlertsSub => 'Alerts, errors, catch-ups, decay, breakers';

  @override
  String get zAll => 'All';

  @override
  String get zReplay => 'Trade replay';

  @override
  String get zEntry => 'Entry';

  @override
  String get zExit => 'Exit';

  @override
  String get zStopTarget => 'Stop / target';

  @override
  String get zWhyOpen => 'Why opened';

  @override
  String get zWhyClose => 'Why closed';

  @override
  String get zNoCandles => 'No candles from the exchange; trade details below.';

  @override
  String get zCustomLab => 'Custom LAB wallets';

  @override
  String get zCustomLabSub => 'Your own experiment wallets (paper)';

  @override
  String get zNoCustom => 'No custom LAB wallet yet.';

  @override
  String get zNewLab => 'New LAB wallet';

  @override
  String get zLabWarning =>
      'LAB = experiment. These strategies did not pass validation. Results prove nothing. MAIN is not affected.';

  @override
  String get zName => 'Name (3-40: letters, numbers, - _)';

  @override
  String get zBalance => 'Starting balance (USD, paper, 10-10000)';

  @override
  String zPickStrategies(int n) {
    return 'Strategies ($n chosen)';
  }

  @override
  String get zSearch => 'Search strategies';

  @override
  String get zCreate => 'Create LAB wallet';

  @override
  String zCreateConfirm(String name, String bal, int n) {
    return 'Create $name with $bal USD (paper) and $n strategies?';
  }

  @override
  String get zCreated => 'LAB wallet created.';

  @override
  String get zErrName =>
      'Name: 3-40 letters, numbers, - or _ (no spaces, not MAIN / LAB-1..5).';

  @override
  String get zErrBalance => 'Starting balance must be 10-10000 USD.';

  @override
  String get zErrStrategies => 'Pick at least 1 strategy.';

  @override
  String get zStrategiesTitle => 'Strategies in this wallet';

  @override
  String get zStActive => 'Active';

  @override
  String get zStManual => 'Manually paused';

  @override
  String get zStDecay => 'Auto-paused by decay monitor';

  @override
  String zPauseStrategy(String id) {
    return 'Pause this strategy in $id?';
  }

  @override
  String zResumeStrategy(String id) {
    return 'Resume this strategy in $id?';
  }

  @override
  String get zPauseStrategyBody =>
      'New paper entries of this strategy stop in this wallet. Open trades close normally.';

  @override
  String zDecayResumeBody(String why) {
    return 'The decay monitor paused it: $why. Resuming removes this pause for ALL LAB wallets. Sure?';
  }

  @override
  String get zDone => 'Done. Recorded and sent to Telegram.';

  @override
  String get zPause => 'Pause';

  @override
  String get zResume => 'Resume';

  @override
  String get zDevices => 'Paired devices';

  @override
  String get zDevicesSub => 'Last seen; stale after 30 days';

  @override
  String zLastSeen(String when) {
    return 'last seen $when';
  }

  @override
  String get zStale => 'Stale';

  @override
  String get zRevoked => 'Revoked';

  @override
  String zWaking(int s, int n) {
    return 'Server is waking up (free plan). Trying again in $s s ($n/6).';
  }

  @override
  String get zResearchMore => 'More research';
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

  @override
  String get gAlarm => 'ALARM';

  @override
  String get gAlertSettings => 'Quiet hours aur alerts';

  @override
  String get gAll => 'Sab';

  @override
  String get gAvgCorr => 'Ausat correlation';

  @override
  String get gBackup => 'Backup ka haal';

  @override
  String get gBreakers => 'Circuit breakers';

  @override
  String get gBtcMaxDd => 'BTC ka sab se bada girna';

  @override
  String get gBtcReturn => 'BTC khareed kar rakhna';

  @override
  String get gChanges => 'Kya badla?';

  @override
  String get gCommit => 'Code commit';

  @override
  String get gCompare => 'Muqabla';

  @override
  String get gCompareSub => 'Do wallets ya strategies saath saath';

  @override
  String get gConfigId => 'Config id';

  @override
  String get gDaily => 'Rozana';

  @override
  String get gDailyStop => 'aaj ka stop';

  @override
  String get gDataAlerts => 'Price-data alerts';

  @override
  String get gDataOk => 'Price data theek hai.';

  @override
  String get gDataQuality => 'Data ki quality';

  @override
  String get gDd => 'DD';

  @override
  String get gDecay => 'Decay monitor';

  @override
  String get gDecayAlerts => 'Decay alerts';

  @override
  String get gDecayNone =>
      'Abhi kisi strategy ke itne paper trades nahi ke faisla ho sake.';

  @override
  String get gEdit => 'Badlo';

  @override
  String get gEmergencyOn =>
      'LAB emergency stop ON hai: koi nayi LAB entry nahi.';

  @override
  String get gEquityCurve => 'Equity curve (backtest, costs ke baad)';

  @override
  String get gExpertHelp =>
      'Home par har hissa dikhao (strategies, taaza events, saari lights).';

  @override
  String get gExpertMode => 'Expert mode';

  @override
  String get gExportCsv => 'CSV';

  @override
  String get gExportFailed => 'Export nahi hua. Dobara koshish karein.';

  @override
  String get gExportPdf => 'PDF';

  @override
  String get gFavHint =>
      'Jo screens zyada use hoti hain unhein pin karein (Badlo).';

  @override
  String get gFavourites => 'Pasandeeda';

  @override
  String get gFeeDrag => 'Fee drag';

  @override
  String get gFolds => 'Walk-forward folds';

  @override
  String get gForward => 'S-A-vt forward test';

  @override
  String get gForwardEarly =>
      'Forward test abhi shuru hua hai; chart kuch dinon baad aayega.';

  @override
  String get gForwardSub => 'Baaki din, equity aur BTC ke muqable mein girna';

  @override
  String get gForwardTrades => 'Forward paper trades';

  @override
  String get gFrom => 'Se';

  @override
  String get gFrozenSettings => 'Jami hui settings';

  @override
  String get gGlossary => 'Lughat (School mode)';

  @override
  String get gGrossNet => 'Gross / net (R4 costs)';

  @override
  String get gHealthCard => 'Strategy health card';

  @override
  String get gHealthCards => 'Strategy health cards';

  @override
  String get gHealthCardsSub => 'Har strategy ka faisla, wajah, DSR, fee drag';

  @override
  String get gHelp => 'Madad aur sawal';

  @override
  String get gHelpOffline => 'Yeh madad offline bhi chalti hai.';

  @override
  String get gIntegrity => 'Research ki imaandari';

  @override
  String get gIntegritySub =>
      '42 strategies: DSR, PBO, walk-forward aur sakht costs';

  @override
  String get gLabDailyLoss => 'LAB rozana nuksan ki had';

  @override
  String get gLastBackup => 'Aakhri backup';

  @override
  String get gLastDrill => 'Aakhri restore drill';

  @override
  String get gLastTrades => 'Aakhri backtest trades';

  @override
  String get gLedger => 'Experiments ledger';

  @override
  String get gLedgerIds => 'Ledger rows';

  @override
  String get gLedgerSub =>
      'Har research run: commit, config, data window, costs';

  @override
  String get gLibraryPbo => 'Library PBO';

  @override
  String get gListen => 'Suno';

  @override
  String get gMaxDd => 'Sab se bada girna';

  @override
  String get gNext => 'Agla';

  @override
  String get gNextSlide => 'Aage';

  @override
  String get gNo => 'Nahi';

  @override
  String get gNoChanges => 'Pichhli baar se kuch nahi badla.';

  @override
  String get gNoResults => 'Kuch nahi mila.';

  @override
  String get gNotYet => 'abhi nahi';

  @override
  String get gNote => 'Note';

  @override
  String get gOff => 'Band';

  @override
  String get gOk => 'Theek';

  @override
  String get gOpenCard => 'Health card kholo';

  @override
  String get gPlainSummary => 'Seedhi baat';

  @override
  String get gPortfolio => 'Portfolio risk (shadow)';

  @override
  String get gPrereg => 'Pehle se likhe S43 / S44';

  @override
  String get gPreregSub =>
      'Data chalane se pehle rules likhe; har ek ka sirf ek run';

  @override
  String get gPrev => 'Pichhla';

  @override
  String get gQuietHours => 'Quiet hours (PKT)';

  @override
  String get gQuietNote =>
      'Quiet hours mein research alerts ruk jati hain aur baad mein ikathi aati hain. MAIN ki apni safety alerts par asar nahi.';

  @override
  String get gReadOnly =>
      'Sirf dekhne ke liye. Yahan se strategy, MAIN ya LAB nahi badalta.';

  @override
  String get gReadiness => 'Live-readiness scorecard';

  @override
  String get gReadinessSub =>
      'Har strategy ki checklist; asli paisa kabhi chalu nahi hota';

  @override
  String get gReasons => 'wajahein';

  @override
  String get gRecords => 'Tracker records';

  @override
  String get gReportOnly =>
      'Sirf report: koi verdict, config, MAIN ya LAB row nahi badla.';

  @override
  String get gResearchHub => 'Research hub';

  @override
  String get gResearchHubSub =>
      'Imaandari, pehle se likhe tests, forward test, readiness, risk';

  @override
  String get gResearchOnly => 'Sirf research. Paper trading, asli paisa nahi.';

  @override
  String get gRetries => 'Dobara koshishein';

  @override
  String get gReturn => 'S-A-vt return';

  @override
  String get gRisk => 'Risk aur nigrani';

  @override
  String get gRiskSub => 'Breakers, decay, mausam, portfolio, data';

  @override
  String get gS43 => 'S43 relative-strength rotation';

  @override
  String get gS44 => 'S44 dip-in-uptrend';

  @override
  String get gSave => 'Save karo';

  @override
  String get gSearch => 'Dhoondo';

  @override
  String get gSearchHelp =>
      'Strategies, wallets, trades, screens, lughat aur madad mein dhoondo.';

  @override
  String get gSearchHint => 'Dhoondo...';

  @override
  String get gSeed => 'Seed';

  @override
  String get gShadow => 'shadow';

  @override
  String get gShowExpert => 'Aur dikhao (expert mode)';

  @override
  String get gSignals => 'Market data signals (research)';

  @override
  String get gSize => 'Size';

  @override
  String get gSkip => 'Chhodo';

  @override
  String get gStart => 'Shuru karo';

  @override
  String get gStop => 'Roko';

  @override
  String get gSummary => 'Rozana / haftawar khulasa';

  @override
  String get gSurvivorship => 'Survivorship risk';

  @override
  String get gTables => 'Tables check hue';

  @override
  String get gTo => 'Tak';

  @override
  String get gToday => 'Aaj ka haal';

  @override
  String get gTour1T => 'SINDHU mein khush aamdeed';

  @override
  String get gTour1B =>
      'Paper-trading research system. Dekhta hai, test karta hai, seekhta hai. Asli paisa nahi, koi order nahi.';

  @override
  String get gTour2T => 'Wallets';

  @override
  String get gTour2B =>
      'MAIN sakht paper wallet hai. LAB wallets purani strategies ko research ke liye group karte hain.';

  @override
  String get gTour3T => 'Bharose wali research';

  @override
  String get gTour3B =>
      'Test se pehle rules likhe jate hain. Kismat aur overfitting naapi jati hai. Fail saaf dikhaya jata hai.';

  @override
  String get gTour4T => 'Forward test';

  @override
  String get gTour4B =>
      'S-A-vt naye dinon par 2027-02-15 tak chalta hai. Home par baaki din dikhte hain.';

  @override
  String get gTour5T => 'Aapka phone, aapka lock';

  @override
  String get gTour5B =>
      'Settings mein PIN rakhein. Kisi number ke saath ? dabayein to matlab dikhega.';

  @override
  String get gTourAgain => 'Tour dobara dikhao';

  @override
  String get gTrades => 'Trades';

  @override
  String get gTrials => 'Gine gaye trials';

  @override
  String get gVoiceUnavailable => 'Is phone par awaaz available nahi.';

  @override
  String get gVsBtc => 'S-A-vt bamuqabla BTC khareed kar rakhna';

  @override
  String get gWeather => 'Market ka mausam';

  @override
  String get gWeekly => 'Haftawar';

  @override
  String get gWf70 => '70 %+ folds mein positive';

  @override
  String get gWfPositive => 'Positive folds';

  @override
  String get gWhen => 'Kab';

  @override
  String get gWindow => 'Data window';

  @override
  String get gYes => 'Haan';

  @override
  String get gExplain => 'Ye kya hai?';

  @override
  String gIntegrityLine(int pass, int n, int net, int gross) {
    return '$n mein se $pass strategies kismat wala test (DSR) paas karti hain. Sakht costs ke baad $net net positive; costs se pehle $gross positive thin.';
  }

  @override
  String gPreregIntro(String commit) {
    return 'Dono strategies data chalane se pehle likhi gayi (commit $commit). Har ek ka ek run. Nateeje jaise aaye waise dikhaye gaye.';
  }

  @override
  String gDaysLeft(int n) {
    return '$n din baaki';
  }

  @override
  String gDecision(String date) {
    return 'Faisle ki tareekh $date';
  }

  @override
  String gReadyCount(int ready, int total) {
    return '$total mein se $ready READY';
  }

  @override
  String gWouldDo(String what) {
    return 'Shadow mein yeh hota: $what';
  }

  @override
  String gChangesSince(String time) {
    return '$time se';
  }

  @override
  String gQuietRange(int start, int end) {
    return '$start:00 se $end:00 PKT';
  }

  @override
  String get zEdgeTitle => 'Edge ka haal';

  @override
  String get zPass => 'Pass strategies';

  @override
  String zForwardDay(int day, int total) {
    return 'Forward test: din $day/$total';
  }

  @override
  String get zLabAfterFees => 'LAB (fees ke baad)';

  @override
  String zVsBtc(String v) {
    return 'BTC ke muqable $v';
  }

  @override
  String get zPerfTitle => 'Performance (fees ke baad)';

  @override
  String get zToday => 'Aaj';

  @override
  String get zYesterday => 'Kal';

  @override
  String get z7d => '7 din';

  @override
  String get z15d => '15 din';

  @override
  String get z1m => '1 mahina';

  @override
  String get zFew => 'Data kam hai: nateeja bharosemand nahi';

  @override
  String get zSeparate =>
      'MAIN, LAB aur forward test hamesha alag. Sab numbers fees ke baad. Sirf paper.';

  @override
  String zTradesLine(int n, String win, String rr, String pf) {
    return '$n trades · jeet $win · RR $rr · PF $pf';
  }

  @override
  String zPrevDelta(String d) {
    return 'pichle period se $d';
  }

  @override
  String get zPerWallet => 'Har LAB wallet';

  @override
  String get zScorecard => 'Scorecard';

  @override
  String get zScorecardSub =>
      'Har strategy fees se pehle aur baad (sirf report)';

  @override
  String get zScorecardNote => 'Sirf report: ye MAIN ko kabhi nahi badalta.';

  @override
  String zPassOf(int p, int t) {
    return 'Pass: $p / $t';
  }

  @override
  String get zDailyGroup => 'Daily allocation (S-A-vt, S43, S44)';

  @override
  String get zLibraryGroup => '42 library strategies';

  @override
  String zBeforeAfter(String b, String a) {
    return 'pehle $b → baad $a';
  }

  @override
  String get zFeeKillers => 'Fee-killers';

  @override
  String get zFeeKillersSub => 'Fees se pehle plus, baad mein minus';

  @override
  String get zLeaderboard => 'Leaderboard';

  @override
  String get zLeaderboardSub => 'Paper trades 7 / 30 / 90 din (salah nahi)';

  @override
  String get zNotAdvice => 'Paper trading mein jo hua. Ye salah nahi.';

  @override
  String get zHeatmap => 'Mahina-war heatmap';

  @override
  String get zHeatmapSub => 'Har wallet ka mahina fees ke baad, streaks';

  @override
  String zStreaks(int w, int l) {
    return 'Lambi jeet $w · haar $l';
  }

  @override
  String get zAlertsTitle => 'Alerts aur Errors';

  @override
  String get zAlertsSub => 'Alerts, errors, catch-up, decay, breakers';

  @override
  String get zAll => 'Sab';

  @override
  String get zReplay => 'Trade replay';

  @override
  String get zEntry => 'Entry';

  @override
  String get zExit => 'Exit';

  @override
  String get zStopTarget => 'Stop / target';

  @override
  String get zWhyOpen => 'Kyun khola';

  @override
  String get zWhyClose => 'Kyun band';

  @override
  String get zNoCandles =>
      'Exchange se candles nahi mile; trade ki details neeche.';

  @override
  String get zCustomLab => 'Custom LAB wallets';

  @override
  String get zCustomLabSub => 'Aapke apne experiment wallets (paper)';

  @override
  String get zNoCustom => 'Abhi koi custom LAB wallet nahi.';

  @override
  String get zNewLab => 'Naya LAB wallet';

  @override
  String get zLabWarning =>
      'LAB = experiment. In strategies ne test pass nahi kiya. Is wallet ke nateeje kuch sabit nahi karte. MAIN par koi asar nahi.';

  @override
  String get zName => 'Naam (3-40: letters, numbers, - _)';

  @override
  String get zBalance => 'Starting balance (USD, paper, 10-10000)';

  @override
  String zPickStrategies(int n) {
    return 'Strategies ($n chuni)';
  }

  @override
  String get zSearch => 'Strategy dhoondo';

  @override
  String get zCreate => 'LAB wallet banao';

  @override
  String zCreateConfirm(String name, String bal, int n) {
    return '$name banayein: $bal USD (paper), $n strategies?';
  }

  @override
  String get zCreated => 'LAB wallet ban gaya.';

  @override
  String get zErrName =>
      'Naam: 3-40 letters, numbers, - ya _ (space nahi, MAIN / LAB-1..5 nahi).';

  @override
  String get zErrBalance => 'Starting balance 10 se 10000 USD ke beech ho.';

  @override
  String get zErrStrategies => 'Kam se kam 1 strategy chuno.';

  @override
  String get zStrategiesTitle => 'Is wallet ki strategies';

  @override
  String get zStActive => 'Chal rahi';

  @override
  String get zStManual => 'Aapne roki';

  @override
  String get zStDecay => 'Decay monitor ne roki';

  @override
  String zPauseStrategy(String id) {
    return '$id mein ye strategy rokni hai?';
  }

  @override
  String zResumeStrategy(String id) {
    return '$id mein ye strategy phir chalani hai?';
  }

  @override
  String get zPauseStrategyBody =>
      'Is wallet mein is strategy ke naye paper trades band. Khule trades normal band honge.';

  @override
  String zDecayResumeBody(String why) {
    return 'Decay monitor ne roka tha: $why. Resume karne se ye pause SAARE LAB wallets ke liye hat jayega. Pakka?';
  }

  @override
  String get zDone => 'Ho gaya. Record aur Telegram mein likha.';

  @override
  String get zPause => 'Roko';

  @override
  String get zResume => 'Chalao';

  @override
  String get zDevices => 'Jude hue phones';

  @override
  String get zDevicesSub => 'Aakhri baar kab dikha; 30 din baad purana';

  @override
  String zLastSeen(String when) {
    return 'aakhri baar $when';
  }

  @override
  String get zStale => 'Purana';

  @override
  String get zRevoked => 'Hata diya';

  @override
  String zWaking(int s, int n) {
    return 'Server jaag raha hai (free plan). $s second mein khud dobara koshish ($n/6).';
  }

  @override
  String get zResearchMore => 'Aur research';
}
