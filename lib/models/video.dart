class Video {
  const Video({
    required this.id,
    required this.recipeId,
    required this.title,
    required this.youtubeVideoId,
    this.channelName,
    this.youtubeUrl,
    this.isSearchFallback = false,
  });

  final String id;
  final String recipeId;
  final String title;
  final String youtubeVideoId;
  final String? channelName;
  final String? youtubeUrl;
  final bool isSearchFallback;

  String get resolvedUrl {
    if (youtubeUrl != null && youtubeUrl!.isNotEmpty) {
      return youtubeUrl!;
    }
    if (youtubeVideoId.isNotEmpty) {
      return 'https://www.youtube.com/watch?v=$youtubeVideoId';
    }
    final query = Uri.encodeQueryComponent(title);
    return 'https://www.youtube.com/results?search_query=$query';
  }

  factory Video.fromJson(Map<String, dynamic> json) {
    return Video(
      id: json['id'] as String,
      recipeId: json['recipeId'] as String,
      title: json['title'] as String,
      youtubeVideoId: json['youtubeVideoId'] as String? ?? '',
      channelName: json['channelName'] as String?,
      youtubeUrl: json['youtubeUrl'] as String?,
      isSearchFallback: json['isSearchFallback'] as bool? ?? false,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'recipeId': recipeId,
      'title': title,
      'youtubeVideoId': youtubeVideoId,
      'channelName': channelName,
      'youtubeUrl': youtubeUrl,
      'isSearchFallback': isSearchFallback,
    };
  }
}
