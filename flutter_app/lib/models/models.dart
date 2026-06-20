class City {
  final int id;
  final String name;
  final int schoolCount;

  City({required this.id, required this.name, this.schoolCount = 0});

  factory City.fromJson(Map<String, dynamic> json) => City(
        id: json['id'],
        name: json['name'],
        schoolCount: json['school_count'] ?? 0,
      );
}

class School {
  final int id;
  final String name;
  final int? cityId;
  final String cityName;
  final int? managerId;
  final String? managerName;
  final int studentCount;
  final bool isActive;

  School({
    required this.id,
    required this.name,
    this.cityId,
    this.cityName = '',
    this.managerId,
    this.managerName,
    this.studentCount = 0,
    this.isActive = true,
  });

  factory School.fromJson(Map<String, dynamic> json) => School(
        id: json['id'],
        name: json['name'],
        cityId: json['city'],
        cityName: json['city_name'] ?? '',
        managerId: json['manager'],
        managerName: json['manager_name'],
        studentCount: json['student_count'] ?? 0,
        isActive: json['is_active'] ?? true,
      );
}

/// Represents a past GC exam year with its subjects
class ExamYear {
  final int examYear;
  final int examCount;
  final int subjectCount;
  final List<String> subjects;

  ExamYear({
    required this.examYear,
    this.examCount = 0,
    this.subjectCount = 0,
    this.subjects = const [],
  });

  factory ExamYear.fromJson(Map<String, dynamic> json) => ExamYear(
        examYear: json['exam_year'],
        examCount: json['exam_count'] ?? 0,
        subjectCount: json['subject_count'] ?? 0,
        subjects: (json['subjects'] as List?)?.map((e) => e as String).toList() ?? [],
      );
}

/// Subject with its exams for a specific exam year
class SubjectWithExams {
  final int subjectId;
  final String subjectName;
  final int examCount;
  final List<Exam> exams;

  SubjectWithExams({
    required this.subjectId,
    required this.subjectName,
    this.examCount = 0,
    this.exams = const [],
  });

  factory SubjectWithExams.fromJson(Map<String, dynamic> json) => SubjectWithExams(
        subjectId: json['subject_id'],
        subjectName: json['subject_name'] ?? '',
        examCount: json['exam_count'] ?? 0,
        exams: (json['exams'] as List?)?.map((e) => Exam.fromJson(e)).toList() ?? [],
      );
}

class User {
  final int id;
  final String username;
  final String email;
  final String firstName;
  final String lastName;
  final String role;
  final String roleDisplay;
  final String approvalStatus;
  final String approvalStatusDisplay;
  final int? schoolId;
  final String schoolName;
  final String cityName;
  final int? cityId;
  final String avatarUrl;
  final double totalScore;
  final int examsTaken;
  final List<dynamic> badges;

  User({
    required this.id,
    required this.username,
    this.email = '',
    this.firstName = '',
    this.lastName = '',
    this.role = 'student',
    this.roleDisplay = '',
    this.approvalStatus = 'pending',
    this.approvalStatusDisplay = '',
    this.schoolId,
    this.schoolName = '',
    this.cityName = '',
    this.cityId,
    this.avatarUrl = '',
    this.totalScore = 0,
    this.examsTaken = 0,
    this.badges = const [],
  });

  String get fullName => '$firstName $lastName'.trim().isEmpty ? username : '$firstName $lastName';
  bool get isApproved => approvalStatus == 'approved';
  bool get isPending => approvalStatus == 'pending';
  bool get isSchoolManager => role == 'school_manager';
  bool get isAdmin => role == 'admin';

  factory User.fromJson(Map<String, dynamic> json) => User(
        id: json['id'],
        username: json['username'] ?? '',
        email: json['email'] ?? '',
        firstName: json['first_name'] ?? '',
        lastName: json['last_name'] ?? '',
        role: json['role'] ?? 'student',
        roleDisplay: json['role_display'] ?? '',
        approvalStatus: json['approval_status'] ?? 'pending',
        approvalStatusDisplay: json['approval_status_display'] ?? '',
        schoolId: json['school'],
        schoolName: json['school_name'] ?? '',
        cityName: json['city_name'] ?? '',
        cityId: json['city_id'],
        avatarUrl: json['avatar_url'] ?? '',
        totalScore: (json['total_score'] ?? 0).toDouble(),
        examsTaken: json['exams_taken'] ?? 0,
        badges: json['badges'] ?? [],
      );
}

