import 'package:flutter/material.dart';
import '../../services/api_service.dart';
import '../../providers/auth_provider.dart';
import 'package:provider/provider.dart';

class PendingApprovalScreen extends StatefulWidget {
  const PendingApprovalScreen({super.key});

  @override
  State<PendingApprovalScreen> createState() => _PendingApprovalScreenState();
}

class _PendingApprovalScreenState extends State<PendingApprovalScreen> {
  String _status = 'pending';
  bool _isChecking = true;

  @override
  void initState() {
    super.initState();
    _checkStatus();
  }

  Future<void> _checkStatus() async {
    try {
      final data = await ApiService.getApprovalStatus();
      if (!mounted) return;
      setState(() {
        _status = data['approval_status'] ?? 'pending';
        _isChecking = false;
      });
      if (_status == 'approved') {
        Navigator.pushReplacementNamed(context, '/dashboard');
      }
    } catch (e) {
      if (mounted) setState(() => _isChecking = false);
    }
  }

  Future<void> _logout() async {
    await context.read<AuthProvider>().logout();
    if (mounted) {
      Navigator.pushReplacementNamed(context, '/login');
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: SafeArea(
        child: Center(
          child: Padding(
            padding: const EdgeInsets.all(32),
            child: Column(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                Icon(
                  _status == 'rejected' ? Icons.cancel : Icons.hourglass_top,
                  size: 80,
                  color: _status == 'rejected' ? Colors.red : Colors.orange,
                ),
                const SizedBox(height: 24),
                Text(
                  _status == 'rejected' ? 'Registration Rejected' : 'Pending Approval',
                  style: const TextStyle(fontSize: 24, fontWeight: FontWeight.bold),
                ),
                const SizedBox(height: 16),
                Text(
                  _status == 'rejected'
                      ? 'Your school manager has rejected your registration. Please contact your school for more information.'
                      : 'Your account is waiting for approval from your school manager. You will be notified once approved.',
                  textAlign: TextAlign.center,
                  style: const TextStyle(fontSize: 16, color: Colors.grey),
                ),
                const SizedBox(height: 32),
                if (_status == 'pending')
                  SizedBox(
                    width: double.infinity,
                    height: 50,
                    child: OutlinedButton.icon(
                      onPressed: _checkStatus,
                      icon: const Icon(Icons.refresh),
                      label: const Text('Check Status'),
                    ),
                  ),
                const SizedBox(height: 12),
                SizedBox(
                  width: double.infinity,
                  height: 50,
                  child: OutlinedButton.icon(
                    onPressed: _logout,
                    icon: const Icon(Icons.logout),
                    label: const Text('Back to Login'),
                  ),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

/// School Manager Dashboard - manage pending students
class SchoolManagerDashboard extends StatefulWidget {
  const SchoolManagerDashboard({super.key});

  @override
  State<SchoolManagerDashboard> createState() => _SchoolManagerDashboardState();
}

class _SchoolManagerDashboardState extends State<SchoolManagerDashboard> {
  List<dynamic> _pendingStudents = [];
  bool _isLoading = true;

  @override
  void initState() {
    super.initState();
    _loadPending();
  }

  Future<void> _loadPending() async {
    try {
      final data = await ApiService.getPendingStudents();
      if (!mounted) return;
      setState(() {
        _pendingStudents = (data['results'] ?? data['data'] ?? data) as List<dynamic>;
        _isLoading = false;
      });
    } catch (e) {
      if (mounted) setState(() => _isLoading = false);
    }
  }

  Future<void> _handleAction(int studentId, String action) async {
    try {
      await ApiService.approveStudent(studentId, action: action);
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text(action == 'approve' ? 'Student approved!' : 'Student rejected')),
      );
      _loadPending();
    } catch (e) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Error: $e'), backgroundColor: Colors.red),
      );
    }
  }

  Future<void> _logout() async {
    await context.read<AuthProvider>().logout();
    if (mounted) {
      Navigator.pushReplacementNamed(context, '/login');
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('School Manager Dashboard'),
        actions: [
          IconButton(
            icon: const Icon(Icons.logout),
            onPressed: _logout,
          ),
        ],
      ),
      body: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Container(
            padding: const EdgeInsets.all(16),
            color: Colors.indigo.shade50,
            child: Row(
              children: [
                Icon(Icons.school, color: Colors.indigo.shade700),
                const SizedBox(width: 8),
                Text('Pending Student Approvals',
                    style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold, color: Colors.indigo.shade700)),
              ],
            ),
          ),
          Expanded(
            child: _isLoading
                ? const Center(child: CircularProgressIndicator())
                : RefreshIndicator(
                    onRefresh: _loadPending,
                    child: _pendingStudents.isEmpty
                        ? const Center(child: Column(
                            mainAxisAlignment: MainAxisAlignment.center,
                            children: [
                              Icon(Icons.check_circle, size: 64, color: Colors.green),
                              SizedBox(height: 16),
                              Text('No pending students', style: TextStyle(fontSize: 18, color: Colors.grey)),
                            ],
                          ))
                        : ListView.builder(
                            padding: const EdgeInsets.all(16),
                            itemCount: _pendingStudents.length,
                            itemBuilder: (context, index) {
                              final s = _pendingStudents[index];
                              return Card(
                                margin: const EdgeInsets.only(bottom: 12),
                                child: Padding(
                                  padding: const EdgeInsets.all(16),
                                  child: Column(
                                    crossAxisAlignment: CrossAxisAlignment.start,
                                    children: [
                                      Text(
                                        '${s['first_name'] ?? ''} ${s['last_name'] ?? ''}'.trim().isEmpty
                                            ? s['username'] ?? ''
                                            : '${s['first_name']} ${s['last_name']}',
                                        style: const TextStyle(fontSize: 16, fontWeight: FontWeight.bold),
                                      ),
                                      const SizedBox(height: 4),
                                      Text(s['email'] ?? '',
                                          style: const TextStyle(color: Colors.grey)),
                                      const SizedBox(height: 12),
                                      Row(
                                        mainAxisAlignment: MainAxisAlignment.end,
                                        children: [
                                          OutlinedButton.icon(
                                            onPressed: () => _handleAction(s['id'], 'reject'),
                                            icon: const Icon(Icons.close, size: 18),
                                            label: const Text('Reject'),
                                            style: OutlinedButton.styleFrom(foregroundColor: Colors.red),
                                          ),
                                          const SizedBox(width: 8),
                                          ElevatedButton.icon(
                                            onPressed: () => _handleAction(s['id'], 'approve'),
                                            icon: const Icon(Icons.check, size: 18),
                                            label: const Text('Approve'),
                                          ),
                                        ],
                                      ),
                                    ],
                                  ),
                                ),
                              );
                            },
                          ),
                  ),
          ),
        ],
      ),
    );
  }
}
