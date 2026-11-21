import 'dart:async';

import 'package:flutter/foundation.dart';
import 'package:flutter/widgets.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:intl/intl.dart' as intl;

import 'app_localizations_en.dart';

// ignore_for_file: type=lint

/// Callers can lookup localized strings with an instance of L
/// returned by `L.of(context)`.
///
/// Applications need to include `L.delegate()` in their app's
/// `localizationDelegates` list, and the locales they support in the app's
/// `supportedLocales` list. For example:
///
/// ```dart
/// import 'l10n/app_localizations.dart';
///
/// return MaterialApp(
///   localizationsDelegates: L.localizationsDelegates,
///   supportedLocales: L.supportedLocales,
///   home: MyApplicationHome(),
/// );
/// ```
///
/// ## Update pubspec.yaml
///
/// Please make sure to update your pubspec.yaml to include the following
/// packages:
///
/// ```yaml
/// dependencies:
///   # Internationalization support.
///   flutter_localizations:
///     sdk: flutter
///   intl: any # Use the pinned version from flutter_localizations
///
///   # Rest of dependencies
/// ```
///
/// ## iOS Applications
///
/// iOS applications define key application metadata, including supported
/// locales, in an Info.plist file that is built into the application bundle.
/// To configure the locales supported by your app, you’ll need to edit this
/// file.
///
/// First, open your project’s ios/Runner.xcworkspace Xcode workspace file.
/// Then, in the Project Navigator, open the Info.plist file under the Runner
/// project’s Runner folder.
///
/// Next, select the Information Property List item, select Add Item from the
/// Editor menu, then select Localizations from the pop-up menu.
///
/// Select and expand the newly-created Localizations item then, for each
/// locale your application supports, add a new item and select the locale
/// you wish to add from the pop-up menu in the Value field. This list should
/// be consistent with the languages listed in the L.supportedLocales
/// property.
abstract class L {
  L(String locale)
      : localeName = intl.Intl.canonicalizedLocale(locale.toString());

  final String localeName;

  static L of(BuildContext context) {
    return Localizations.of<L>(context, L)!;
  }

  static const LocalizationsDelegate<L> delegate = _LDelegate();

  /// A list of this localizations delegate along with the default localizations
  /// delegates.
  ///
  /// Returns a list of localizations delegates containing this delegate along with
  /// GlobalMaterialLocalizations.delegate, GlobalCupertinoLocalizations.delegate,
  /// and GlobalWidgetsLocalizations.delegate.
  ///
  /// Additional delegates can be added by appending to this list in
  /// MaterialApp. This list does not have to be used at all if a custom list
  /// of delegates is preferred or required.
  static const List<LocalizationsDelegate<dynamic>> localizationsDelegates =
      <LocalizationsDelegate<dynamic>>[
    delegate,
    GlobalMaterialLocalizations.delegate,
    GlobalCupertinoLocalizations.delegate,
    GlobalWidgetsLocalizations.delegate,
  ];

  /// A list of this localizations delegate's supported locales.
  static const List<Locale> supportedLocales = <Locale>[
    Locale('en'),
    Locale('en', 'IN')
  ];

  /// No description provided for @appName.
  ///
  /// In en, this message translates to:
  /// **'SINDHU'**
  String get appName;

  /// No description provided for @tagline.
  ///
  /// In en, this message translates to:
  /// **'Paper-trading research. Read only.'**
  String get tagline;

  /// No description provided for @paperOnly.
  ///
  /// In en, this message translates to:
  /// **'Paper only: no real money, no orders.'**
  String get paperOnly;

  /// No description provided for @navHome.
  ///
  /// In en, this message translates to:
  /// **'Home'**
  String get navHome;

  /// No description provided for @navWallets.
  ///
  /// In en, this message translates to:
  /// **'Wallets'**
  String get navWallets;

  /// No description provided for @navResults.
  ///
  /// In en, this message translates to:
  /// **'Results'**
  String get navResults;

  /// No description provided for @navLab.
  ///
  /// In en, this message translates to:
  /// **'Lab'**
  String get navLab;

  /// No description provided for @navMore.
  ///
  /// In en, this message translates to:
  /// **'More'**
  String get navMore;

  /// No description provided for @waking.
  ///
  /// In en, this message translates to:
  /// **'Waking the server...'**
  String get waking;

  /// No description provided for @wakingHelp.
  ///
  /// In en, this message translates to:
  /// **'The free server sleeps when nobody uses it. This can take up to 90 seconds.'**
  String get wakingHelp;

  /// No description provided for @wakingProgress.
  ///
  /// In en, this message translates to:
  /// **'{seconds} of {max} seconds'**
  String wakingProgress(int seconds, int max);

  /// No description provided for @retry.
  ///
  /// In en, this message translates to:
  /// **'Try again'**
  String get retry;

  /// No description provided for @refresh.
  ///
  /// In en, this message translates to:
  /// **'Refresh'**
  String get refresh;

  /// No description provided for @lastUpdated.
  ///
  /// In en, this message translates to:
  /// **'Last updated {time}'**
  String lastUpdated(String time);

  /// No description provided for @offlineBanner.
  ///
  /// In en, this message translates to:
  /// **'Offline: showing saved data'**
  String get offlineBanner;

  /// No description provided for @staleBanner.
  ///
  /// In en, this message translates to:
  /// **'Saved data, may be old'**
  String get staleBanner;

  /// No description provided for @errNetwork.
  ///
  /// In en, this message translates to:
  /// **'Server not reachable. Check the internet and try again.'**
  String get errNetwork;

  /// No description provided for @errServer.
  ///
  /// In en, this message translates to:
  /// **'The server had a problem. Try again in a minute.'**
  String get errServer;

  /// No description provided for @errAuth.
  ///
  /// In en, this message translates to:
  /// **'This phone is no longer paired. Pair it again.'**
  String get errAuth;

  /// No description provided for @errRate.
  ///
  /// In en, this message translates to:
  /// **'Too many requests. Wait a moment.'**
  String get errRate;

  /// No description provided for @errLocked.
  ///
  /// In en, this message translates to:
  /// **'Too many wrong tries from this network. Wait 15 minutes.'**
  String get errLocked;

  /// No description provided for @errUnknown.
  ///
  /// In en, this message translates to:
  /// **'Something went wrong. Try again.'**
  String get errUnknown;

  /// No description provided for @empty.
  ///
  /// In en, this message translates to:
  /// **'Nothing here yet.'**
  String get empty;

  /// No description provided for @warming.
  ///
  /// In en, this message translates to:
  /// **'Preparing this screen on the server. It refreshes by itself.'**
  String get warming;

  /// No description provided for @pairTitle.
  ///
  /// In en, this message translates to:
  /// **'Pair this phone'**
  String get pairTitle;

  /// No description provided for @pairHelp.
  ///
  /// In en, this message translates to:
  /// **'On the web dashboard open Settings > Mobile app, press \"Pair mobile app\" and type the 6-digit code here. It works once, for 5 minutes.'**
  String get pairHelp;

  /// No description provided for @pairDeviceName.
  ///
  /// In en, this message translates to:
  /// **'Phone name'**
  String get pairDeviceName;

  /// No description provided for @pairButton.
  ///
  /// In en, this message translates to:
  /// **'Pair'**
  String get pairButton;

  /// No description provided for @pairWrong.
  ///
  /// In en, this message translates to:
  /// **'Code is wrong, used or expired. Make a new one on the web.'**
  String get pairWrong;

  /// No description provided for @pairLocked.
  ///
  /// In en, this message translates to:
  /// **'Too many wrong codes. Wait 15 minutes, then make a new code.'**
  String get pairLocked;

  /// No description provided for @pairSuccess.
  ///
  /// In en, this message translates to:
  /// **'Paired'**
  String get pairSuccess;

  /// No description provided for @homeTitle.
  ///
  /// In en, this message translates to:
  /// **'SINDHU brain'**
  String get homeTitle;

  /// No description provided for @homeState.
  ///
  /// In en, this message translates to:
  /// **'System state'**
  String get homeState;

  /// No description provided for @homeRegime.
  ///
  /// In en, this message translates to:
  /// **'Market gate'**
  String get homeRegime;

  /// No description provided for @homeIdle.
  ///
  /// In en, this message translates to:
  /// **'Why no trades'**
  String get homeIdle;

  /// No description provided for @homeEquity.
  ///
  /// In en, this message translates to:
  /// **'MAIN equity'**
  String get homeEquity;

  /// No description provided for @homeOpen.
  ///
  /// In en, this message translates to:
  /// **'Open positions'**
  String get homeOpen;

  /// No description provided for @homeDayPnl.
  ///
  /// In en, this message translates to:
  /// **'Today P&L'**
  String get homeDayPnl;

  /// No description provided for @homeLastScan.
  ///
  /// In en, this message translates to:
  /// **'Last scan'**
  String get homeLastScan;

  /// No description provided for @homeAlerts.
  ///
  /// In en, this message translates to:
  /// **'Open alerts'**
  String get homeAlerts;

  /// No description provided for @homeStrategies.
  ///
  /// In en, this message translates to:
  /// **'Strategies'**
  String get homeStrategies;