class Subject {
  final int id;
  final String name;
  final String description;
  final int questionCount;
  final int examCount;

  Subject({
    required this.id,
    required this.name,
    this.description = '',
    this.questionCount = 0,
    this.examCount = 0,
  });

  factory Subject.fromJson(Map<String, dynamic> json) => Subject(
        id: json['id'],
        name: json['name'],
        description: json['description'] ?? '',
        questionCount: json['question_count'] ?? 0,
        examCount: json['exam_count'] ?? 0,
      );
}

class Question {
  final int id;
  final int subjectId;
  final String subjectName;
  final String questionText;
  final String optionA;
  final String optionB;
  final String optionC;
  final String optionD;
  final String correctAnswer;
  final String explanation;
  final String difficulty;

  Question({
    required this.id, this.subjectId = 0, this.subjectName = '',
    required this.questionText, required this.optionA, required this.optionB,
    required this.optionC, required this.optionD, this.correctAnswer = '',
    this.explanation = '', this.difficulty = 'medium',
  });

  List<MapEntry<String, String>> get options => [
        MapEntry('A', optionA), MapEntry('B', optionB),
        MapEntry('C', optionC), MapEntry('D', optionD),
      ];

  factory Question.fromJson(Map<String, dynamic> json) => Question(
        id: json['id'], subjectId: json['subject'] ?? 0, subjectName: json['subject_name'] ?? '',
        questionText: json['question_text'] ?? '', optionA: json['option_a'] ?? '',
        optionB: json['option_b'] ?? '', optionC: json['option_c'] ?? '',
        optionD: json['option_d'] ?? '', correctAnswer: json['correct_answer'] ?? '',
        explanation: json['explanation'] ?? '', difficulty: json['difficulty'] ?? 'medium',
      );
}

class Exam {
  final int id;
  final String title;
  final String description;
  final int examYear;
  final int subjectId;
  final String subjectName;
  final int durationMinutes;
  final bool isMock;
  final bool isActive;
  final int questionCount;
  final List<ExamQuestion> examQuestions;

  Exam({
    required this.id, required this.title, this.description = '',
    this.examYear = 0, this.subjectId = 0, this.subjectName = '',
    this.durationMinutes = 60, this.isMock = false, this.isActive = true,
    this.questionCount = 0, this.examQuestions = const [],
  });

  factory Exam.fromJson(Map<String, dynamic> json) => Exam(
        id: json['id'], title: json['title'] ?? '', description: json['description'] ?? '',
        examYear: json['exam_year'] ?? 0, subjectId: json['subject'] ?? 0,
        subjectName: json['subject_name'] ?? '', durationMinutes: json['duration_minutes'] ?? 60,
        isMock: json['is_mock'] ?? false, isActive: json['is_active'] ?? true,
        questionCount: json['question_count'] ?? 0,
        examQuestions: (json['exam_questions'] as List?)?.map((e) => ExamQuestion.fromJson(e)).toList() ?? [],
      );
}

class ExamQuestion {
  final int order;
  final Question question;
  ExamQuestion({required this.order, required this.question});
  factory ExamQuestion.fromJson(Map<String, dynamic> json) => ExamQuestion(
        order: json['order'] ?? 0, question: Question.fromJson(json['question']),
      );
}

class ExamResult {
  final int id;
  final int examId;
  final String examTitle;
  final int examYear;
  final String subjectName;
  final double score;
  final int totalQuestions;
  final int correctAnswers;
  final double percentage;
  final int timeTakenSeconds;
  final String completedAt;
  final Map<String, dynamic>? answers;

