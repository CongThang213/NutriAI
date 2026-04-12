import 'dart:html' as html;

/// Storage implementation for Flutter Web.
/// Uses window.localStorage because flutter_secure_storage is not supported on web.
class Storage {
  Future<String?> read({required String key}) async {
    return html.window.localStorage[key];
  }

  Future<void> write({required String key, required String value}) async {
    html.window.localStorage[key] = value;
  }

  Future<void> delete({required String key}) async {
    html.window.localStorage.remove(key);
  }

  Future<void> deleteAll() async {
    html.window.localStorage.clear();
  }
}