  /// No description provided for @homeStrategiesValue.
  ///
  /// In en, this message translates to:
  /// **'{active} active · {shadow} shadow · {paused} paused'**
  String homeStrategiesValue(int active, int shadow, int paused);

  /// No description provided for @homeFeed.
  ///
  /// In en, this message translates to:
  /// **'Latest events'**
  String get homeFeed;

  /// No description provided for @engineRunning.
  ///
  /// In en, this message translates to:
  /// **'Engine running'**
  String get engineRunning;

  /// No description provided for @engineStopped.
  ///
  /// In en, this message translates to:
  /// **'Engine stopped'**
  String get engineStopped;

  /// No description provided for @walletsTitle.
  ///
  /// In en, this message translates to:
  /// **'Wallets'**
  String get walletsTitle;

  /// No description provided for @walletMain.
  ///
  /// In en, this message translates to:
  /// **'MAIN (trusted rules)'**
  String get walletMain;

  /// No description provided for @walletLab.
  ///
  /// In en, this message translates to:
  /// **'LAB (experiments)'**
  String get walletLab;

  /// No description provided for @walletCash.
  ///
  /// In en, this message translates to:
  /// **'Cash'**
  String get walletCash;

  /// No description provided for @walletEquity.
  ///
  /// In en, this message translates to:
  /// **'Equity'**
  String get walletEquity;

  /// No description provided for @walletPnl.
  ///
  /// In en, this message translates to:
  /// **'P&L'**
  String get walletPnl;

  /// No description provided for @walletOpenClosed.
  ///
  /// In en, this message translates to:
  /// **'{open} open · {closed} closed'**
  String walletOpenClosed(int open, int closed);

  /// No description provided for @walletEpoch.
  ///
  /// In en, this message translates to:
  /// **'Epoch {epoch}'**
  String walletEpoch(int epoch);

  /// No description provided for @walletEquityCurve.
  ///
  /// In en, this message translates to:
  /// **'Equity curve'**
  String get walletEquityCurve;

  /// No description provided for @walletStats.
  ///
  /// In en, this message translates to:
  /// **'Stats'**
  String get walletStats;

  /// No description provided for @walletWinPct.
  ///
  /// In en, this message translates to:
  /// **'Win %'**
  String get walletWinPct;

  /// No description provided for @walletPf.
  ///
  /// In en, this message translates to:
  /// **'Profit factor'**
  String get walletPf;

  /// No description provided for @walletMaxDd.
  ///
  /// In en, this message translates to:
  /// **'Max drawdown'**
  String get walletMaxDd;

  /// No description provided for @walletNetPnl.
  ///
  /// In en, this message translates to:
  /// **'Net P&L'**
  String get walletNetPnl;

  /// No description provided for @walletOpenPositions.
  ///
  /// In en, this message translates to:
  /// **'Open positions'**
  String get walletOpenPositions;

  /// No description provided for @walletHistory.
  ///
  /// In en, this message translates to:
  /// **'Closed history'**
  String get walletHistory;

  /// No description provided for @walletWhyNot.
  ///
  /// In en, this message translates to:
  /// **'Why signals were not taken'**
  String get walletWhyNot;

  /// No description provided for @journalTitle.
  ///
  /// In en, this message translates to:
  /// **'Journal'**
  String get journalTitle;

  /// No description provided for @journalAll.
  ///
  /// In en, this message translates to:
  /// **'All'**
  String get journalAll;

  /// No description provided for @journalEvent.
  ///
  /// In en, this message translates to:
  /// **'Event'**
  String get journalEvent;

  /// No description provided for @journalWallet.
  ///
  /// In en, this message translates to:
  /// **'Wallet'**
  String get journalWallet;

  /// No description provided for @journalDate.
  ///
  /// In en, this message translates to:
  /// **'Date'**
  String get journalDate;

  /// No description provided for @journalClear.
  ///
  /// In en, this message translates to:
  /// **'Clear'**
  String get journalClear;

  /// No description provided for @journalWindow.
  ///
  /// In en, this message translates to:
  /// **'Latest 500 events'**
  String get journalWindow;

  /// No description provided for @posEntry.
  ///
  /// In en, this message translates to:
  /// **'Entry'**
  String get posEntry;

  /// No description provided for @posExit.
  ///
  /// In en, this message translates to:
  /// **'Exit'**
  String get posExit;

  /// No description provided for @posStop.
  ///
  /// In en, this message translates to:
  /// **'Stop'**
  String get posStop;

  /// No description provided for @posTarget.
  ///
  /// In en, this message translates to:
  /// **'Target'**
  String get posTarget;

  /// No description provided for @posReason.
  ///
  /// In en, this message translates to:
  /// **'Reason'**
  String get posReason;

  /// No description provided for @posGates.
  ///
  /// In en, this message translates to:
  /// **'Gates'**
  String get posGates;

  /// No description provided for @posStatus.
  ///
  /// In en, this message translates to:
  /// **'Status'**
  String get posStatus;

  /// No description provided for @posSide.
  ///
  /// In en, this message translates to:
  /// **'Side'**
  String get posSide;

  /// No description provided for @posTime.
  ///
  /// In en, this message translates to:
  /// **'Time (UTC)'**
  String get posTime;

  /// No description provided for @resultsTitle.
  ///
  /// In en, this message translates to:
  /// **'Results'**
  String get resultsTitle;

  /// No description provided for @resultsWhyCash.
  ///
  /// In en, this message translates to:
  /// **'Why MAIN stays in cash'**
  String get resultsWhyCash;

  /// No description provided for @resultsVerdicts.
  ///
  /// In en, this message translates to:
  /// **'Verdicts'**
  String get resultsVerdicts;

  /// No description provided for @resultsGroups.
  ///
  /// In en, this message translates to:
  /// **'Strategy groups'**
  String get resultsGroups;

  /// No description provided for @resultsBest.
  ///
  /// In en, this message translates to:
  /// **'Best'**
  String get resultsBest;

  /// No description provided for @resultsWorst.
  ///
  /// In en, this message translates to:
  /// **'Worst'**
  String get resultsWorst;

  /// No description provided for @resultsNames.
  ///
  /// In en, this message translates to:
  /// **'Name ↔ Code'**
  String get resultsNames;

  /// No description provided for @resultsCount.
  ///
  /// In en, this message translates to:
  /// **'{count} strategies'**
  String resultsCount(int count);

  /// No description provided for @resultsLockbox.
  ///
  /// In en, this message translates to:
  /// **'Lockbox tries'**
  String get resultsLockbox;

  /// No description provided for @resultsEligible.
  ///
  /// In en, this message translates to:
  /// **'MAIN eligible'**
  String get resultsEligible;

  /// No description provided for @source.
  ///
  /// In en, this message translates to:
  /// **'Source: {name}'**
  String source(String name);

  /// No description provided for @groupActive.
  ///
  /// In en, this message translates to:
  /// **'Active'**
  String get groupActive;

  /// No description provided for @groupShadow.
  ///
  /// In en, this message translates to:
  /// **'Shadow (watched, no money)'**
  String get groupShadow;

  /// No description provided for @groupInactive.
  ///
  /// In en, this message translates to:
  /// **'Off'**
  String get groupInactive;

  /// No description provided for @groupPaused.
  ///
  /// In en, this message translates to:
  /// **'Paused'**
  String get groupPaused;

  /// No description provided for @labTitle.
  ///
  /// In en, this message translates to:
  /// **'Portfolio Lab'**
  String get labTitle;

  /// No description provided for @labSub.
  ///
  /// In en, this message translates to:
  /// **'S-A-vt shadow tracker vs BTC buy-and-hold (record only)'**
  String get labSub;

  /// No description provided for @labDays.
  ///
  /// In en, this message translates to:
  /// **'Days recorded'**
  String get labDays;

  /// No description provided for @labInMarket.
  ///
  /// In en, this message translates to:
  /// **'In market'**
  String get labInMarket;

  /// No description provided for @labDecision.
  ///
  /// In en, this message translates to:
  /// **'Decision date'**
  String get labDecision;

  /// No description provided for @labCountdown.
  ///
  /// In en, this message translates to:
  /// **'{days} days left'**
  String labCountdown(int days);

  /// No description provided for @labEquity.
  ///
  /// In en, this message translates to:
  /// **'Equity: \$1,000 accounts'**
  String get labEquity;

  /// No description provided for @labDrawdown.
  ///
  /// In en, this message translates to:
  /// **'Drawdown %'**
  String get labDrawdown;

  /// No description provided for @labBackfilled.
  ///
  /// In en, this message translates to:
  /// **'Backfilled days'**
  String get labBackfilled;

  /// No description provided for @labCaveatTitle.
  ///
  /// In en, this message translates to:
  /// **'Honest note'**
  String get labCaveatTitle;

  /// No description provided for @labCaveat.
  ///
  /// In en, this message translates to:
  /// **'S-A-vt is mostly in cash while BTC is below its 200-day average. This test checks that the machine records correctly every day; it does not prove an edge yet. Judge only on the decision date, no tuning before.'**
  String get labCaveat;

