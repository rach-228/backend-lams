from api.models import User, Comment, Post
from api.serializers import PostSerializer

post = Post.objects.first()
if post:
    serializer = PostSerializer(post)
    print('Post comments data:')
    for comment in serializer.data.get('comments', []):
        print(f'  {comment["author"]} - followers: {comment.get("followers_count", "NOT_FOUND")}')
