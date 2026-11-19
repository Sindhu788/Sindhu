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
