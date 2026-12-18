import os, shutil
base='android/app/src/main'
# 1) permissions
p=base+'/AndroidManifest.xml'
s=open(p,encoding='utf-8').read()
perms='''
    <uses-permission android:name="android.permission.CAMERA" />
    <uses-permission android:name="android.permission.POST_NOTIFICATIONS" />
    <uses-permission android:name="android.permission.SCHEDULE_EXACT_ALARM" />
    <uses-permission android:name="android.permission.RECEIVE_BOOT_COMPLETED" />
    <uses-feature android:name="android.hardware.camera" android:required="false" />
'''
s=s.replace('</manifest>',perms+'</manifest>',1)
s=s.replace('<application','<application android:requestLegacyExternalStorage="true"',1)
widgets='''
        <receiver android:name=".ReadingWidgetProvider" android:label="Current Reading" android:exported="true">
            <intent-filter>
                <action android:name="android.appwidget.action.APPWIDGET_UPDATE" />
            </intent-filter>
            <meta-data android:name="android.appwidget.provider" android:resource="@xml/widget_reading_info" />
        </receiver>
        <receiver android:name=".TodoWidgetProvider" android:label="To-do" android:exported="true">
            <intent-filter>
                <action android:name="android.appwidget.action.APPWIDGET_UPDATE" />
            </intent-filter>
            <meta-data android:name="android.appwidget.provider" android:resource="@xml/widget_todo_info" />
        </receiver>
'''
s=s.replace('</application>',widgets+'</application>',1)
open(p,'w',encoding='utf-8').write(s)
# 2) notification icon resources
if os.path.isdir('res-overrides'):
    shutil.copytree('res-overrides',base+'/res',dirs_exist_ok=True)
