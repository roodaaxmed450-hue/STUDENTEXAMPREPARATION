import 'dart:async';
import 'package:flutter/material.dart';
import '../../services/api_service.dart';
import '../../models/models.dart';

class ExamScreen extends StatefulWidget {
  final int examId;
  final String examTitle;

  const ExamScreen({super.key, required this.examId, required this.examTitle});

  @override
  State<ExamScreen> createState() => _ExamScreenState();
}

class _ExamScreenState extends State<ExamScreen> {
  Exam? _exam;
  bool _isLoading = true;
  bool _examStarted = false;
  int _currentQuestionIndex = 0;
  final Map<int, String> _answers = {};
  int _remainingSeconds = 0;
  Timer? _timer;
  bool _submitting = false;

  @override
  void initState() {
    super.initState();
    _loadExam();
  }

  @override
  void dispose() {
    _timer?.cancel();
    super.dispose();
  }

  Future<void> _loadExam() async {
    try {
      final data = await ApiService.startExam(widget.examId);
      setState(() {
        _exam = Exam.fromJson(data);
        _remainingSeconds = _exam!.durationMinutes * 60;
        _isLoading = false;
      });
    } catch (e) {
      setState(() => _isLoading = false);
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text('Error: $e')));
      }
    }
  }

  void _startExam() {
    setState(() => _examStarted = true);
    if (_exam!.isMock) {
      _timer = Timer.periodic(const Duration(seconds: 1), (timer) {
        setState(() {
          _remainingSeconds--;
          if (_remainingSeconds <= 0) {
            timer.cancel();
            _submitExam();
          }
        });
      });
    }
  }

  Future<void> _submitExam() async {
    _timer?.cancel();
    setState(() => _submitting = true);

    try {
      final answersList = _answers.entries.map((e) => {
        'question_id': e.key,
        'answer': e.value,
      }).toList();

      final result = await ApiService.submitExam(widget.examId, {
        'answers': answersList,
        'time_taken_seconds': (_exam!.durationMinutes * 60) - _remainingSeconds,
      });

      if (mounted) {
        Navigator.pop(context, result);
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text('Error: $e'), backgroundColor: Colors.red));
        setState(() => _submitting = false);
      }
    }
  }

  String _formatTime(int seconds) {
    final m = seconds ~/ 60;
    final s = seconds % 60;
    return '${m.toString().padLeft(2, '0')}:${s.toString().padLeft(2, '0')}';
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text(widget.examTitle)),
      body: _isLoading
          ? const Center(child: CircularProgressIndicator())
          : _submitting
              ? const Center(child: Column(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    CircularProgressIndicator(),
                    SizedBox(height: 16),
                    Text('Submitting exam...'),
                  ],
                ))
              : !_examStarted
                  ? _buildStartScreen()
                  : _buildExamContent(),
    );
  }

  Widget _buildStartScreen() {
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(32),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(Icons.quiz, size: 80, color: Theme.of(context).primaryColor),
            const SizedBox(height: 24),
            Text(widget.examTitle, style: const TextStyle(fontSize: 24, fontWeight: FontWeight.bold), textAlign: TextAlign.center),
            const SizedBox(height: 16),
            Text('${_exam!.questionCount} Questions', style: const TextStyle(fontSize: 18)),
            Text('${_exam!.durationMinutes} Minutes', style: const TextStyle(fontSize: 18)),
            if (_exam!.isMock) ...[
              const SizedBox(height: 8),
              Container(
                padding: const EdgeInsets.all(12),
                decoration: BoxDecoration(color: Colors.orange.shade50, borderRadius: BorderRadius.circular(8)),
                child: const Text('This is a timed mock exam. Questions are randomized.',
                    style: TextStyle(color: Colors.orange), textAlign: TextAlign.center),
              ),
            ],
            const SizedBox(height: 32),
            SizedBox(
              width: double.infinity,
              height: 50,
              child: ElevatedButton(
                onPressed: _startExam,
                child: const Text('START EXAM', style: TextStyle(fontSize: 18)),
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildExamContent() {
    final questions = _exam!.examQuestions;
    if (questions.isEmpty) return const Center(child: Text('No questions'));

    final currentQ = questions[_currentQuestionIndex].question;

    return Column(
      children: [
        // Timer bar
        if (_exam!.isMock)
          Container(
            padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
            color: _remainingSeconds < 60 ? Colors.red.shade100 : Colors.blue.shade50,
            child: Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Text('Time Remaining', style: TextStyle(
                  color: _remainingSeconds < 60 ? Colors.red : Colors.blue,
                  fontWeight: FontWeight.bold,
                )),
                Text(_formatTime(_remainingSeconds), style: TextStyle(
                  fontSize: 20,
                  color: _remainingSeconds < 60 ? Colors.red : Colors.blue,
                  fontWeight: FontWeight.bold,
                )),
              ],
            ),
          ),

        // Progress bar
        LinearProgressIndicator(
          value: (_currentQuestionIndex + 1) / questions.length,
          backgroundColor: Colors.grey.shade200,
        ),

        // Question navigation dots
        SizedBox(
          height: 40,
          child: ListView.builder(
            scrollDirection: Axis.horizontal,
            padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
            itemCount: questions.length,
            itemBuilder: (_, i) => GestureDetector(
              onTap: () => setState(() => _currentQuestionIndex = i),
              child: Container(
                width: 32,
                height: 32,
                margin: const EdgeInsets.symmetric(horizontal: 2),
                decoration: BoxDecoration(
                  shape: BoxShape.circle,
                  color: _answers.containsKey(questions[i].question.id)
                      ? Colors.green
                      : i == _currentQuestionIndex
                          ? Theme.of(context).primaryColor
                          : Colors.grey.shade300,
                ),
                child: Center(
                  child: Text('${i + 1}', style: TextStyle(
                    color: _answers.containsKey(questions[i].question.id) || i == _currentQuestionIndex
                        ? Colors.white : Colors.black54,
                    fontSize: 12,
                  )),
                ),
              ),
            ),
          ),
        ),

        // Question content
        Expanded(
          child: SingleChildScrollView(
            padding: const EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text('Question ${_currentQuestionIndex + 1} of ${questions.length}',
                    style: const TextStyle(color: Colors.grey, fontSize: 14)),
                const SizedBox(height: 12),
                Text(currentQ.questionText, style: const TextStyle(fontSize: 18)),
                const SizedBox(height: 20),
                ...currentQ.options.map((option) => Padding(
                      padding: const EdgeInsets.only(bottom: 8),
                      child: InkWell(
                        onTap: () => setState(() => _answers[currentQ.id] = option.key),
                        child: Container(
                          width: double.infinity,
                          padding: const EdgeInsets.all(16),
                          decoration: BoxDecoration(
                            border: Border.all(
                              color: _answers[currentQ.id] == option.key
                                  ? Theme.of(context).primaryColor
                                  : Colors.grey.shade300,
                              width: 2,
                            ),
                            borderRadius: BorderRadius.circular(12),
                            color: _answers[currentQ.id] == option.key
                                ? Theme.of(context).primaryColor.withValues(alpha: 0.1)
                                : null,
                          ),
                          child: Row(
                            children: [
                              Container(
                                width: 28,
                                height: 28,
                                decoration: BoxDecoration(
                                  shape: BoxShape.circle,
                                  color: _answers[currentQ.id] == option.key
                                      ? Theme.of(context).primaryColor
                                      : Colors.grey.shade300,
                                ),
                                child: Center(
                                  child: Text(option.key, style: TextStyle(
                                    color: _answers[currentQ.id] == option.key ? Colors.white : Colors.black54,
                                    fontWeight: FontWeight.bold,
                                  )),
                                ),
                              ),
                              const SizedBox(width: 12),
                              Expanded(child: Text(option.value, style: const TextStyle(fontSize: 16))),
                            ],
                          ),
                        ),
                      ),
                    )),
              ],
            ),
          ),
        ),

        // Navigation buttons
        Padding(
          padding: const EdgeInsets.all(16),
          child: Row(
            children: [
              if (_currentQuestionIndex > 0)
                Expanded(
                  child: OutlinedButton(
                    onPressed: () => setState(() => _currentQuestionIndex--),
                    child: const Text('Previous'),
                  ),
                ),
              if (_currentQuestionIndex > 0) const SizedBox(width: 12),
              if (_currentQuestionIndex < questions.length - 1)
                Expanded(
                  child: ElevatedButton(
                    onPressed: () => setState(() => _currentQuestionIndex++),
                    child: const Text('Next'),
                  ),
                )
              else
                Expanded(
                  child: ElevatedButton(
                    onPressed: _answers.length == questions.length ? _submitExam : null,
                    style: ElevatedButton.styleFrom(backgroundColor: Colors.green),
                    child: Text('Submit (${_answers.length}/${questions.length})'),
                  ),
                ),
            ],
          ),
        ),
      ],
    );
  }
}
