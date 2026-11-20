package com.sindhuintelligent.sindhu

import android.speech.tts.TextToSpeech
import android.view.WindowManager
import io.flutter.embedding.android.FlutterFragmentActivity
import io.flutter.embedding.engine.FlutterEngine
import io.flutter.plugin.common.MethodChannel
import java.util.Locale

/** FlutterFragmentActivity: needed by local_auth (biometric app lock, Mobile P3). Small channels:
 *  - "sindhu/secure" setSecure(bool): FLAG_SECURE on/off (blocks screenshots). Default OFF.
 *  - "sindhu/tts" speak({text, lang}) / stop(): U21 voice summary with the ON-DEVICE Android text-to-speech engine (no external service).
 *  - "sindhu/widget" update(): U6 redraw the home-screen widget after the app saved new values. */
class MainActivity : FlutterFragmentActivity() {
    private var tts: TextToSpeech? = null
    private var ttsReady = false

    override fun configureFlutterEngine(flutterEngine: FlutterEngine) {
        super.configureFlutterEngine(flutterEngine)
        val m = flutterEngine.dartExecutor.binaryMessenger
        MethodChannel(m, "sindhu/secure").setMethodCallHandler { call, result ->
            if (call.method == "setSecure") {
                if (call.arguments == true) window.addFlags(WindowManager.LayoutParams.FLAG_SECURE)
                else window.clearFlags(WindowManager.LayoutParams.FLAG_SECURE)
                result.success(null)
            } else {
                result.notImplemented()
            }
        }
        MethodChannel(m, "sindhu/tts").setMethodCallHandler { call, result ->
            when (call.method) {
                "speak" -> {
                    val text = call.argument<String>("text") ?: ""
                    val lang = call.argument<String>("lang") ?: "en-IN"
                    speak(text, lang) { ok -> result.success(ok) }
                }
                "stop" -> {
                    tts?.stop()
                    result.success(null)
                }
                else -> result.notImplemented()
            }
        }
        MethodChannel(m, "sindhu/widget").setMethodCallHandler { call, result ->
            if (call.method == "update") {
                StatusWidget.refresh(applicationContext)
                result.success(null)
            } else {
                result.notImplemented()
            }
        }
    }

    private fun speak(text: String, lang: String, done: (Boolean) -> Unit) {
        val go = {
            val t = tts
            if (t == null || !ttsReady) {
                done(false)
            } else {
                val loc = Locale.forLanguageTag(lang)
                if (t.isLanguageAvailable(loc) >= TextToSpeech.LANG_AVAILABLE) t.language = loc else t.language = Locale.ENGLISH
                done(t.speak(text.take(3900), TextToSpeech.QUEUE_FLUSH, null, "sindhu-summary") == TextToSpeech.SUCCESS)
            }
        }
        if (tts == null) {
            tts = TextToSpeech(applicationContext) { status ->
                ttsReady = status == TextToSpeech.SUCCESS
                runOnUiThread { go() }
            }
        } else {
            go()
        }
    }

    override fun onDestroy() {
        tts?.shutdown()
        tts = null
        super.onDestroy()
    }
}