# 3) native plugin that colours the status bar / navigation bar to match the app theme
jd=base+'/java/com/lifehub/app'
open(jd+'/BarsPlugin.java','w').write('''package com.lifehub.app;

import android.content.Context;
import android.graphics.Color;
import androidx.core.view.WindowCompat;
import androidx.core.view.WindowInsetsControllerCompat;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;

@CapacitorPlugin(name = "Bars")
public class BarsPlugin extends Plugin {
    @PluginMethod
    public void set(final PluginCall call) {
        final String color = call.getString("color", "#ffffff");
        final boolean dark = Boolean.TRUE.equals(call.getBoolean("dark", false));
        getContext().getSharedPreferences("lifehub_prefs", Context.MODE_PRIVATE)
            .edit().putBoolean("dark", dark).apply();
        getActivity().runOnUiThread(new Runnable() {
            @Override
            public void run() {
                try {
                    int c = Color.parseColor(color);
                    getActivity().getWindow().setStatusBarColor(c);
                    getActivity().getWindow().setNavigationBarColor(c);
                    WindowInsetsControllerCompat w = WindowCompat.getInsetsController(
                        getActivity().getWindow(), getActivity().getWindow().getDecorView());
                    w.setAppearanceLightStatusBars(!dark);
                    w.setAppearanceLightNavigationBars(!dark);
                } catch (Exception e) { }
            }
        });
        call.resolve();
    }

    @PluginMethod
    public void syncWidgets(final PluginCall call) {
        try {
            Context ctx = getContext();
            ctx.getSharedPreferences("lifehub_prefs", Context.MODE_PRIVATE).edit()
                .putString("rTitle", call.getString("rTitle", "No book"))
                .putString("rSub", call.getString("rSub", "Tap to start"))
                .putInt("rPct", call.getInt("rPct", 0))
                .putInt("tCount", call.getInt("tCount", 0))
                .putString("t1", call.getString("t1", ""))
                .putString("t2", call.getString("t2", ""))
                .putString("t3", call.getString("t3", ""))
                .apply();
            ReadingWidgetProvider.updateAll(ctx);
            TodoWidgetProvider.updateAll(ctx);
        } catch (Exception e) { }
        call.resolve();
    }
}
''')
open(jd+'/ReadingWidgetProvider.java','w').write('''package com.lifehub.app;

import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.widget.RemoteViews;

public class ReadingWidgetProvider extends AppWidgetProvider {
    @Override
    public void onUpdate(Context ctx, AppWidgetManager mgr, int[] ids) {
        updateIds(ctx, mgr, ids);
    }

    public static void updateAll(Context ctx) {
        AppWidgetManager mgr = AppWidgetManager.getInstance(ctx);
        int[] ids = mgr.getAppWidgetIds(new ComponentName(ctx, ReadingWidgetProvider.class));
        if (ids != null && ids.length > 0) updateIds(ctx, mgr, ids);
    }

    private static void updateIds(Context ctx, AppWidgetManager mgr, int[] ids) {
        SharedPreferences p = ctx.getSharedPreferences("lifehub_prefs", Context.MODE_PRIVATE);
        String title = p.getString("rTitle", "No book");
        String sub = p.getString("rSub", "Tap to start");
        int pct = p.getInt("rPct", 0);
        Intent intent = new Intent(ctx, MainActivity.class);
        intent.setFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP);
        PendingIntent pi = PendingIntent.getActivity(ctx, 101, intent, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
        for (int id : ids) {
            RemoteViews rv = new RemoteViews(ctx.getPackageName(), R.layout.widget_reading);
            rv.setTextViewText(R.id.reading_title, title);
            rv.setTextViewText(R.id.reading_sub, sub);
            rv.setTextViewText(R.id.reading_pct, pct + "%");
            rv.setProgressBar(R.id.reading_bar, 100, pct, false);
            rv.setOnClickPendingIntent(R.id.widget_root, pi);
            mgr.updateAppWidget(id, rv);
        }
    }
}
''')
open(jd+'/TodoWidgetProvider.java','w').write('''package com.lifehub.app;

import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.view.View;
import android.widget.RemoteViews;

public class TodoWidgetProvider extends AppWidgetProvider {
    @Override
    public void onUpdate(Context ctx, AppWidgetManager mgr, int[] ids) {
        updateIds(ctx, mgr, ids);
    }

    public static void updateAll(Context ctx) {
        AppWidgetManager mgr = AppWidgetManager.getInstance(ctx);
        int[] ids = mgr.getAppWidgetIds(new ComponentName(ctx, TodoWidgetProvider.class));
        if (ids != null && ids.length > 0) updateIds(ctx, mgr, ids);
    }

    private static void updateIds(Context ctx, AppWidgetManager mgr, int[] ids) {
        SharedPreferences p = ctx.getSharedPreferences("lifehub_prefs", Context.MODE_PRIVATE);
        int cnt = p.getInt("tCount", 0);
        String t1 = p.getString("t1", "");
        String t2 = p.getString("t2", "");
        String t3 = p.getString("t3", "");
        Intent intent = new Intent(ctx, MainActivity.class);
        intent.setFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP);
        PendingIntent pi = PendingIntent.getActivity(ctx, 102, intent, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
        for (int id : ids) {
            RemoteViews rv = new RemoteViews(ctx.getPackageName(), R.layout.widget_todo);
            rv.setTextViewText(R.id.todo_count, String.valueOf(cnt));
            if (cnt == 0 || t1.isEmpty()) {
                rv.setViewVisibility(R.id.todo_dot1, View.GONE);
                rv.setTextViewText(R.id.todo_1, "All clear");
                rv.setViewVisibility(R.id.todo_row2, View.GONE);
                rv.setViewVisibility(R.id.todo_row3, View.GONE);
            } else {
                rv.setViewVisibility(R.id.todo_dot1, View.VISIBLE);
                rv.setTextViewText(R.id.todo_1, t1);
                rv.setViewVisibility(R.id.todo_row2, t2.isEmpty() ? View.GONE : View.VISIBLE);
                rv.setTextViewText(R.id.todo_2, t2);
                rv.setViewVisibility(R.id.todo_row3, t3.isEmpty() ? View.GONE : View.VISIBLE);
                rv.setTextViewText(R.id.todo_3, t3);
            }
            rv.setOnClickPendingIntent(R.id.widget_todo_root, pi);
            mgr.updateAppWidget(id, rv);
        }
    }
}
''')
open(jd+'/MainActivity.java','w').write('''package com.lifehub.app;

import android.content.Context;
import android.content.SharedPreferences;
import android.content.res.Configuration;
import android.graphics.Color;
import android.graphics.drawable.ColorDrawable;
import android.os.Bundle;
import androidx.core.view.WindowCompat;
import androidx.core.view.WindowInsetsControllerCompat;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {
    @Override
    public void onCreate(Bundle savedInstanceState) {
        registerPlugin(BarsPlugin.class);
        super.onCreate(savedInstanceState);
        try {
            if (getSupportActionBar() != null) getSupportActionBar().hide();
            SharedPreferences prefs = getSharedPreferences("lifehub_prefs", Context.MODE_PRIVATE);
            boolean sysDark = (getResources().getConfiguration().uiMode & Configuration.UI_MODE_NIGHT_MASK) == Configuration.UI_MODE_NIGHT_YES;
            boolean dark = prefs.contains("dark") ? prefs.getBoolean("dark", false) : sysDark;
            int bg = dark ? Color.BLACK : Color.WHITE;
            getWindow().setBackgroundDrawable(new ColorDrawable(bg));
            getWindow().setStatusBarColor(bg);
            getWindow().setNavigationBarColor(bg);
            WindowInsetsControllerCompat w = WindowCompat.getInsetsController(getWindow(), getWindow().getDecorView());
            if (w != null) {
                w.setAppearanceLightStatusBars(!dark);
                w.setAppearanceLightNavigationBars(!dark);
            }
            if (getBridge() != null && getBridge().getWebView() != null) {
                getBridge().getWebView().setBackgroundColor(bg);
            }
        } catch (Exception e) { }
    }
}
''')
print('android patched')
