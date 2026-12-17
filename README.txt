LIFE HUB - Android app project (offline, data stored on the phone)

1. Create a free account at github.com, then click  + > New repository.
   Name it "lifehub", choose PRIVATE, click Create repository.
2. On the empty repository page click "uploading an existing file".
   Drag in EVERYTHING from this unzipped folder (all files and the folders
   www, src, assets). Wait for the upload, then click "Commit changes".
3. Click "Add file" > "Create new file". In the name box type exactly:
       .github/workflows/build-apk.yml
   Open the file build-apk.yml from this folder, copy all its text,
   paste it into the big box, click "Commit changes".
4. Open the "Actions" tab. Click "Build Life Hub APK" > "Run workflow" > green button
   (it may also start by itself). Wait 5-10 minutes for the green tick.
5. Click the finished run, scroll to "Artifacts", download "LifeHub-APK" (a zip).
   Inside is app-debug.apk. Send it to your phone, tap it, allow
   "Install unknown apps", install.

UPDATING LATER: replace www/index.html in the repository, commit, and
the Actions tab builds a new APK. Install it OVER the old app (do not uninstall)
- your data stays, because every build uses the same signing key (debug.keystore).
Keep the repository private and never delete debug.keystore.
