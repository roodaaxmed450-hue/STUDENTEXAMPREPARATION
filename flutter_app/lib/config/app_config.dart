/// App-wide configuration constants
class AppConfig {
  // Change this to your server IP/URL
  // Android emulator: http://10.0.2.2:8000/api
  // Chrome/Windows: http://localhost:8000/api
  // Physical device: http://YOUR_COMPUTER_LAN_IP:8000/api
  static const String baseUrl = 'http://localhost:8000/api';

  static const String tokenKey = 'access_token';
  static const String refreshKey = 'refresh_token';

  // Badge tier colors
  static const Map<String, int> badgeColors = {
    'gold': 0xFFFFD700,
    'silver': 0xFFC0C0C0,
    'bronze': 0xFFCD7F32,
  };
}
