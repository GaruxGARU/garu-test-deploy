# Flutter FieldOps technician app

The `lib/` source and `pubspec.yaml` are supplied. **You must generate platform wrappers on a Mac with the installed Flutter SDK** because the training package intentionally does not ship generated native iOS/Android scaffolding or signing assets.

```bash
cd mobile
flutter create --project-name fieldops_mobile --platforms=android,ios .
flutter pub get
flutter analyze
flutter test
# For Android emulator + locally running API:
flutter run --dart-define=API_BASE_URL=http://10.0.2.2:8000
# For staging: prefer https and the trainer-provided approved endpoint
flutter run --dart-define=API_BASE_URL=https://YOUR_STAGING_API
```

The backend accepts `tech.amin`, with its password provided by the trainer from approved demo environment configuration.

## Android/iOS networking
- Android emulator uses `10.0.2.2` for the host machine. Debug HTTP may need an Android **debug-only** cleartext exception (not a release exception).
- iOS simulator uses `127.0.0.1` for the host; ensure debug ATS permissions if testing over HTTP. Never ship broad ATS overrides.
- Real devices need a reachable **HTTPS** endpoint with trusted certificate.

## Assessment
1. Login as `tech.amin` and inspect assigned tickets.
2. Change Open to In Progress, then Resolved.
3. Report an incident.
4. Disconnect network, queue a status change, reconnect, press **Sync pending**.
5. Confirm the API did not accept invalid/unauthorized transitions.
6. Increase app build number, then produce Android AAB and iOS IPA (signed with authorized training identity only).

Useful commands:
```bash
flutter build appbundle --release --dart-define=API_BASE_URL=https://YOUR_STAGING_API
# macOS + Xcode + configured training signing identity only:
flutter build ipa --release --dart-define=API_BASE_URL=https://YOUR_STAGING_API
```

Do not upload this synthetic training app to any client-owned production store listing.
