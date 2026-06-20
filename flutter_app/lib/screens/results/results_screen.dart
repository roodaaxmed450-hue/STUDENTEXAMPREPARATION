import 'package:flutter/material.dart';
import '../../services/api_service.dart';
import '../../models/models.dart';

class ResultsScreen extends StatefulWidget {
  const ResultsScreen({super.key});

  @override
  State<ResultsScreen> createState() => _ResultsScreenState();
}

class _ResultsScreenState extends State<ResultsScreen> {
  List<ExamResult> _results = [];
  Map<String, dynamic>? _analytics;
  bool _isLoading = true;
  bool _showAnalytics = false;

  @override
  void initState() {
    super.initState();
    _loadData();
  }

  Future<void> _loadData() async {
    try {
      final resultsData = await ApiService.getResults();
      final analyticsData = await ApiService.getAnalytics();
      setState(() {
        final resultsList = resultsData['results'] as List? ?? [];
        _results = resultsList.map((e) => ExamResult.fromJson(e)).toList();
        _analytics = analyticsData;
        _isLoading = false;
      });
    } catch (e) {
      setState(() => _isLoading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Results & Analytics'),
        actions: [
          TextButton.icon(
            onPressed: () => setState(() => _showAnalytics = !_showAnalytics),
            icon: Icon(_showAnalytics ? Icons.list : Icons.analytics, color: Colors.white),
            label: Text(_showAnalytics ? 'Results' : 'Analytics', style: const TextStyle(color: Colors.white)),
          ),
        ],
      ),
      body: _isLoading
          ? const Center(child: CircularProgressIndicator())
          : _showAnalytics
              ? _buildAnalytics()
              : _buildResultsList(),
    );
  }

  Widget _buildAnalytics() {
    if (_analytics == null) return const Center(child: Text('No analytics data'));

    final subjectPerf = _analytics!['subject_performance'] as List? ?? [];
    final weakSubjects = _analytics!['weak_subjects'] as List? ?? [];
    final trend = _analytics!['score_trend'] as List? ?? [];

    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        Card(
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Column(
              children: [
                Text('Average Score', style: Theme.of(context).textTheme.titleMedium),
                const SizedBox(height: 8),
                Text('${(_analytics!['average_score'] ?? 0).toStringAsFixed(1)}%',
                    style: const TextStyle(fontSize: 40, fontWeight: FontWeight.bold, color: Colors.blue)),
                const SizedBox(height: 4),
                Text('${_analytics!['total_exams'] ?? 0} exams taken'),
              ],
            ),
          ),
        ),
        const SizedBox(height: 16),
        Card(
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Text('Subject Performance', style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
                const SizedBox(height: 12),
                if (subjectPerf.isEmpty) const Text('No data yet'),
                ...subjectPerf.map<Widget>((s) => Padding(
                      padding: const EdgeInsets.only(bottom: 8),
                      child: Row(
                        children: [
                          Expanded(flex: 2, child: Text(s['exam__subject__name'] ?? '')),
                          Expanded(
                            flex: 3,
                            child: LinearProgressIndicator(
                              value: ((s['avg_score'] ?? 0) / 100).clamp(0.0, 1.0),
                              backgroundColor: Colors.grey.shade200,
                              color: (s['avg_score'] ?? 0) >= 70 ? Colors.green : Colors.orange,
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
        ),
        if (weakSubjects.isNotEmpty) ...[
          const SizedBox(height: 16),
          Card(
            color: Colors.red.shade50,
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Text('Weak Subjects', style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold, color: Colors.red)),
                  const SizedBox(height: 8),
                  ...weakSubjects.map<Widget>((s) => ListTile(
                        contentPadding: EdgeInsets.zero,
                        leading: const Icon(Icons.warning, color: Colors.red),
                        title: Text(s['exam__subject__name'] ?? ''),
                        subtitle: Text('Average: ${(s['avg_score'] ?? 0).toStringAsFixed(0)}%'),
                      )),
                ],
              ),
            ),
          ),
        ],
        if (trend.isNotEmpty) ...[
          const SizedBox(height: 16),
          Card(
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Text('Score Trend', style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
                  const SizedBox(height: 12),
                  SizedBox(
                    height: 120,
                    child: Row(
                      crossAxisAlignment: CrossAxisAlignment.end,
                      children: trend.map<Widget>((t) {
                        final score = (t['score'] ?? 0).toDouble();
                        return Expanded(
                          child: Container(
                            margin: const EdgeInsets.symmetric(horizontal: 2),
                            height: (score / 100 * 100).clamp(5.0, 100.0),
                            decoration: BoxDecoration(
                              color: score >= 70 ? Colors.green : Colors.orange,
                              borderRadius: const BorderRadius.vertical(top: Radius.circular(4)),
                            ),
                          ),
                        );
                      }).toList(),
                    ),
                  ),
                ],
              ),
            ),
          ),
        ],
      ],
    );
  }

  Widget _buildResultsList() {
    if (_results.isEmpty) return const Center(child: Text('No results yet. Take an exam!'));

    return ListView.builder(
      padding: const EdgeInsets.all(16),
      itemCount: _results.length,
      itemBuilder: (context, index) {
        final result = _results[index];
        return Card(
          margin: const EdgeInsets.only(bottom: 12),
          child: ListTile(
            leading: CircleAvatar(
              backgroundColor: result.percentage >= 70 ? Colors.green : result.percentage >= 50 ? Colors.orange : Colors.red,
              child: Text('${result.percentage.toStringAsFixed(0)}%', style: const TextStyle(fontSize: 11, color: Colors.white)),
            ),
            title: Text(result.examTitle, style: const TextStyle(fontWeight: FontWeight.bold)),
            subtitle: Text('${result.correctAnswers}/${result.totalQuestions} correct'),
            trailing: Column(
              mainAxisAlignment: MainAxisAlignment.center,
              crossAxisAlignment: CrossAxisAlignment.end,
              children: [
                Text('${result.score.toStringAsFixed(1)} pts'),
                Text(_formatDuration(result.timeTakenSeconds), style: const TextStyle(fontSize: 12, color: Colors.grey)),
              ],
            ),
          ),
        );
      },
    );
  }

  String _formatDuration(int seconds) {
    final m = seconds ~/ 60;
    final s = seconds % 60;
    return '${m}m ${s}s';
  }
}
