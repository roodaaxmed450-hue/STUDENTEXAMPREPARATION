import 'package:flutter/material.dart';
import 'package:percent_indicator/percent_indicator.dart';
import '../../services/api_service.dart';
import '../../providers/auth_provider.dart';
import '../../models/models.dart';
import 'package:provider/provider.dart';
import '../auth/pending_approval_screen.dart';

class DashboardScreen extends StatefulWidget {
  const DashboardScreen({super.key});

  @override
  State<DashboardScreen> createState() => _DashboardScreenState();
}

class _DashboardScreenState extends State<DashboardScreen> {
  Map<String, dynamic>? _dashboardData;
  bool _isLoading = true;
  User? _user;

  @override
  void initState() {
    super.initState();
    _loadUser();
  }

  Future<void> _loadUser() async {
    try {
      final profileData = await ApiService.getProfile();
      _user = User.fromJson(profileData);

      // If student is not approved, redirect to pending screen
      if (_user!.role == 'student' && !_user!.isApproved) {
        if (mounted) {
          Navigator.pushReplacementNamed(context, '/pending-approval');
        }
        return;
      }

      // If school manager, load dashboard differently
      if (_user!.isSchoolManager) {
        setState(() => _isLoading = false);
        return;
      }

      _loadDashboard();
    } catch (e) {
      setState(() => _isLoading = false);
    }
  }

  Future<void> _loadDashboard() async {
    try {
      final data = await ApiService.getDashboard();
      setState(() {
        _dashboardData = data;
        _isLoading = false;
      });
    } catch (e) {
      setState(() => _isLoading = false);
    }
  }

  String _getDisplayName(Map<String, dynamic>? user) {
    if (user == null) return 'Student';
    final first = (user['first_name'] ?? '') as String;
    final last = (user['last_name'] ?? '') as String;
    final name = '$first $last'.trim();
    return name.isEmpty ? (user['username'] ?? 'Student') : name;
  }

  @override
  Widget build(BuildContext context) {
    // School Manager gets a different dashboard
    if (_user != null && _user!.isSchoolManager) {
      return const SchoolManagerDashboard();
    }

    return Scaffold(
      appBar: AppBar(
        title: const Text('Dashboard'),
        actions: [
          IconButton(
            icon: const Icon(Icons.notifications_outlined),
            onPressed: () => Navigator.pushNamed(context, '/notifications'),
          ),
          IconButton(
            icon: const Icon(Icons.logout),
            onPressed: () async {
              await context.read<AuthProvider>().logout();
              if (context.mounted) {
                Navigator.pushReplacementNamed(context, '/login');
              }
            },
          ),
        ],
      ),
      body: _isLoading
          ? const Center(child: CircularProgressIndicator())
          : RefreshIndicator(
              onRefresh: _loadDashboard,
              child: ListView(
                padding: const EdgeInsets.all(16),
                children: [
                  _buildProfileCard(),
                  const SizedBox(height: 16),
                  _buildStatsRow(),
                  const SizedBox(height: 16),
                  _buildSubjectPerformance(),
                  const SizedBox(height: 16),
                  _buildRecentResults(),
                  const SizedBox(height: 16),
                  _buildQuickActions(),
                ],
              ),
            ),
    );
  }

