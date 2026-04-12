/// Simple storage abstraction to unify token storage across platforms.
///
/// - On mobile/desktop, uses `flutter_secure_storage`.
/// - On web, uses `window.localStorage`.

export 'storage_io.dart' if (dart.library.html) 'storage_web.dart';
