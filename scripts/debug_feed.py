from api.models import Post, Photo, Evaluation

print('=== POSTS ===')
for post in Post.objects.all():
    print(f'Post {post.id}: {post.author.username} - Photo: {post.photo}')
    if hasattr(post, 'evaluation'):
        print(f'  -> Evaluation: {post.evaluation}')
    else:
        print(f'  -> PAS d\'évaluation')

print('\n=== PHOTOS ===')
for photo in Photo.objects.all():
    print(f'Photo {photo.id}: {photo}')
    if hasattr(photo, 'evaluation'):
        eval_obj = photo.evaluation
        print(f'  -> Evaluation: score={eval_obj.final_score}, style={eval_obj.detected_style}')
    else:
        print(f'  -> PAS d\'évaluation')

print('\n=== EVALUATIONS ===')
for eval_obj in Evaluation.objects.all():
    print(f'Evaluation {eval_obj.id}: score={eval_obj.final_score}, style={eval_obj.detected_style}, photo={eval_obj.photo}')