  ExamResult({
    required this.id, this.examId = 0, this.examTitle = '',
    this.examYear = 0, this.subjectName = '', this.score = 0,
    this.totalQuestions = 0, this.correctAnswers = 0, this.percentage = 0,
    this.timeTakenSeconds = 0, this.completedAt = '', this.answers,
  });

  factory ExamResult.fromJson(Map<String, dynamic> json) => ExamResult(
        id: json['id'], examId: json['exam'] ?? 0, examTitle: json['exam_title'] ?? '',
        examYear: json['exam_year'] ?? 0, subjectName: json['subject_name'] ?? '',
        score: (json['score'] ?? 0).toDouble(), totalQuestions: json['total_questions'] ?? 0,
        correctAnswers: json['correct_answers'] ?? 0, percentage: (json['percentage'] ?? 0).toDouble(),
        timeTakenSeconds: json['time_taken_seconds'] ?? 0, completedAt: json['completed_at'] ?? '',
        answers: json['answers'],
      );
}

class RankedUser {
  final int id;
  final String username;
  final String fullName;
  final String schoolName;
  final String cityName;
  final double totalScore;
  final int examsTaken;
  final int rank;

  RankedUser({
    required this.id, required this.username, this.fullName = '',
    this.schoolName = '', this.cityName = '',
    this.totalScore = 0, this.examsTaken = 0, this.rank = 0,
  });

  factory RankedUser.fromJson(Map<String, dynamic> json) => RankedUser(
        id: json['id'], username: json['username'] ?? '', fullName: json['full_name'] ?? '',
        schoolName: json['school_name'] ?? '', cityName: json['city_name'] ?? '',
        totalScore: (json['total_score'] ?? 0).toDouble(), examsTaken: json['exams_taken'] ?? 0,
        rank: json['rank'] ?? 0,
      );
}

class University {
  final int id;
  final String name;
  final String location;
  final String description;
  final String requirements;
  final String website;
  final String logoUrl;
  final bool isActive;
  final int scholarshipCount;

  University({
    required this.id, required this.name, this.location = '',
    this.description = '', this.requirements = '', this.website = '',
    this.logoUrl = '', this.isActive = true, this.scholarshipCount = 0,
  });

  factory University.fromJson(Map<String, dynamic> json) => University(
        id: json['id'], name: json['name'], location: json['location'] ?? '',
        description: json['description'] ?? '', requirements: json['requirements'] ?? '',
        website: json['website'] ?? '', logoUrl: json['logo_url'] ?? '',
        isActive: json['is_active'] ?? true, scholarshipCount: json['scholarship_count'] ?? 0,
      );
}

class Scholarship {
  final int id;
  final String title;
  final int? universityId;
  final String universityName;
  final String description;
  final String eligibilityCriteria;
  final double? amount;
  final String? deadline;
  final String applicationUrl;
  final bool isActive;

  Scholarship({
    required this.id, required this.title, this.universityId,
    this.universityName = '', this.description = '', this.eligibilityCriteria = '',
    this.amount, this.deadline, this.applicationUrl = '', this.isActive = true,
  });

  factory Scholarship.fromJson(Map<String, dynamic> json) => Scholarship(
        id: json['id'], title: json['title'], universityId: json['university'],
        universityName: json['university_name'] ?? '', description: json['description'] ?? '',
        eligibilityCriteria: json['eligibility_criteria'] ?? '',
        amount: json['amount'] != null ? (json['amount'] as num).toDouble() : null,
        deadline: json['deadline'], applicationUrl: json['application_url'] ?? '',
        isActive: json['is_active'] ?? true,
      );
}

class AppNotification {
  final int id;
  final String title;
  final String message;
  final String notificationType;
  final bool isRead;
  final String createdAt;

  AppNotification({
    required this.id, required this.title, this.message = '',
    this.notificationType = 'system', this.isRead = false, this.createdAt = '',
  });

  factory AppNotification.fromJson(Map<String, dynamic> json) => AppNotification(
        id: json['id'], title: json['title'], message: json['message'] ?? '',
        notificationType: json['notification_type'] ?? 'system',
        isRead: json['is_read'] ?? false, createdAt: json['created_at'] ?? '',
      );
}