  /// No description provided for @labRobust.
  ///
  /// In en, this message translates to:
  /// **'P13 validation'**
  String get labRobust;

  /// No description provided for @labAccount.
  ///
  /// In en, this message translates to:
  /// **'Account'**
  String get labAccount;

  /// No description provided for @labNone.
  ///
  /// In en, this message translates to:
  /// **'none'**
  String get labNone;

  /// No description provided for @schoolTitle.
  ///
  /// In en, this message translates to:
  /// **'School'**
  String get schoolTitle;

  /// No description provided for @schoolUnits.
  ///
  /// In en, this message translates to:
  /// **'Units'**
  String get schoolUnits;

  /// No description provided for @schoolToday.
  ///
  /// In en, this message translates to:
  /// **'Today\'s lesson'**
  String get schoolToday;

  /// No description provided for @schoolTrades.
  ///
  /// In en, this message translates to:
  /// **'Trades'**
  String get schoolTrades;

  /// No description provided for @schoolWin.
  ///
  /// In en, this message translates to:
  /// **'Win %'**
  String get schoolWin;

  /// No description provided for @schoolPf.
  ///
  /// In en, this message translates to:
  /// **'Profit factor'**
  String get schoolPf;

  /// No description provided for @schoolExp.
  ///
  /// In en, this message translates to:
  /// **'Expectancy (R)'**
  String get schoolExp;

  /// No description provided for @schoolRandom.
  ///
  /// In en, this message translates to:
  /// **'Better than random entries'**
  String get schoolRandom;

  /// No description provided for @schoolPrice.
  ///
  /// In en, this message translates to:
  /// **'Price (closed candles)'**
  String get schoolPrice;

  /// No description provided for @healthTitle.
  ///
  /// In en, this message translates to:
  /// **'System health'**
  String get healthTitle;

  /// No description provided for @healthHeartbeat.
  ///
  /// In en, this message translates to:
  /// **'Heartbeat'**
  String get healthHeartbeat;

  /// No description provided for @healthTracker.
  ///
  /// In en, this message translates to:
  /// **'Last tracker record'**
  String get healthTracker;

  /// No description provided for @healthBackup.
  ///
  /// In en, this message translates to:
  /// **'Last backup'**
  String get healthBackup;

  /// No description provided for @healthFresh.
  ///
  /// In en, this message translates to:
  /// **'Fresh data (last candle)'**
  String get healthFresh;

  /// No description provided for @healthCommit.
  ///
  /// In en, this message translates to:
  /// **'Server version'**
  String get healthCommit;

  /// No description provided for @healthCron.
  ///
  /// In en, this message translates to:
  /// **'Keep-awake cron'**
  String get healthCron;

  /// No description provided for @healthChecks.
  ///
  /// In en, this message translates to:
  /// **'Checks'**
  String get healthChecks;

  /// No description provided for @healthOk.
  ///
  /// In en, this message translates to:
  /// **'OK'**
  String get healthOk;

  /// No description provided for @healthProblem.
  ///
  /// In en, this message translates to:
  /// **'Problem'**
  String get healthProblem;

  /// No description provided for @alertsTitle.
  ///
  /// In en, this message translates to:
  /// **'Alerts'**
  String get alertsTitle;

  /// No description provided for @alertsOpen.
  ///
  /// In en, this message translates to:
  /// **'Open'**
  String get alertsOpen;

  /// No description provided for @alertsResolved.
  ///
  /// In en, this message translates to:
  /// **'Fixed'**
  String get alertsResolved;

  /// No description provided for @alertsNone.
  ///
  /// In en, this message translates to:
  /// **'No alerts. All quiet.'**
  String get alertsNone;

  /// No description provided for @journalMenu.
  ///
  /// In en, this message translates to:
  /// **'Journal'**
  String get journalMenu;

  /// No description provided for @settingsTitle.
  ///
  /// In en, this message translates to:
  /// **'Settings'**
  String get settingsTitle;

  /// No description provided for @settingsLanguage.
  ///
  /// In en, this message translates to:
  /// **'Language'**
  String get settingsLanguage;

  /// No description provided for @settingsLangEn.
  ///
  /// In en, this message translates to:
  /// **'English'**
  String get settingsLangEn;

  /// No description provided for @settingsLangHi.
  ///
  /// In en, this message translates to:
  /// **'Hinglish'**
  String get settingsLangHi;

  /// No description provided for @settingsTheme.
  ///
  /// In en, this message translates to:
  /// **'Theme'**
  String get settingsTheme;

  /// No description provided for @settingsThemeDark.
  ///
  /// In en, this message translates to:
  /// **'Dark'**
  String get settingsThemeDark;

  /// No description provided for @settingsThemeLight.
  ///
  /// In en, this message translates to:
  /// **'Light'**
  String get settingsThemeLight;

  /// No description provided for @settingsThemeSystem.
  ///
  /// In en, this message translates to:
  /// **'Auto'**
  String get settingsThemeSystem;

  /// No description provided for @settingsDevice.
  ///
  /// In en, this message translates to:
  /// **'This phone'**
  String get settingsDevice;

  /// No description provided for @settingsPairedSince.
  ///
  /// In en, this message translates to:
  /// **'Paired since'**
  String get settingsPairedSince;

  /// No description provided for @settingsUnpair.
  ///
  /// In en, this message translates to:
  /// **'Unpair this phone'**
  String get settingsUnpair;

  /// No description provided for @settingsUnpairConfirm.
  ///
  /// In en, this message translates to:
  /// **'Unpair? You will need a new code from the web to pair again.'**
  String get settingsUnpairConfirm;

  /// No description provided for @settingsPrivacy.
  ///
  /// In en, this message translates to:
  /// **'Privacy policy'**
  String get settingsPrivacy;

  /// No description provided for @settingsVersion.
  ///
  /// In en, this message translates to:
  /// **'App version'**
  String get settingsVersion;

  /// No description provided for @settingsCommit.
  ///
  /// In en, this message translates to:
  /// **'Server version'**
  String get settingsCommit;

  /// No description provided for @settingsCopyDiag.
  ///
  /// In en, this message translates to:
  /// **'Copy diagnostics'**
  String get settingsCopyDiag;

  /// No description provided for @settingsCopied.
  ///
  /// In en, this message translates to:
  /// **'Copied (no secrets inside)'**
  String get settingsCopied;

  /// No description provided for @settingsSecure.
  ///
  /// In en, this message translates to:
  /// **'Block screenshots'**
  String get settingsSecure;

  /// No description provided for @settingsSecureHelp.
  ///
  /// In en, this message translates to:
  /// **'Hides the app in screenshots and the recent-apps view.'**
  String get settingsSecureHelp;

  /// No description provided for @cancel.
  ///
  /// In en, this message translates to:
  /// **'Cancel'**
  String get cancel;

  /// No description provided for @aboutTitle.
  ///
  /// In en, this message translates to:
  /// **'About'**
  String get aboutTitle;

  /// No description provided for @aboutBody.
  ///
  /// In en, this message translates to:
  /// **'SINDHU is a private research app. It shows paper-trading (simulated) results from the owner\'s own server. It cannot trade, holds no money and gives no financial advice.'**
  String get aboutBody;

  /// No description provided for @aboutPublisher.
  ///
  /// In en, this message translates to:
  /// **'SINDHU Intelligent Systems'**
  String get aboutPublisher;

  /// No description provided for @aboutLicenses.
  ///
  /// In en, this message translates to:
  /// **'Open-source licenses'**
  String get aboutLicenses;

  /// No description provided for @moreTitle.
  ///
  /// In en, this message translates to:
  /// **'More'**
  String get moreTitle;

  /// No description provided for @chartRange7d.
  ///
  /// In en, this message translates to:
  /// **'7D'**
  String get chartRange7d;

  /// No description provided for @chartRange1m.
  ///
  /// In en, this message translates to:
  /// **'1M'**
  String get chartRange1m;

  /// No description provided for @chartRange3m.
  ///
  /// In en, this message translates to:
  /// **'3M'**
  String get chartRange3m;

  /// No description provided for @chartRangeAll.
  ///
  /// In en, this message translates to:
  /// **'ALL'**
  String get chartRangeAll;

  /// No description provided for @chartSummary.
  ///
  /// In en, this message translates to:
  /// **'{name}: {count} points, latest {last}, lowest {min}, highest {max}'**
  String chartSummary(
      String name, int count, String last, String min, String max);

  /// No description provided for @demo.
  ///
  /// In en, this message translates to:
  /// **'DEMO DATA (synthetic)'**
  String get demo;

  /// No description provided for @errForbidden.
  ///
  /// In en, this message translates to:
  /// **'Not allowed. Nothing was changed.'**
  String get errForbidden;

  /// No description provided for @labwEntry.
  ///
  /// In en, this message translates to:
  /// **'5 LAB research wallets'**
  String get labwEntry;

  /// No description provided for @labwEntrySub.
  ///
  /// In en, this message translates to:
  /// **'Strategies grouped by past backtest results (paper, research only)'**
  String get labwEntrySub;

