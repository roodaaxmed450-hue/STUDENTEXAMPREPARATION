import 'package:flutter/material.dart';
import '../../services/api_service.dart';
import '../../models/models.dart';

class RankingScreen extends StatefulWidget {
  const RankingScreen({super.key});

  @override
  State<RankingScreen> createState() => _RankingScreenState();
}

class _RankingScreenState extends State<RankingScreen> with SingleTickerProviderStateMixin {
  late TabController _tabController;
  List<RankedUser> _currentList = [];
  bool _isLoading = true;

  @override
  void initState() {
    super.initState();
    _tabController = TabController(length: 4, vsync: this);
    _tabController.addListener(_onTabChanged);
    _loadData('leaderboard');
  }

  @override
  void dispose() {
    _tabController.dispose();
    super.dispose();
  }

  void _onTabChanged() {
    if (_tabController.indexIsChanging) return;
    const tabs = ['leaderboard', 'national', 'school', 'city'];
    _loadData(tabs[_tabController.index]);
  }

  Future<void> _loadData(String type) async {
    setState(() {
      _isLoading = true;
    });

    try {
      dynamic data;
      switch (type) {
        case 'leaderboard':
          data = await ApiService.getLeaderboard();
          final list = data is List ? data : (data['results'] as List? ?? []);
          _currentList = list.map((e) => RankedUser.fromJson(e)).toList();
          break;
        case 'national':
          data = await ApiService.getNationalRanking();
          final list = data['results'] as List? ?? [];
          _currentList = list.map((e) => RankedUser.fromJson(e)).toList();
          break;
        case 'school':
          data = await ApiService.getSchoolRanking();
          final list = data['results'] as List? ?? [];
          _currentList = list.map((e) => RankedUser.fromJson(e)).toList();
          break;
        case 'city':
          data = await ApiService.getCityRanking();
          final list = data['results'] as List? ?? [];
          _currentList = list.map((e) => RankedUser.fromJson(e)).toList();
          break;
      }
      setState(() => _isLoading = false);
    } catch (e) {
      setState(() => _isLoading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Rankings'),
        bottom: TabBar(
          controller: _tabController,
          tabs: const [
            Tab(text: 'Top 10'),
            Tab(text: 'National'),
            Tab(text: 'School'),
            Tab(text: 'City'),
          ],
        ),
      ),
      body: _isLoading
          ? const Center(child: CircularProgressIndicator())
          : _currentList.isEmpty
              ? const Center(child: Text('No rankings yet'))
              : ListView.builder(
                  padding: const EdgeInsets.all(16),
                  itemCount: _currentList.length,
                  itemBuilder: (context, index) => _buildRankCard(_currentList[index]),
                ),
    );
  }

  Widget _buildRankCard(RankedUser user) {
    Color? medalColor;
    IconData medalIcon = Icons.emoji_events;

    if (user.rank == 1) {
      medalColor = const Color(0xFFFFD700); // Gold
    } else if (user.rank == 2) {
      medalColor = const Color(0xFFC0C0C0); // Silver
    } else if (user.rank == 3) {
      medalColor = const Color(0xFFCD7F32); // Bronze
    }

    return Card(
      margin: const EdgeInsets.only(bottom: 8),
      child: ListTile(
        leading: SizedBox(
          width: 48,
          child: Center(
            child: user.rank <= 3
                ? Icon(medalIcon, color: medalColor, size: 36)
                : Text('#${user.rank}', style: const TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
          ),
        ),
        title: Text(user.fullName, style: const TextStyle(fontWeight: FontWeight.bold)),
        subtitle: Text('${user.schoolName} - ${user.cityName}'),
        trailing: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          crossAxisAlignment: CrossAxisAlignment.end,
          children: [
            Text('${user.totalScore.toStringAsFixed(1)}%', style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 16)),
            Text('${user.examsTaken} exams', style: const TextStyle(fontSize: 12, color: Colors.grey)),
          ],
        ),
      ),
    );
  }
}
