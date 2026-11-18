/// Every user-visible string lives here (English + Hinglish). No hard-coded text in widgets.
enum Lang { en, hi }

class S {
  const S(this.lang);
  final Lang lang;

  static const Map<String, Map<Lang, String>> _t = {
    'appName': {Lang.en: 'SINDHU', Lang.hi: 'SINDHU'},
    'tagline': {Lang.en: 'Paper-trading research. Read only.', Lang.hi: 'Paper trading research. Sirf dekhne ke liye.'},
    'pairTitle': {Lang.en: 'Pair this phone', Lang.hi: 'Is phone ko jodo'},
    'pairHelp': {
      Lang.en: 'On the web dashboard open Settings > Mobile app, press "Pair mobile app" and type the 6-digit code here. It works once, for 5 minutes.',
      Lang.hi: 'Web dashboard par Settings > Mobile app kholo, "Pair mobile app" dabao aur 6 number ka code yahan likho. Code 5 minute tak, sirf ek baar chalta hai.'
    },
    'code': {Lang.en: '6-digit code', Lang.hi: '6 number ka code'},
    'deviceName': {Lang.en: 'Phone name', Lang.hi: 'Phone ka naam'},
    'pairButton': {Lang.en: 'Pair', Lang.hi: 'Jodo'},
    'pairWrong': {Lang.en: 'Code is wrong or expired. Make a new one on the web.', Lang.hi: 'Code galat ya purana hai. Web par naya code banao.'},
    'waking': {Lang.en: 'Server is waking up...', Lang.hi: 'Server jaag raha hai...'},
    'wakingHelp': {Lang.en: 'The free server sleeps when nobody uses it. This can take up to 90 seconds.', Lang.hi: 'Free server khaali hone par so jata hai. 90 second tak lag sakte hain.'},
    'retry': {Lang.en: 'Try again', Lang.hi: 'Dobara koshish'},
    'offline': {Lang.en: 'Server not reachable. Check internet and try again.', Lang.hi: 'Server tak nahi pahunch paye. Internet check karke dobara koshish karo.'},
    'connected': {Lang.en: 'Connected', Lang.hi: 'Jud gaya'},
    'device': {Lang.en: 'Device', Lang.hi: 'Device'},
    'scopes': {Lang.en: 'Access', Lang.hi: 'Ijazat'},
    'health': {Lang.en: 'System health', Lang.hi: 'System ki sehat'},
    'lastHeartbeat': {Lang.en: 'Last heartbeat', Lang.hi: 'Aakhri heartbeat'},
    'lastTracker': {Lang.en: 'Last tracker record', Lang.hi: 'Tracker ka aakhri record'},
    'lastCandle': {Lang.en: 'Last fresh candle', Lang.hi: 'Aakhri fresh candle'},
    'lastBackup': {Lang.en: 'Last backup', Lang.hi: 'Aakhri backup'},
    'openAlerts': {Lang.en: 'Open alerts', Lang.hi: 'Khule alerts'},
    'commit': {Lang.en: 'Server version', Lang.hi: 'Server version'},
    'none': {Lang.en: 'none', Lang.hi: 'koi nahi'},
    'refresh': {Lang.en: 'Refresh', Lang.hi: 'Taaza karo'},
    'unpair': {Lang.en: 'Unpair this phone', Lang.hi: 'Is phone ko hatao'},
    'language': {Lang.en: 'Hinglish', Lang.hi: 'English'},
    'paperOnly': {Lang.en: 'Paper only: no real money, no orders.', Lang.hi: 'Sirf paper: asli paisa nahi, koi order nahi.'},
    'demo': {Lang.en: 'DEMO DATA (synthetic)', Lang.hi: 'DEMO DATA (nakli)'},
    'updateNeeded': {Lang.en: 'Please update the app.', Lang.hi: 'App update karo.'},
  };

  String t(String key) => _t[key]?[lang] ?? _t[key]?[Lang.en] ?? key;
}