  /// No description provided for @labwTitle.
  ///
  /// In en, this message translates to:
  /// **'LAB wallets'**
  String get labwTitle;

  /// No description provided for @labwDisclaimer.
  ///
  /// In en, this message translates to:
  /// **'Research only. These groups describe past backtests; they are not evidence of future edge. Most tested strategies failed robustness checks.'**
  String get labwDisclaimer;

  /// No description provided for @labwActive.
  ///
  /// In en, this message translates to:
  /// **'Active'**
  String get labwActive;

  /// No description provided for @labwPaused.
  ///
  /// In en, this message translates to:
  /// **'Paused'**
  String get labwPaused;

  /// No description provided for @labwEmpty.
  ///
  /// In en, this message translates to:
  /// **'Empty'**
  String get labwEmpty;

  /// No description provided for @labwNoEligible.
  ///
  /// In en, this message translates to:
  /// **'No eligible strategy'**
  String get labwNoEligible;

  /// No description provided for @labwMembers.
  ///
  /// In en, this message translates to:
  /// **'{n} strategies'**
  String labwMembers(int n);

  /// No description provided for @labwEquity.
  ///
  /// In en, this message translates to:
  /// **'Paper equity'**
  String get labwEquity;

  /// No description provided for @labwPnl.
  ///
  /// In en, this message translates to:
  /// **'P&L'**
  String get labwPnl;

  /// No description provided for @labwOpen.
  ///
  /// In en, this message translates to:
  /// **'Open positions'**
  String get labwOpen;

  /// No description provided for @labwOverlap.
  ///
  /// In en, this message translates to:
  /// **'Strategies in more than one wallet'**
  String get labwOverlap;

  /// No description provided for @labwIneligible.
  ///
  /// In en, this message translates to:
  /// **'Not eligible (under 50 backtest trades)'**
  String get labwIneligible;

  /// No description provided for @labwSnapshot.
  ///
  /// In en, this message translates to:
  /// **'Frozen snapshot'**
  String get labwSnapshot;

  /// No description provided for @labwMembersTitle.
  ///
  /// In en, this message translates to:
  /// **'Members'**
  String get labwMembersTitle;

  /// No description provided for @labwEquityTitle.
  ///
  /// In en, this message translates to:
  /// **'Paper equity curve'**
  String get labwEquityTitle;

  /// No description provided for @labwEquityWaiting.
  ///
  /// In en, this message translates to:
  /// **'The curve starts after the first hourly points are recorded.'**
  String get labwEquityWaiting;

  /// No description provided for @labwWin.
  ///
  /// In en, this message translates to:
  /// **'Backtest win {v}'**
  String labwWin(String v);

  /// No description provided for @labwTrades.
  ///
  /// In en, this message translates to:
  /// **'{n} backtest trades'**
  String labwTrades(int n);

  /// No description provided for @labwNet.
  ///
  /// In en, this message translates to:
  /// **'Net {v} R'**
  String labwNet(String v);

  /// No description provided for @labwPaper.
  ///
  /// In en, this message translates to:
  /// **'Paper: {n} trades, {pnl}'**
  String labwPaper(int n, String pnl);

  /// No description provided for @labwSignalLive.
  ///
  /// In en, this message translates to:
  /// **'Live signal from the research engine'**
  String get labwSignalLive;

  /// No description provided for @labwSignalPaused.
  ///
  /// In en, this message translates to:
  /// **'Paused in the research engine (no new signals now)'**
  String get labwSignalPaused;

  /// No description provided for @labwSignalNone.
  ///
  /// In en, this message translates to:
  /// **'Backtest only: no live signal source'**
  String get labwSignalNone;

  /// No description provided for @labwPause.
  ///
  /// In en, this message translates to:
  /// **'Pause new entries'**
  String get labwPause;

  /// No description provided for @labwResume.
  ///
  /// In en, this message translates to:
  /// **'Resume'**
  String get labwResume;

  /// No description provided for @labwPauseTitle.
  ///
  /// In en, this message translates to:
  /// **'Pause {id}?'**
  String labwPauseTitle(String id);

  /// No description provided for @labwResumeTitle.
  ///
  /// In en, this message translates to:
  /// **'Resume {id}?'**
  String labwResumeTitle(String id);

  /// No description provided for @labwPauseBody.
  ///
  /// In en, this message translates to:
  /// **'This wallet will not open new paper positions. Open positions still close normally. MAIN and its forward test are not touched.'**
  String get labwPauseBody;

  /// No description provided for @labwResumeBody.
  ///
  /// In en, this message translates to:
  /// **'This wallet will mirror new research signals again. Paper only.'**
  String get labwResumeBody;

  /// No description provided for @labwPausedOk.
  ///
  /// In en, this message translates to:
  /// **'{id} paused.'**
  String labwPausedOk(String id);

  /// No description provided for @labwResumedOk.
  ///
  /// In en, this message translates to:
  /// **'{id} running again.'**
  String labwResumedOk(String id);

  /// No description provided for @labwTradesTitle.
  ///
  /// In en, this message translates to:
  /// **'Closed paper trades'**
  String get labwTradesTitle;

  /// No description provided for @labwNoTrades.
  ///
  /// In en, this message translates to:
  /// **'No closed paper trades yet.'**
  String get labwNoTrades;

  /// No description provided for @labwLoadMore.
  ///
  /// In en, this message translates to:
  /// **'Load more'**
  String get labwLoadMore;

  /// No description provided for @controlFailed.
  ///
  /// In en, this message translates to:
  /// **'Not done: {why}'**
  String controlFailed(String why);

  /// No description provided for @lockTitle.
  ///
  /// In en, this message translates to:
  /// **'Enter your PIN'**
  String get lockTitle;

  /// No description provided for @lockSubtitle.
  ///
  /// In en, this message translates to:
  /// **'SINDHU is locked'**
  String get lockSubtitle;

  /// No description provided for @lockDigits.
  ///
  /// In en, this message translates to:
  /// **'{n} of {total} digits entered'**
  String lockDigits(int n, int total);

  /// No description provided for @lockBackspace.
  ///
  /// In en, this message translates to:
  /// **'Delete last digit'**
  String get lockBackspace;

  /// No description provided for @lockLockedOut.
  ///
  /// In en, this message translates to:
  /// **'Too many wrong PINs. Try again in {time}.'**
  String lockLockedOut(String time);

  /// No description provided for @lockUseBiometric.
  ///
  /// In en, this message translates to:
  /// **'Use fingerprint'**
  String get lockUseBiometric;

  /// No description provided for @lockBiometricReason.
  ///
  /// In en, this message translates to:
  /// **'Unlock SINDHU'**
  String get lockBiometricReason;

  /// No description provided for @lockWrong.
  ///
  /// In en, this message translates to:
  /// **'Wrong PIN. {left} tries left before a pause.'**
  String lockWrong(int left);

  /// No description provided for @lockSetTitle.
  ///
  /// In en, this message translates to:
  /// **'Choose a 6-digit PIN'**
  String get lockSetTitle;

  /// No description provided for @lockConfirmTitle.
  ///
  /// In en, this message translates to:
  /// **'Type the PIN again'**
  String get lockConfirmTitle;

  /// No description provided for @lockSetHelp.
  ///
  /// In en, this message translates to:
  /// **'The PIN stays on this phone only (stored as a hash). Do not use your bank PIN.'**
  String get lockSetHelp;

  /// No description provided for @lockMismatch.
  ///
  /// In en, this message translates to:
  /// **'The two PINs were different. Start again.'**
  String get lockMismatch;

  /// No description provided for @lockNeedPin.
  ///
  /// In en, this message translates to:
  /// **'Set an app PIN first (Settings).'**
  String get lockNeedPin;

  /// No description provided for @lockConfirmOwner.
  ///
  /// In en, this message translates to:
  /// **'Confirm it is you'**
  String get lockConfirmOwner;

  /// No description provided for @lockConfirmOwnerHelp.
  ///
  /// In en, this message translates to:
  /// **'Owner actions always need a fresh PIN or fingerprint.'**
  String get lockConfirmOwnerHelp;

  /// No description provided for @lockPinChanged.
  ///
  /// In en, this message translates to:
  /// **'PIN changed.'**
  String get lockPinChanged;

  /// No description provided for @lockSettingsTitle.
  ///
  /// In en, this message translates to:
  /// **'App lock'**
  String get lockSettingsTitle;

  /// No description provided for @lockSettingsHelp.
  ///
  /// In en, this message translates to:
  /// **'Locks when the app starts and after 60 seconds in the background. Works offline.'**
  String get lockSettingsHelp;

  /// No description provided for @lockChangePin.
  ///
  /// In en, this message translates to:
  /// **'Change PIN'**
  String get lockChangePin;

  /// No description provided for @lockBiometric.
  ///
  /// In en, this message translates to:
  /// **'Fingerprint unlock'**
  String get lockBiometric;

  /// No description provided for @lockBiometricHelp.
  ///
  /// In en, this message translates to:
  /// **'Optional. The PIN always works too.'**
  String get lockBiometricHelp;

  /// No description provided for @lockBiometricMissing.
  ///
  /// In en, this message translates to:
  /// **'No fingerprint is set up on this phone.'**
  String get lockBiometricMissing;

