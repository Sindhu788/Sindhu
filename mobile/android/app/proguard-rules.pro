# Flutter keeps its own rules; nothing extra needed yet. Release builds strip debug logging.
-assumenosideeffects class android.util.Log { public static int d(...); public static int v(...); }
