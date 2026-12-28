# سبحة

An Android app (8.0 and later): a small clear-glass prayer-bead counter that floats over the other apps.
A tap on the bubble counts, a long press starts again, and it can be dragged to either edge of the screen.

```bash
cd sebha
./gradlew assembleRelease testReleaseUnitTest   # needs JDK 17+ and the Android SDK
```

The APK is `app/build/outputs/apk/release/app-release.apk`. It is signed with the committed test key;
set `KEYSTORE_FILE`, `KEYSTORE_PASSWORD`, `KEY_ALIAS` and `KEY_PASSWORD` to use your own.