  /// No description provided for @lockNow.
  ///
  /// In en, this message translates to:
  /// **'Lock now'**
  String get lockNow;

  /// No description provided for @lockAuto.
  ///
  /// In en, this message translates to:
  /// **'Auto-lock'**
  String get lockAuto;

  /// No description provided for @lockAutoValue.
  ///
  /// In en, this message translates to:
  /// **'after {s} s in background'**
  String lockAutoValue(int s);

  /// No description provided for @updateTitle.
  ///
  /// In en, this message translates to:
  /// **'Updates'**
  String get updateTitle;

  /// No description provided for @updateThis.
  ///
  /// In en, this message translates to:
  /// **'This app'**
  String get updateThis;

  /// No description provided for @updateLatest.
  ///
  /// In en, this message translates to:
  /// **'Latest'**
  String get updateLatest;

  /// No description provided for @updateChecked.
  ///
  /// In en, this message translates to:
  /// **'Last checked'**
  String get updateChecked;

  /// No description provided for @updateNone.
  ///
  /// In en, this message translates to:
  /// **'You have the latest version.'**
  String get updateNone;

  /// No description provided for @updateAvailable.
  ///
  /// In en, this message translates to:
  /// **'Update available: {latest} (you have {current}). See INSTALL_ON_PHONE.'**
  String updateAvailable(String latest, String current);

  /// No description provided for @updateDismiss.
  ///
  /// In en, this message translates to:
  /// **'Hide'**
  String get updateDismiss;

  /// No description provided for @updateCheckNow.
  ///
  /// In en, this message translates to:
  /// **'Check for updates'**
  String get updateCheckNow;

  /// No description provided for @updateNeededTitle.
  ///
  /// In en, this message translates to:
  /// **'Update needed'**
  String get updateNeededTitle;

  /// No description provided for @updateNeededBody.
  ///
  /// In en, this message translates to:
  /// **'This app ({current}) is older than the oldest supported version ({min}). Install version {latest} from the release folder.'**
  String updateNeededBody(String current, String min, String latest);

  /// No description provided for @pushTitle.
  ///
  /// In en, this message translates to:
  /// **'Push notifications'**
  String get pushTitle;

  /// No description provided for @pushOff.
  ///
  /// In en, this message translates to:
  /// **'Off. Needs the owner Firebase setup first (OWNER_TODO). Telegram alerts keep working.'**
  String get pushOff;

  /// No description provided for @pushOn.
  ///
  /// In en, this message translates to:
  /// **'On: health alerts and the daily 08:00 PKT All OK.'**
  String get pushOn;

  /// No description provided for @gAlarm.
  ///
  /// In en, this message translates to:
  /// **'ALARM'**
  String get gAlarm;

  /// No description provided for @gAlertSettings.
  ///
  /// In en, this message translates to:
  /// **'Quiet hours & alerts'**
  String get gAlertSettings;

  /// No description provided for @gAll.
  ///
  /// In en, this message translates to:
  /// **'All'**
  String get gAll;

  /// No description provided for @gAvgCorr.
  ///
  /// In en, this message translates to:
  /// **'Average correlation'**
  String get gAvgCorr;

  /// No description provided for @gBackup.
  ///
  /// In en, this message translates to:
  /// **'Backup status'**
  String get gBackup;

  /// No description provided for @gBreakers.
  ///
  /// In en, this message translates to:
  /// **'Circuit breakers'**
  String get gBreakers;

  /// No description provided for @gBtcMaxDd.
  ///
  /// In en, this message translates to:
  /// **'BTC max drawdown'**
  String get gBtcMaxDd;

  /// No description provided for @gBtcReturn.
  ///
  /// In en, this message translates to:
  /// **'BTC buy-and-hold'**
  String get gBtcReturn;

  /// No description provided for @gChanges.
  ///
  /// In en, this message translates to:
  /// **'What changed?'**
  String get gChanges;

  /// No description provided for @gCommit.
  ///
  /// In en, this message translates to:
  /// **'Code commit'**
  String get gCommit;

  /// No description provided for @gCompare.
  ///
  /// In en, this message translates to:
  /// **'Compare'**
  String get gCompare;

  /// No description provided for @gCompareSub.
  ///
  /// In en, this message translates to:
  /// **'Two wallets or strategies side by side'**
  String get gCompareSub;

  /// No description provided for @gConfigId.
  ///
  /// In en, this message translates to:
  /// **'Config id'**
  String get gConfigId;

  /// No description provided for @gDaily.
  ///
  /// In en, this message translates to:
  /// **'Daily'**
  String get gDaily;

  /// No description provided for @gDailyStop.
  ///
  /// In en, this message translates to:
  /// **'daily stop'**
  String get gDailyStop;

  /// No description provided for @gDataAlerts.
  ///
  /// In en, this message translates to:
  /// **'Price-data alerts'**
  String get gDataAlerts;

  /// No description provided for @gDataOk.
  ///
  /// In en, this message translates to:
  /// **'Price data looks healthy.'**
  String get gDataOk;

  /// No description provided for @gDataQuality.
  ///
  /// In en, this message translates to:
  /// **'Data quality'**
  String get gDataQuality;

  /// No description provided for @gDd.
  ///
  /// In en, this message translates to:
  /// **'DD'**
  String get gDd;

  /// No description provided for @gDecay.
  ///
  /// In en, this message translates to:
  /// **'Decay monitor'**
  String get gDecay;

  /// No description provided for @gDecayAlerts.
  ///
  /// In en, this message translates to:
  /// **'Decay alerts'**
  String get gDecayAlerts;

  /// No description provided for @gDecayNone.
  ///
  /// In en, this message translates to:
  /// **'No strategy has enough paper trades to judge yet.'**
  String get gDecayNone;

  /// No description provided for @gEdit.
  ///
  /// In en, this message translates to:
  /// **'Edit'**
  String get gEdit;

  /// No description provided for @gEmergencyOn.
  ///
  /// In en, this message translates to:
  /// **'LAB emergency stop is ON: no new LAB entries.'**
  String get gEmergencyOn;

  /// No description provided for @gEquityCurve.
  ///
  /// In en, this message translates to:
  /// **'Equity curve (backtest, after costs)'**
  String get gEquityCurve;

  /// No description provided for @gExpertHelp.
  ///
  /// In en, this message translates to:
  /// **'Show every section on Home (strategies, latest events, all traffic lights).'**
  String get gExpertHelp;

  /// No description provided for @gExpertMode.
  ///
  /// In en, this message translates to:
  /// **'Expert mode'**
  String get gExpertMode;

  /// No description provided for @gExportCsv.
  ///
  /// In en, this message translates to:
  /// **'CSV'**
  String get gExportCsv;

  /// No description provided for @gExportFailed.
  ///
  /// In en, this message translates to:
  /// **'Export failed. Try again.'**
  String get gExportFailed;

  /// No description provided for @gExportPdf.
  ///
  /// In en, this message translates to:
  /// **'PDF'**
  String get gExportPdf;

  /// No description provided for @gFavHint.
  ///
  /// In en, this message translates to:
  /// **'Pin the screens you use most (Edit).'**
  String get gFavHint;

  /// No description provided for @gFavourites.
  ///
  /// In en, this message translates to:
  /// **'Favourites'**
  String get gFavourites;

  /// No description provided for @gFeeDrag.
  ///
  /// In en, this message translates to:
  /// **'Fee drag'**
  String get gFeeDrag;

  /// No description provided for @gFolds.
  ///
  /// In en, this message translates to:
  /// **'Walk-forward folds'**
  String get gFolds;

  /// No description provided for @gForward.
  ///
  /// In en, this message translates to:
  /// **'S-A-vt forward test'**
  String get gForward;

  /// No description provided for @gForwardEarly.
  ///
  /// In en, this message translates to:
  /// **'The forward test has just started; the chart appears after a few days.'**
  String get gForwardEarly;

  /// No description provided for @gForwardSub.
  ///
  /// In en, this message translates to:
  /// **'Days left, equity and drawdown vs BTC'**
  String get gForwardSub;

  /// No description provided for @gForwardTrades.
  ///
  /// In en, this message translates to:
  /// **'Forward paper trades'**
  String get gForwardTrades;

  /// No description provided for @gFrom.
  ///
  /// In en, this message translates to:
  /// **'From'**
  String get gFrom;

  /// No description provided for @gFrozenSettings.
  ///
  /// In en, this message translates to:
  /// **'Frozen settings'**
  String get gFrozenSettings;

  /// No description provided for @gGlossary.
  ///
  /// In en, this message translates to:
  /// **'Glossary (School mode)'**
  String get gGlossary;

  /// No description provided for @gGrossNet.
  ///
  /// In en, this message translates to:
  /// **'Gross / net (R4 costs)'**
  String get gGrossNet;

  /// No description provided for @gHealthCard.
  ///
  /// In en, this message translates to:
  /// **'Strategy health card'**
  String get gHealthCard;

  /// No description provided for @gHealthCards.
  ///
  /// In en, this message translates to:
  /// **'Strategy health cards'**
  String get gHealthCards;