  Widget _buildProfileCard() {
    final user = _dashboardData?['user'] as Map<String, dynamic>?;
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Row(
          children: [
            CircleAvatar(
              radius: 30,
              backgroundColor: Theme.of(context).primaryColor,
              child: Text(
                (user?['username'] ?? 'U')[0].toUpperCase(),
                style: const TextStyle(fontSize: 24, color: Colors.white),
              ),
            ),
            const SizedBox(width: 16),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    _getDisplayName(user),
                    style: const TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
                  ),
                  Text(user?['school_name'] ?? '', style: const TextStyle(color: Colors.grey)),
                  Text(user?['city_name'] ?? '', style: TextStyle(color: Colors.grey.shade500, fontSize: 12)),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildStatsRow() {
    final examsTaken = _dashboardData?['exams_taken'] ?? 0;
    final avgScore = _dashboardData?['average_score'] ?? 0;
    final unread = _dashboardData?['unread_notifications'] ?? 0;

    return Row(
      children: [
        _buildStatCard('Exams', '$examsTaken', Icons.assignment, Colors.blue),
        const SizedBox(width: 8),
        _buildStatCard('Avg Score', '$avgScore%', Icons.trending_up, Colors.green),
        const SizedBox(width: 8),
        _buildStatCard('Notifications', '$unread', Icons.notifications, Colors.orange),
      ],
    );
  }

  Widget _buildStatCard(String title, String value, IconData icon, Color color) {
    return Expanded(
      child: Card(
        child: Padding(
          padding: const EdgeInsets.all(12),
          child: Column(
            children: [
              Icon(icon, color: color, size: 28),
              const SizedBox(height: 4),
              Text(value, style: const TextStyle(fontSize: 20, fontWeight: FontWeight.bold)),
              Text(title, style: const TextStyle(fontSize: 12, color: Colors.grey)),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildSubjectPerformance() {
    final subjects = _dashboardData?['subject_performance'] as List? ?? [];
    if (subjects.isEmpty) return const SizedBox.shrink();

    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Text('Subject Performance', style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
            const SizedBox(height: 12),
            ...subjects.map<Widget>((s) => Padding(
                  padding: const EdgeInsets.only(bottom: 8),
                  child: Row(
                    children: [
                      Expanded(flex: 2, child: Text(s['exam__subject__name'] ?? '')),
                      Expanded(
                        flex: 3,
                        child: LinearPercentIndicator(
                          percent: ((s['avg_score'] ?? 0) / 100).clamp(0.0, 1.0),
                          progressColor: (s['avg_score'] ?? 0) >= 70 ? Colors.green : Colors.orange,
                          barRadius: const Radius.circular(4),
                        ),
                      ),
                      const SizedBox(width: 8),
                      Text('${(s['avg_score'] ?? 0).toStringAsFixed(0)}%'),
                    ],
                  ),
                )),
          ],
        ),
      ),
    );
  }

  Widget _buildRecentResults() {
    final results = _dashboardData?['recent_results'] as List? ?? [];
    if (results.isEmpty) return const SizedBox.shrink();

    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Text('Recent Results', style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
            const SizedBox(height: 8),
            ...results.map<Widget>((r) => ListTile(
                  contentPadding: EdgeInsets.zero,
                  leading: CircleAvatar(
                    backgroundColor: (r['percentage'] ?? 0) >= 70 ? Colors.green : Colors.orange,
                    child: Text('${(r['percentage'] ?? 0).toStringAsFixed(0)}%',
                        style: const TextStyle(fontSize: 11, color: Colors.white)),
                  ),
                  title: Text(r['exam_title'] ?? ''),
                  subtitle: Text('${r['correct_answers']}/${r['total_questions']} correct'),
                )),
          ],
        ),
      ),
    );
  }

  Widget _buildQuickActions() {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Text('Quick Actions', style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
            const SizedBox(height: 12),
            Wrap(
              spacing: 8,
              runSpacing: 8,
              children: [
                ActionChip(
                  avatar: const Icon(Icons.quiz),
                  label: const Text('Practice'),
                  onPressed: () => Navigator.pushNamed(context, '/exams'),
                ),
                ActionChip(
                  avatar: const Icon(Icons.timer),
                  label: const Text('Mock Exam'),
                  onPressed: () => Navigator.pushNamed(context, '/exams'),
                ),
                ActionChip(
                  avatar: const Icon(Icons.leaderboard),
                  label: const Text('Rankings'),
                  onPressed: () => Navigator.pushNamed(context, '/ranking'),
                ),
                ActionChip(
                  avatar: const Icon(Icons.school),
                  label: const Text('Universities'),
                  onPressed: () => Navigator.pushNamed(context, '/universities'),
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }
}
