import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'providers/auth_provider.dart';
import 'services/api_service.dart';
import 'screens/auth/auth_screens.dart';
import 'screens/auth/pending_approval_screen.dart';
import 'screens/dashboard/dashboard_screen.dart';
import 'screens/exam/exam_list_screen.dart';
import 'screens/results/results_screen.dart';
import 'screens/ranking/ranking_screen.dart';
import 'screens/university/university_screen.dart';
import 'screens/notifications/notifications_screen.dart';

void main() {
  runApp(const ExamPrepApp());
}

class ExamPrepApp extends StatelessWidget {
  const ExamPrepApp({super.key});

  @override
  Widget build(BuildContext context) {
    return ChangeNotifierProvider(
      create: (_) => AuthProvider(),
      child: MaterialApp(
        title: 'Exam Prep',
        debugShowCheckedModeBanner: false,
        theme: ThemeData(
          colorScheme: ColorScheme.fromSeed(seedColor: Colors.indigo),
          useMaterial3: true,
          appBarTheme: const AppBarTheme(centerTitle: true),
        ),
        initialRoute: '/',
        routes: {
          '/': (ctx) => const SplashScreen(),
          '/login': (ctx) => const LoginScreen(),
          '/register': (ctx) => const RegisterScreen(),
          '/pending-approval': (ctx) => const PendingApprovalScreen(),
          '/dashboard': (ctx) => const MainScreen(),
          '/exams': (ctx) => const ExamListScreen(),
          '/results': (ctx) => const ResultsScreen(),
          '/ranking': (ctx) => const RankingScreen(),
          '/universities': (ctx) => const UniversityScreen(),
          '/notifications': (ctx) => const NotificationsScreen(),
        },
      ),
    );
  }
}

/// Splash screen that checks auth state + approval status
class SplashScreen extends StatefulWidget {
  const SplashScreen({super.key});

  @override
  State<SplashScreen> createState() => _SplashScreenState();
}

class _SplashScreenState extends State<SplashScreen> {
  @override
  void initState() {
    super.initState();
    _checkAuth();
  }

  Future<void> _checkAuth() async {
    final auth = context.read<AuthProvider>();
    final isAuth = await auth.checkAuth();

    if (!mounted) return;

    if (!isAuth) {
      Navigator.pushReplacementNamed(context, '/login');
      return;
    }

    // Check approval status for students
    try {
      final statusData = await ApiService.getApprovalStatus();
      final approvalStatus = statusData['approval_status'];

      if (!mounted) return;

      if (approvalStatus == 'approved' ||
          statusData['role'] == 'school_manager' ||
          statusData['role'] == 'admin') {
        Navigator.pushReplacementNamed(context, '/dashboard');
      } else {
        Navigator.pushReplacementNamed(context, '/pending-approval');
      }
    } catch (e) {
      if (mounted) {
        Navigator.pushReplacementNamed(context, '/dashboard');
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    return const Scaffold(
      body: Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(Icons.school, size: 80, color: Colors.indigo),
            SizedBox(height: 16),
            Text('Exam Prep', style: TextStyle(fontSize: 28, fontWeight: FontWeight.bold)),
            SizedBox(height: 24),
            CircularProgressIndicator(),
          ],
        ),
      ),
    );
  }
}

/// Main screen with bottom navigation
class MainScreen extends StatefulWidget {
  const MainScreen({super.key});

  @override
  State<MainScreen> createState() => _MainScreenState();
}

class _MainScreenState extends State<MainScreen> {
  int _currentIndex = 0;

  final List<Widget> _screens = const [
    DashboardScreen(),
    ExamListScreen(),
    ResultsScreen(),
    RankingScreen(),
  ];

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: _screens[_currentIndex],
      bottomNavigationBar: NavigationBar(
        selectedIndex: _currentIndex,
        onDestinationSelected: (i) => setState(() => _currentIndex = i),
        destinations: const [
          NavigationDestination(icon: Icon(Icons.dashboard), label: 'Dashboard'),
          NavigationDestination(icon: Icon(Icons.quiz), label: 'Exams'),
          NavigationDestination(icon: Icon(Icons.analytics), label: 'Results'),
          NavigationDestination(icon: Icon(Icons.leaderboard), label: 'Rankings'),
        ],
      ),
    );
  }
}