  /// No description provided for @gHealthCardsSub.
  ///
  /// In en, this message translates to:
  /// **'Verdict, why, DSR, fee drag for every strategy'**
  String get gHealthCardsSub;

  /// No description provided for @gHelp.
  ///
  /// In en, this message translates to:
  /// **'Help & FAQ'**
  String get gHelp;

  /// No description provided for @gHelpOffline.
  ///
  /// In en, this message translates to:
  /// **'This help works offline.'**
  String get gHelpOffline;

  /// No description provided for @gIntegrity.
  ///
  /// In en, this message translates to:
  /// **'Research integrity'**
  String get gIntegrity;

  /// No description provided for @gIntegritySub.
  ///
  /// In en, this message translates to:
  /// **'42 strategies through DSR, PBO, walk-forward and strict costs'**
  String get gIntegritySub;

  /// No description provided for @gLabDailyLoss.
  ///
  /// In en, this message translates to:
  /// **'LAB daily loss limit'**
  String get gLabDailyLoss;

  /// No description provided for @gLastBackup.
  ///
  /// In en, this message translates to:
  /// **'Last backup'**
  String get gLastBackup;

  /// No description provided for @gLastDrill.
  ///
  /// In en, this message translates to:
  /// **'Last restore drill'**
  String get gLastDrill;

  /// No description provided for @gLastTrades.
  ///
  /// In en, this message translates to:
  /// **'Last backtest trades'**
  String get gLastTrades;

  /// No description provided for @gLedger.
  ///
  /// In en, this message translates to:
  /// **'Experiments ledger'**
  String get gLedger;

  /// No description provided for @gLedgerIds.
  ///
  /// In en, this message translates to:
  /// **'Ledger rows'**
  String get gLedgerIds;

  /// No description provided for @gLedgerSub.
  ///
  /// In en, this message translates to:
  /// **'Every research run with commit, config, data window, costs'**
  String get gLedgerSub;

  /// No description provided for @gLibraryPbo.
  ///
  /// In en, this message translates to:
  /// **'Library PBO'**
  String get gLibraryPbo;

  /// No description provided for @gListen.
  ///
  /// In en, this message translates to:
  /// **'Listen'**
  String get gListen;

  /// No description provided for @gMaxDd.
  ///
  /// In en, this message translates to:
  /// **'Max drawdown'**
  String get gMaxDd;

  /// No description provided for @gNext.
  ///
  /// In en, this message translates to:
  /// **'Next'**
  String get gNext;

  /// No description provided for @gNextSlide.
  ///
  /// In en, this message translates to:
  /// **'Next'**
  String get gNextSlide;

  /// No description provided for @gNo.
  ///
  /// In en, this message translates to:
  /// **'No'**
  String get gNo;

  /// No description provided for @gNoChanges.
  ///
  /// In en, this message translates to:
  /// **'Nothing changed since your last visit.'**
  String get gNoChanges;

  /// No description provided for @gNoResults.
  ///
  /// In en, this message translates to:
  /// **'No results.'**
  String get gNoResults;

  /// No description provided for @gNotYet.
  ///
  /// In en, this message translates to:
  /// **'not yet'**
  String get gNotYet;

  /// No description provided for @gNote.
  ///
  /// In en, this message translates to:
  /// **'Note'**
  String get gNote;

  /// No description provided for @gOff.
  ///
  /// In en, this message translates to:
  /// **'Off'**
  String get gOff;

  /// No description provided for @gOk.
  ///
  /// In en, this message translates to:
  /// **'OK'**
  String get gOk;

  /// No description provided for @gOpenCard.
  ///
  /// In en, this message translates to:
  /// **'Open health card'**
  String get gOpenCard;

  /// No description provided for @gPlainSummary.
  ///
  /// In en, this message translates to:
  /// **'Plain summary'**
  String get gPlainSummary;

  /// No description provided for @gPortfolio.
  ///
  /// In en, this message translates to:
  /// **'Portfolio risk (shadow)'**
  String get gPortfolio;

  /// No description provided for @gPrereg.
  ///
  /// In en, this message translates to:
  /// **'Pre-registered S43 / S44'**
  String get gPrereg;

  /// No description provided for @gPreregSub.
  ///
  /// In en, this message translates to:
  /// **'Rules written before the data was run; one run each'**
  String get gPreregSub;

  /// No description provided for @gPrev.
  ///
  /// In en, this message translates to:
  /// **'Previous'**
  String get gPrev;

  /// No description provided for @gQuietHours.
  ///
  /// In en, this message translates to:
  /// **'Quiet hours (PKT)'**
  String get gQuietHours;

  /// No description provided for @gQuietNote.
  ///
  /// In en, this message translates to:
  /// **'During quiet hours research alerts wait and arrive together afterwards. MAIN\'s own safety alerts are not affected.'**
  String get gQuietNote;

  /// No description provided for @gReadOnly.
  ///
  /// In en, this message translates to:
  /// **'Read-only. Nothing here changes a strategy, MAIN or LAB.'**
  String get gReadOnly;

  /// No description provided for @gReadiness.
  ///
  /// In en, this message translates to:
  /// **'Live-readiness scorecard'**
  String get gReadiness;

  /// No description provided for @gReadinessSub.
  ///
  /// In en, this message translates to:
  /// **'Checklist per strategy; never enables real money'**
  String get gReadinessSub;

  /// No description provided for @gReasons.
  ///
  /// In en, this message translates to:
  /// **'reasons'**
  String get gReasons;

  /// No description provided for @gRecords.
  ///
  /// In en, this message translates to:
  /// **'Tracker records'**
  String get gRecords;

  /// No description provided for @gReportOnly.
  ///
  /// In en, this message translates to:
  /// **'Report only: no verdict, config, MAIN or LAB row was changed.'**
  String get gReportOnly;

  /// No description provided for @gResearchHub.
  ///
  /// In en, this message translates to:
  /// **'Research hub'**
  String get gResearchHub;

  /// No description provided for @gResearchHubSub.
  ///
  /// In en, this message translates to:
  /// **'Integrity, pre-registered tests, forward test, readiness, risk'**
  String get gResearchHubSub;

  /// No description provided for @gResearchOnly.
  ///
  /// In en, this message translates to:
  /// **'Research only. Paper trading, no real money.'**
  String get gResearchOnly;

  /// No description provided for @gRetries.
  ///
  /// In en, this message translates to:
  /// **'Retry attempts'**
  String get gRetries;

  /// No description provided for @gReturn.
  ///
  /// In en, this message translates to:
  /// **'S-A-vt return'**
  String get gReturn;

  /// No description provided for @gRisk.
  ///
  /// In en, this message translates to:
  /// **'Risk & monitoring'**
  String get gRisk;

  /// No description provided for @gRiskSub.
  ///
  /// In en, this message translates to:
  /// **'Breakers, decay, weather, portfolio, data'**
  String get gRiskSub;

  /// No description provided for @gS43.
  ///
  /// In en, this message translates to:
  /// **'S43 relative-strength rotation'**
  String get gS43;

  /// No description provided for @gS44.
  ///
  /// In en, this message translates to:
  /// **'S44 dip-in-uptrend'**
  String get gS44;

  /// No description provided for @gSave.
  ///
  /// In en, this message translates to:
  /// **'Save'**
  String get gSave;

  /// No description provided for @gSearch.
  ///
  /// In en, this message translates to:
  /// **'Search'**
  String get gSearch;

  /// No description provided for @gSearchHelp.
  ///
  /// In en, this message translates to:
  /// **'Search strategies, wallets, trades, screens, glossary and help.'**
  String get gSearchHelp;

  /// No description provided for @gSearchHint.
  ///
  /// In en, this message translates to:
  /// **'Search...'**
  String get gSearchHint;

  /// No description provided for @gSeed.
  ///
  /// In en, this message translates to:
  /// **'Seed'**
  String get gSeed;

  /// No description provided for @gShadow.
  ///
  /// In en, this message translates to:
  /// **'shadow'**
  String get gShadow;

  /// No description provided for @gShowExpert.
  ///
  /// In en, this message translates to:
  /// **'Show more (expert mode)'**
  String get gShowExpert;

  /// No description provided for @gSignals.
  ///
  /// In en, this message translates to:
  /// **'Market data signals (research)'**
  String get gSignals;

  /// No description provided for @gSize.
  ///
  /// In en, this message translates to:
  /// **'Size'**
  String get gSize;

  /// No description provided for @gSkip.
  ///
  /// In en, this message translates to:
  /// **'Skip'**
  String get gSkip;

  /// No description provided for @gStart.
  ///
  /// In en, this message translates to:
  /// **'Start'**
  String get gStart;

  /// No description provided for @gStop.
  ///
  /// In en, this message translates to:
  /// **'Stop'**
  String get gStop;

  /// No description provided for @gSummary.
  ///
  /// In en, this message translates to:
  /// **'Daily / weekly summary'**
  String get gSummary;

  /// No description provided for @gSurvivorship.
  ///
  /// In en, this message translates to:
  /// **'Survivorship risk'**
  String get gSurvivorship;

