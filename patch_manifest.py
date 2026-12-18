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
open(p,'w',encoding='utf-8').write(s)
# 2) notification icon resources
if os.path.isdir('res-overrides'):
    shutil.copytree('res-overrides',base+'/res',dirs_exist_ok=True)
# 3) native plugin that colours the status bar / navigation bar to match the app theme
jd=base+'/java/com/lifehub/app'
open(jd+'/BarsPlugin.java','w').write('''package com.lifehub.app;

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
}
''')
open(jd+'/MainActivity.java','w').write('''package com.lifehub.app;

import android.os.Bundle;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {
    @Override
    public void onCreate(Bundle savedInstanceState) {
        registerPlugin(BarsPlugin.class);
        super.onCreate(savedInstanceState);
    }
}
''')
print('android patched')
