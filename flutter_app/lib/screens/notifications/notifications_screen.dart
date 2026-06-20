import 'package:flutter/material.dart';
import '../../services/api_service.dart';
import '../../models/models.dart';

class NotificationsScreen extends StatefulWidget {
  const NotificationsScreen({super.key});

  @override
  State<NotificationsScreen> createState() => _NotificationsScreenState();
}

class _NotificationsScreenState extends State<NotificationsScreen> {
  List<AppNotification> _notifications = [];
  bool _isLoading = true;

  @override
  void initState() {
    super.initState();
    _loadNotifications();
  }

  Future<void> _loadNotifications() async {
    try {
      final data = await ApiService.getNotifications();
      setState(() {
        final resultsList = data['results'] as List? ?? [];
        _notifications = resultsList.map((e) => AppNotification.fromJson(e)).toList();
        _isLoading = false;
      });
    } catch (e) {
      setState(() => _isLoading = false);
    }
  }

  Future<void> _markRead(int id) async {
    try {
      await ApiService.markNotificationRead(id);
      setState(() {
        final idx = _notifications.indexWhere((n) => n.id == id);
        if (idx != -1) {
          _notifications[idx] = AppNotification(
            id: _notifications[idx].id,
            title: _notifications[idx].title,
            message: _notifications[idx].message,
            notificationType: _notifications[idx].notificationType,
            isRead: true,
            createdAt: _notifications[idx].createdAt,
          );
        }
      });
    } catch (_) {}
  }

  Future<void> _markAllRead() async {
    try {
      await ApiService.markAllNotificationsRead();
      setState(() {
        _notifications = _notifications.map((n) => AppNotification(
          id: n.id, title: n.title, message: n.message,
          notificationType: n.notificationType, isRead: true, createdAt: n.createdAt,
        )).toList();
      });
    } catch (_) {}
  }

  IconData _getIcon(String type) {
    switch (type) {
      case 'exam_reminder': return Icons.timer;
      case 'ranking_update': return Icons.leaderboard;
      case 'scholarship_alert': return Icons.school;
      default: return Icons.info;
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Notifications'),
        actions: [
          TextButton(
            onPressed: _markAllRead,
            child: const Text('Mark all read', style: TextStyle(color: Colors.white)),
          ),
        ],
      ),
      body: _isLoading
          ? const Center(child: CircularProgressIndicator())
          : _notifications.isEmpty
              ? const Center(child: Text('No notifications'))
              : ListView.builder(
                  padding: const EdgeInsets.all(16),
                  itemCount: _notifications.length,
                  itemBuilder: (context, index) {
                    final n = _notifications[index];
                    return Card(
                      color: n.isRead ? null : Colors.blue.shade50,
                      margin: const EdgeInsets.only(bottom: 8),
                      child: ListTile(
                        leading: Icon(_getIcon(n.notificationType), color: Theme.of(context).primaryColor),
                        title: Text(n.title, style: TextStyle(fontWeight: n.isRead ? FontWeight.normal : FontWeight.bold)),
                        subtitle: Text(n.message, maxLines: 2, overflow: TextOverflow.ellipsis),
                        trailing: n.isRead ? null : const IconButton(icon: Icon(Icons.check), onPressed: null),
                        onTap: n.isRead ? null : () => _markRead(n.id),
                      ),
                    );
                  },
                ),
    );
  }
}
