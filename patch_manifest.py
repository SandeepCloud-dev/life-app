import re
p='android/app/src/main/AndroidManifest.xml'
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
print('manifest patched')
