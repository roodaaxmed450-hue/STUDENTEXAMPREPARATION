import 'package:flutter/material.dart';
import '../../services/api_service.dart';
import '../../models/models.dart';

class UniversityScreen extends StatefulWidget {
  const UniversityScreen({super.key});

  @override
  State<UniversityScreen> createState() => _UniversityScreenState();
}

class _UniversityScreenState extends State<UniversityScreen> with SingleTickerProviderStateMixin {
  late TabController _tabController;
  List<University> _universities = [];
  List<Scholarship> _scholarships = [];
  bool _isLoading = true;

  @override
  void initState() {
    super.initState();
    _tabController = TabController(length: 2, vsync: this);
    _loadData();
  }

  @override
  void dispose() {
    _tabController.dispose();
    super.dispose();
  }

  Future<void> _loadData() async {
    try {
      final uniData = await ApiService.getUniversities();
      final schData = await ApiService.getScholarships();
      setState(() {
        final uniList = uniData['results'] as List? ?? [];
        final schList = schData['results'] as List? ?? [];
        _universities = uniList.map((e) => University.fromJson(e)).toList();
        _scholarships = schList.map((e) => Scholarship.fromJson(e)).toList();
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
        title: const Text('Higher Education'),
        bottom: TabBar(
          controller: _tabController,
          tabs: const [Tab(text: 'Universities'), Tab(text: 'Scholarships')],
        ),
      ),
      body: _isLoading
          ? const Center(child: CircularProgressIndicator())
          : TabBarView(
              controller: _tabController,
              children: [
                _buildUniversityList(),
                _buildScholarshipList(),
              ],
            ),
    );
  }

  Widget _buildUniversityList() {
    if (_universities.isEmpty) return const Center(child: Text('No universities'));

    return ListView.builder(
      padding: const EdgeInsets.all(16),
      itemCount: _universities.length,
      itemBuilder: (context, index) {
        final uni = _universities[index];
        return Card(
          margin: const EdgeInsets.only(bottom: 12),
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(uni.name, style: const TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
                const SizedBox(height: 4),
                Row(children: [
                  const Icon(Icons.location_on, size: 16, color: Colors.grey),
                  const SizedBox(width: 4),
                  Text(uni.location, style: const TextStyle(color: Colors.grey)),
                ]),
                if (uni.requirements.isNotEmpty) ...[
                  const SizedBox(height: 8),
                  Container(
                    padding: const EdgeInsets.all(8),
                    decoration: BoxDecoration(color: Colors.blue.shade50, borderRadius: BorderRadius.circular(8)),
                    child: Row(children: [
                      const Icon(Icons.info_outline, size: 16, color: Colors.blue),
                      const SizedBox(width: 8),
                      Expanded(child: Text('Requirements: ${uni.requirements}', style: const TextStyle(fontSize: 13))),
                    ]),
                  ),
                ],
                const SizedBox(height: 8),
                Row(
                  mainAxisAlignment: MainAxisAlignment.end,
                  children: [
                    if (uni.scholarshipCount > 0)
                      Text('${uni.scholarshipCount} scholarships', style: const TextStyle(color: Colors.green)),
                    const SizedBox(width: 8),
                    ElevatedButton(
                      onPressed: () => _showApplyDialog(context, universityId: uni.id),
                      child: const Text('Apply'),
                    ),
                  ],
                ),
              ],
            ),
          ),
        );
      },
    );
  }

  Widget _buildScholarshipList() {
    if (_scholarships.isEmpty) return const Center(child: Text('No scholarships'));

    return ListView.builder(
      padding: const EdgeInsets.all(16),
      itemCount: _scholarships.length,
      itemBuilder: (context, index) {
        final sch = _scholarships[index];
        return Card(
          margin: const EdgeInsets.only(bottom: 12),
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(sch.title, style: const TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
                if (sch.universityName.isNotEmpty)
                  Text('at ${sch.universityName}', style: const TextStyle(color: Colors.grey)),
                const SizedBox(height: 8),
                if (sch.amount != null)
                  Text('Amount: \$${sch.amount!.toStringAsFixed(0)}', style: const TextStyle(fontSize: 16, color: Colors.green, fontWeight: FontWeight.bold)),
                if (sch.eligibilityCriteria.isNotEmpty)
                  Padding(
                    padding: const EdgeInsets.only(top: 8),
                    child: Text('Eligibility: ${sch.eligibilityCriteria}'),
                  ),
                if (sch.deadline != null)
                  Padding(
                    padding: const EdgeInsets.only(top: 4),
                    child: Text('Deadline: ${sch.deadline}', style: const TextStyle(color: Colors.red)),
                  ),
                const SizedBox(height: 8),
                Align(
                  alignment: Alignment.centerRight,
                  child: ElevatedButton(
                    onPressed: () => _showApplyDialog(context, scholarshipId: sch.id),
                    child: const Text('Apply'),
                  ),
                ),
              ],
            ),
          ),
        );
      },
    );
  }

  void _showApplyDialog(BuildContext context, {int? universityId, int? scholarshipId}) {
    final messageController = TextEditingController();

    showDialog(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('Apply'),
        content: TextField(
          controller: messageController,
          decoration: const InputDecoration(labelText: 'Application message (optional)', alignLabelWithHint: true),
          maxLines: 3,
        ),
        actions: [
          TextButton(onPressed: () => Navigator.pop(ctx), child: const Text('Cancel')),
          ElevatedButton(
            onPressed: () async {
              try {
                final data = <String, dynamic>{'message': messageController.text};
                if (universityId != null) data['university'] = universityId;
                if (scholarshipId != null) data['scholarship'] = scholarshipId;
                await ApiService.applyToUniversity(data);
                if (ctx.mounted) {
                  Navigator.pop(ctx);
                  ScaffoldMessenger.of(context).showSnackBar(
                    const SnackBar(content: Text('Application submitted!')),
                  );
                }
              } catch (e) {
                if (ctx.mounted) {
                  Navigator.pop(ctx);
                  ScaffoldMessenger.of(context).showSnackBar(
                    SnackBar(content: Text('Error: $e'), backgroundColor: Colors.red),
                  );
                }
              }
            },
            child: const Text('Submit'),
          ),
        ],
      ),
    );
  }
}
