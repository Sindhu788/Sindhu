package com.sindhuintelligent.sindhu

import android.app.PendingIntent
import android.appwidget.AppWidgetManager
import android.appwidget.AppWidgetProvider
import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.net.Uri
import android.widget.RemoteViews

/** U6 home-screen widget. Shows what the app last saved (status line, forward-test days left, GGM M2: forward day + edge status +
 *  today's paper P&L); never goes online itself.
 *  Values come from the app's own SharedPreferences file ("FlutterSharedPreferences", keys flutter.widget_*). Tap opens Home. */
class StatusWidget : AppWidgetProvider() {
    override fun onUpdate(context: Context, manager: AppWidgetManager, ids: IntArray) {
        for (id in ids) manager.updateAppWidget(id, views(context))
    }

    companion object {
        fun views(context: Context): RemoteViews {
            val p = context.getSharedPreferences("FlutterSharedPreferences", Context.MODE_PRIVATE)
            val v = RemoteViews(context.packageName, R.layout.status_widget)
            val status = p.getString("flutter.widget_status", null)
            val days = p.getString("flutter.widget_days", null)
            if (status != null) v.setTextViewText(R.id.widget_status, status)
            v.setTextViewText(R.id.widget_days, if (days != null) "S-A-vt: $days days left" else "")
            // GGM M2: forward-test day + edge status, and today's paper P&L (MAIN and LAB separate)
            v.setTextViewText(R.id.widget_edge, p.getString("flutter.widget_edge", "") ?: "")
            v.setTextViewText(R.id.widget_today, p.getString("flutter.widget_today", "") ?: "")
            val open = Intent(Intent.ACTION_VIEW, Uri.parse("sindhu://app/home")).setPackage(context.packageName)
            v.setOnClickPendingIntent(R.id.widget_root, PendingIntent.getActivity(context, 0, open,
                PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE))
            return v
        }

        fun refresh(context: Context) {
            val m = AppWidgetManager.getInstance(context)
            val ids = m.getAppWidgetIds(ComponentName(context, StatusWidget::class.java))
            for (id in ids) m.updateAppWidget(id, views(context))
        }
    }
}