  /// No description provided for @gTables.
  ///
  /// In en, this message translates to:
  /// **'Tables checked'**
  String get gTables;

  /// No description provided for @gTo.
  ///
  /// In en, this message translates to:
  /// **'To'**
  String get gTo;

  /// No description provided for @gToday.
  ///
  /// In en, this message translates to:
  /// **'Aaj ka haal'**
  String get gToday;

  /// No description provided for @gTour1T.
  ///
  /// In en, this message translates to:
  /// **'Welcome to SINDHU'**
  String get gTour1T;

  /// No description provided for @gTour1B.
  ///
  /// In en, this message translates to:
  /// **'A paper-trading research system. It watches, tests and learns. No real money, no orders.'**
  String get gTour1B;

  /// No description provided for @gTour2T.
  ///
  /// In en, this message translates to:
  /// **'Wallets'**
  String get gTour2T;

  /// No description provided for @gTour2B.
  ///
  /// In en, this message translates to:
  /// **'MAIN is the strict paper wallet. LAB wallets group old strategies for research.'**
  String get gTour2B;

  /// No description provided for @gTour3T.
  ///
  /// In en, this message translates to:
  /// **'Research you can trust'**
  String get gTour3T;

  /// No description provided for @gTour3B.
  ///
  /// In en, this message translates to:
  /// **'Rules are written down before tests. Luck and overfitting are measured. Failures are shown plainly.'**
  String get gTour3B;

  /// No description provided for @gTour4T.
  ///
  /// In en, this message translates to:
  /// **'The forward test'**
  String get gTour4T;

  /// No description provided for @gTour4B.
  ///
  /// In en, this message translates to:
  /// **'S-A-vt runs on new days until 2027-02-15. Home shows the days left.'**
  String get gTour4B;

  /// No description provided for @gTour5T.
  ///
  /// In en, this message translates to:
  /// **'Your phone, your lock'**
  String get gTour5T;

  /// No description provided for @gTour5B.
  ///
  /// In en, this message translates to:
  /// **'Set a PIN in Settings. Tap ? next to any number to see what it means.'**
  String get gTour5B;

  /// No description provided for @gTourAgain.
  ///
  /// In en, this message translates to:
  /// **'Show the tour again'**
  String get gTourAgain;

  /// No description provided for @gTrades.
  ///
  /// In en, this message translates to:
  /// **'Trades'**
  String get gTrades;

  /// No description provided for @gTrials.
  ///
  /// In en, this message translates to:
  /// **'Trials counted'**
  String get gTrials;

  /// No description provided for @gVoiceUnavailable.
  ///
  /// In en, this message translates to:
  /// **'Voice is not available on this phone.'**
  String get gVoiceUnavailable;

  /// No description provided for @gVsBtc.
  ///
  /// In en, this message translates to:
  /// **'S-A-vt vs BTC buy-and-hold'**
  String get gVsBtc;

  /// No description provided for @gWeather.
  ///
  /// In en, this message translates to:
  /// **'Market weather'**
  String get gWeather;

  /// No description provided for @gWeekly.
  ///
  /// In en, this message translates to:
  /// **'Weekly'**
  String get gWeekly;

  /// No description provided for @gWf70.
  ///
  /// In en, this message translates to:
  /// **'Positive in 70 %+ of folds'**
  String get gWf70;

  /// No description provided for @gWfPositive.
  ///
  /// In en, this message translates to:
  /// **'Positive folds'**
  String get gWfPositive;

  /// No description provided for @gWhen.
  ///
  /// In en, this message translates to:
  /// **'When'**
  String get gWhen;

  /// No description provided for @gWindow.
  ///
  /// In en, this message translates to:
  /// **'Data window'**
  String get gWindow;

  /// No description provided for @gYes.
  ///
  /// In en, this message translates to:
  /// **'Yes'**
  String get gYes;

  /// No description provided for @gExplain.
  ///
  /// In en, this message translates to:
  /// **'What is this?'**
  String get gExplain;

  /// No description provided for @gIntegrityLine.
  ///
  /// In en, this message translates to:
  /// **'{pass} of {n} strategies pass the luck test (DSR). After strict costs {net} are net positive; before costs {gross} were positive.'**
  String gIntegrityLine(int pass, int n, int net, int gross);

  /// No description provided for @gPreregIntro.
  ///
  /// In en, this message translates to:
  /// **'Both strategies were written down (commit {commit}) before any data was run. One run each. Results are shown as they came out.'**
  String gPreregIntro(String commit);

  /// No description provided for @gDaysLeft.
  ///
  /// In en, this message translates to:
  /// **'{n} days left'**
  String gDaysLeft(int n);

  /// No description provided for @gDecision.
  ///
  /// In en, this message translates to:
  /// **'Decision date {date}'**
  String gDecision(String date);

  /// No description provided for @gReadyCount.
  ///
  /// In en, this message translates to:
  /// **'{ready} of {total} READY'**
  String gReadyCount(int ready, int total);

  /// No description provided for @gWouldDo.
  ///
  /// In en, this message translates to:
  /// **'Would trigger (shadow only): {what}'**
  String gWouldDo(String what);

  /// No description provided for @gChangesSince.
  ///
  /// In en, this message translates to:
  /// **'Since {time}'**
  String gChangesSince(String time);

  /// No description provided for @gQuietRange.
  ///
  /// In en, this message translates to:
  /// **'{start}:00 to {end}:00 PKT'**
  String gQuietRange(int start, int end);

  /// No description provided for @zEdgeTitle.
  ///
  /// In en, this message translates to:
  /// **'Edge status'**
  String get zEdgeTitle;

  /// No description provided for @zPass.
  ///
  /// In en, this message translates to:
  /// **'Pass strategies'**
  String get zPass;

  /// No description provided for @zForwardDay.
  ///
  /// In en, this message translates to:
  /// **'Forward test: day {day}/{total}'**
  String zForwardDay(int day, int total);

  /// No description provided for @zLabAfterFees.
  ///
  /// In en, this message translates to:
  /// **'LAB (after fees)'**
  String get zLabAfterFees;

  /// No description provided for @zVsBtc.
  ///
  /// In en, this message translates to:
  /// **'vs BTC {v}'**
  String zVsBtc(String v);

  /// No description provided for @zPerfTitle.
  ///
  /// In en, this message translates to:
  /// **'Performance (after fees)'**
  String get zPerfTitle;

  /// No description provided for @zToday.
  ///
  /// In en, this message translates to:
  /// **'Today'**
  String get zToday;

  /// No description provided for @zYesterday.
  ///
  /// In en, this message translates to:
  /// **'Yesterday'**
  String get zYesterday;

  /// No description provided for @z7d.
  ///
  /// In en, this message translates to:
  /// **'7 days'**
  String get z7d;

  /// No description provided for @z15d.
  ///
  /// In en, this message translates to:
  /// **'15 days'**
  String get z15d;

  /// No description provided for @z1m.
  ///
  /// In en, this message translates to:
  /// **'1 month'**
  String get z1m;

  /// No description provided for @zFew.
  ///
  /// In en, this message translates to:
  /// **'Too little data: not reliable'**
  String get zFew;

  /// No description provided for @zSeparate.
  ///
  /// In en, this message translates to:
  /// **'MAIN, LAB and the forward test are always separate. All numbers after fees. Paper only.'**
  String get zSeparate;

  /// No description provided for @zTradesLine.
  ///
  /// In en, this message translates to:
  /// **'{n} trades · win {win} · RR {rr} · PF {pf}'**
  String zTradesLine(int n, String win, String rr, String pf);

  /// No description provided for @zPrevDelta.
  ///
  /// In en, this message translates to:
  /// **'{d} vs previous period'**
  String zPrevDelta(String d);

  /// No description provided for @zPerWallet.
  ///
  /// In en, this message translates to:
  /// **'Each LAB wallet'**
  String get zPerWallet;

  /// No description provided for @zScorecard.
  ///
  /// In en, this message translates to:
  /// **'Scorecard'**
  String get zScorecard;

  /// No description provided for @zScorecardSub.
  ///
  /// In en, this message translates to:
  /// **'Every strategy before and after fees (report only)'**
  String get zScorecardSub;

  /// No description provided for @zScorecardNote.
  ///
  /// In en, this message translates to:
  /// **'Report only: this never changes MAIN.'**
  String get zScorecardNote;

  /// No description provided for @zPassOf.
  ///
  /// In en, this message translates to:
  /// **'Pass: {p} / {t}'**
  String zPassOf(int p, int t);

  /// No description provided for @zDailyGroup.
  ///
  /// In en, this message translates to:
  /// **'Daily allocation (S-A-vt, S43, S44)'**
  String get zDailyGroup;

  /// No description provided for @zLibraryGroup.
  ///
  /// In en, this message translates to:
  /// **'42 library strategies'**
  String get zLibraryGroup;

  /// No description provided for @zBeforeAfter.
  ///
  /// In en, this message translates to:
  /// **'before {b} → after {a}'**
  String zBeforeAfter(String b, String a);

  /// No description provided for @zFeeKillers.
  ///
  /// In en, this message translates to:
  /// **'Fee-killers'**
  String get zFeeKillers;

