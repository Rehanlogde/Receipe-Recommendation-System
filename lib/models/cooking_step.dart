class CookingStep {
  const CookingStep({
    required this.order,
    required this.instruction,
    this.durationMinutes,
  });

  final int order;
  final String instruction;
  final int? durationMinutes;

  factory CookingStep.fromJson(Map<String, dynamic> json) {
    return CookingStep(
      order: (json['order'] as num?)?.toInt() ?? 1,
      instruction: json['instruction']?.toString() ?? '',
      durationMinutes: (json['durationMinutes'] as num?)?.toInt(),
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'order': order,
      'instruction': instruction,
      'durationMinutes': durationMinutes,
    };
  }
}