  /// No description provided for @zFeeKillersSub.
  ///
  /// In en, this message translates to:
  /// **'Positive before fees, negative after'**
  String get zFeeKillersSub;

  /// No description provided for @zLeaderboard.
  ///
  /// In en, this message translates to:
  /// **'Leaderboard'**
  String get zLeaderboard;

  /// No description provided for @zLeaderboardSub.
  ///
  /// In en, this message translates to:
  /// **'Paper trades 7 / 30 / 90 days (not advice)'**
  String get zLeaderboardSub;

  /// No description provided for @zNotAdvice.
  ///
  /// In en, this message translates to:
  /// **'What happened in paper trading. Not a recommendation.'**
  String get zNotAdvice;

  /// No description provided for @zHeatmap.
  ///
  /// In en, this message translates to:
  /// **'Monthly heatmap'**
  String get zHeatmap;

  /// No description provided for @zHeatmapSub.
  ///
  /// In en, this message translates to:
  /// **'Each wallet\'s month after fees, streaks'**
  String get zHeatmapSub;

  /// No description provided for @zStreaks.
  ///
  /// In en, this message translates to:
  /// **'Longest win {w} · loss {l}'**
  String zStreaks(int w, int l);

  /// No description provided for @zAlertsTitle.
  ///
  /// In en, this message translates to:
  /// **'Alerts & Errors'**
  String get zAlertsTitle;

  /// No description provided for @zAlertsSub.
  ///
  /// In en, this message translates to:
  /// **'Alerts, errors, catch-ups, decay, breakers'**
  String get zAlertsSub;

  /// No description provided for @zAll.
  ///
  /// In en, this message translates to:
  /// **'All'**
  String get zAll;

  /// No description provided for @zReplay.
  ///
  /// In en, this message translates to:
  /// **'Trade replay'**
  String get zReplay;

  /// No description provided for @zEntry.
  ///
  /// In en, this message translates to:
  /// **'Entry'**
  String get zEntry;

  /// No description provided for @zExit.
  ///
  /// In en, this message translates to:
  /// **'Exit'**
  String get zExit;

  /// No description provided for @zStopTarget.
  ///
  /// In en, this message translates to:
  /// **'Stop / target'**
  String get zStopTarget;

  /// No description provided for @zWhyOpen.
  ///
  /// In en, this message translates to:
  /// **'Why opened'**
  String get zWhyOpen;

  /// No description provided for @zWhyClose.
  ///
  /// In en, this message translates to:
  /// **'Why closed'**
  String get zWhyClose;

  /// No description provided for @zNoCandles.
  ///
  /// In en, this message translates to:
  /// **'No candles from the exchange; trade details below.'**
  String get zNoCandles;

  /// No description provided for @zCustomLab.
  ///
  /// In en, this message translates to:
  /// **'Custom LAB wallets'**
  String get zCustomLab;

  /// No description provided for @zCustomLabSub.
  ///
  /// In en, this message translates to:
  /// **'Your own experiment wallets (paper)'**
  String get zCustomLabSub;

  /// No description provided for @zNoCustom.
  ///
  /// In en, this message translates to:
  /// **'No custom LAB wallet yet.'**
  String get zNoCustom;

  /// No description provided for @zNewLab.
  ///
  /// In en, this message translates to:
  /// **'New LAB wallet'**
  String get zNewLab;

  /// No description provided for @zLabWarning.
  ///
  /// In en, this message translates to:
  /// **'LAB = experiment. These strategies did not pass validation. Results prove nothing. MAIN is not affected.'**
  String get zLabWarning;

  /// No description provided for @zName.
  ///
  /// In en, this message translates to:
  /// **'Name (3-40: letters, numbers, - _)'**
  String get zName;

  /// No description provided for @zBalance.
  ///
  /// In en, this message translates to:
  /// **'Starting balance (USD, paper, 10-10000)'**
  String get zBalance;

  /// No description provided for @zPickStrategies.
  ///
  /// In en, this message translates to:
  /// **'Strategies ({n} chosen)'**
  String zPickStrategies(int n);

  /// No description provided for @zSearch.
  ///
  /// In en, this message translates to:
  /// **'Search strategies'**
  String get zSearch;

  /// No description provided for @zCreate.
  ///
  /// In en, this message translates to:
  /// **'Create LAB wallet'**
  String get zCreate;

  /// No description provided for @zCreateConfirm.
  ///
  /// In en, this message translates to:
  /// **'Create {name} with {bal} USD (paper) and {n} strategies?'**
  String zCreateConfirm(String name, String bal, int n);

  /// No description provided for @zCreated.
  ///
  /// In en, this message translates to:
  /// **'LAB wallet created.'**
  String get zCreated;

  /// No description provided for @zErrName.
  ///
  /// In en, this message translates to:
  /// **'Name: 3-40 letters, numbers, - or _ (no spaces, not MAIN / LAB-1..5).'**
  String get zErrName;

  /// No description provided for @zErrBalance.
  ///
  /// In en, this message translates to:
  /// **'Starting balance must be 10-10000 USD.'**
  String get zErrBalance;

  /// No description provided for @zErrStrategies.
  ///
  /// In en, this message translates to:
  /// **'Pick at least 1 strategy.'**
  String get zErrStrategies;

  /// No description provided for @zStrategiesTitle.
  ///
  /// In en, this message translates to:
  /// **'Strategies in this wallet'**
  String get zStrategiesTitle;

  /// No description provided for @zStActive.
  ///
  /// In en, this message translates to:
  /// **'Active'**
  String get zStActive;

  /// No description provided for @zStManual.
  ///
  /// In en, this message translates to:
  /// **'Manually paused'**
  String get zStManual;

  /// No description provided for @zStDecay.
  ///
  /// In en, this message translates to:
  /// **'Auto-paused by decay monitor'**
  String get zStDecay;

  /// No description provided for @zPauseStrategy.
  ///
  /// In en, this message translates to:
  /// **'Pause this strategy in {id}?'**
  String zPauseStrategy(String id);

  /// No description provided for @zResumeStrategy.
  ///
  /// In en, this message translates to:
  /// **'Resume this strategy in {id}?'**
  String zResumeStrategy(String id);

  /// No description provided for @zPauseStrategyBody.
  ///
  /// In en, this message translates to:
  /// **'New paper entries of this strategy stop in this wallet. Open trades close normally.'**
  String get zPauseStrategyBody;

  /// No description provided for @zDecayResumeBody.
  ///
  /// In en, this message translates to:
  /// **'The decay monitor paused it: {why}. Resuming removes this pause for ALL LAB wallets. Sure?'**
  String zDecayResumeBody(String why);

  /// No description provided for @zDone.
  ///
  /// In en, this message translates to:
  /// **'Done. Recorded and sent to Telegram.'**
  String get zDone;

  /// No description provided for @zPause.
  ///
  /// In en, this message translates to:
  /// **'Pause'**
  String get zPause;

  /// No description provided for @zResume.
  ///
  /// In en, this message translates to:
  /// **'Resume'**
  String get zResume;

  /// No description provided for @zDevices.
  ///
  /// In en, this message translates to:
  /// **'Paired devices'**
  String get zDevices;

  /// No description provided for @zDevicesSub.
  ///
  /// In en, this message translates to:
  /// **'Last seen; stale after 30 days'**
  String get zDevicesSub;

  /// No description provided for @zLastSeen.
  ///
  /// In en, this message translates to:
  /// **'last seen {when}'**
  String zLastSeen(String when);

  /// No description provided for @zStale.
  ///
  /// In en, this message translates to:
  /// **'Stale'**
  String get zStale;

  /// No description provided for @zRevoked.
  ///
  /// In en, this message translates to:
  /// **'Revoked'**
  String get zRevoked;

  /// No description provided for @zWaking.
  ///
  /// In en, this message translates to:
  /// **'Server is waking up (free plan). Trying again in {s} s ({n}/6).'**
  String zWaking(int s, int n);

  /// No description provided for @zResearchMore.
  ///
  /// In en, this message translates to:
  /// **'More research'**
  String get zResearchMore;
}

class _LDelegate extends LocalizationsDelegate<L> {
  const _LDelegate();

  @override
  Future<L> load(Locale locale) {
    return SynchronousFuture<L>(lookupL(locale));
  }

  @override
  bool isSupported(Locale locale) =>
      <String>['en'].contains(locale.languageCode);

  @override
  bool shouldReload(_LDelegate old) => false;
}

L lookupL(Locale locale) {
  // Lookup logic when language+country codes are specified.
  switch (locale.languageCode) {
    case 'en':
      {
        switch (locale.countryCode) {
          case 'IN':
            return LEnIn();
        }
        break;
      }
  }

  // Lookup logic when only language code is specified.
  switch (locale.languageCode) {
    case 'en':
      return LEn();
  }

  throw FlutterError(
      'L.delegate failed to load unsupported locale "$locale". This is likely '
      'an issue with the localizations generation tool. Please file an issue '
      'on GitHub with a reproducible sample app and the gen-l10n configuration '
      'that was used.');
}
