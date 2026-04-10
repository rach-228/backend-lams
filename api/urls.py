from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

# Import des vues principales
from . import views

# Import des vues de monétisation
from .views_monetization import (
    ProductRecommendationView, 
    StyleValidationView, 
    PurchaseTransactionView, 
    MentorSubscriptionView
)
# Import temporaire pour le mentor status et assistant
from .views_temp import MentorStatusTempView as MentorStatusView, StyleAssistantTempView as StyleAssistantView
# Import des vues de métriques
from .views_metrics import ProfileMetricsView, UserMetricsView

# Import des vues IA
from .views_ai import analyze_style, test_ai

# Import des vues
from .views import (

    # AUTH
    RegisterView,
    LoginView,
    VerifyOTPView,

    # PROFILE
    MyProfileView,
    UserProfileView,
    UpdateProfilePhotoView,

    # POSTS / FEED
    CreatePostView,
    FeedView,

    # SOCIAL
    ToggleFollowView,
    FollowUserView,
    UnfollowUserView,
    FollowStatusView,
    ToggleLikeView,
    CreateCommentView,

    # PHOTO & EVALUATION
    PhotoUploadView,
    CreateEvaluationView,
    EvaluationDetailView,
    HistoryView,
)

urlpatterns = [

    # ============================
    # AUTHENTIFICATION
    # ============================

    path("register/", RegisterView.as_view(), name="register"),
    path("login/", LoginView.as_view(), name="login"),
    path("verify-otp/", VerifyOTPView.as_view(), name="verify-otp"),

    # ============================
    # PROFILE
    # ============================
    #  🔥 PROFIL DU USER CONNECTÉ (IMPORTANT)
    # ============================
    path("profile/me/", MyProfileView.as_view(), name="my-profile"),
    path("profile/<int:user_id>/", UserProfileView.as_view(), name="user-profile"),
    
    # FOLLOW/UNFOLLOW
    path("unfollow/<int:user_id>/", ToggleFollowView.as_view(), name="unfollow"),
    path("follow-user/<int:user_id>/", FollowUserView.as_view(), name="follow-user"),
    
    # METTRE À JOUR LA PHOTO DE PROFIL
    # ============================
    path("profile/photo/", UpdateProfilePhotoView.as_view(), name="update-profile-photo"),

    # ============================
    # PHOTO UPLOAD
    # ============================

    path("upload-photo/", PhotoUploadView.as_view(), name="upload-photo"),

    # ============================
    # MÉTRIQUES
    # ============================
    
    # Métriques du profil (base de données)
    path("profile/metrics/", ProfileMetricsView.as_view(), name="profile-metrics"),
    path("profile/<int:user_id>/metrics/", UserMetricsView.as_view(), name="user-metrics"),

    # ============================
    # MONÉTISATION
    # ============================
    
    # Assistant IA Style (temporaire)
    path("style-assistant/", MentorStatusView.as_view(), name="style-assistant"),
    path("style-assistant/recommendations/", ProductRecommendationView.as_view(), name="product-recommendations"),
    
    # Programme Mentor (temporaire)
    path("mentor-status/", MentorStatusView.as_view(), name="mentor-status"),
    path("style-validation/", StyleValidationView.as_view(), name="style-validation"),
    
    # Transactions et Abonnements
    path("purchase/", PurchaseTransactionView.as_view(), name="purchase-transaction"),
    path("mentor-subscription/", MentorSubscriptionView.as_view(), name="mentor-subscription"),

    # ============================
    # EVALUATION
    # ============================

    path("create-evaluation/", CreateEvaluationView.as_view(), name="create-evaluation"),
    path("evaluation/<int:eval_id>/", EvaluationDetailView.as_view(), name="evaluation-detail"),
    path("history/", HistoryView.as_view(), name="history"),

    # ============================
    # IA STYLE ANALYSIS
    # ============================
    
    path("analyze-style/", analyze_style, name="analyze-style"),
    path("test-ai/", test_ai, name="test-ai"),

    # ============================
    # POSTS / FEED
    # ============================

    path("posts/create/", CreatePostView.as_view(), name="create-post"),
    path("feed/", FeedView.as_view(), name="feed"),

    # ============================
    # SOCIAL
    # ============================

    # FOLLOW / UNFOLLOW
    path("follow/<int:user_id>/", FollowUserView.as_view(), name="follow-user"),
    path("unfollow/<int:user_id>/", UnfollowUserView.as_view(), name="unfollow-user"),
    path("follow-status/<int:user_id>/", FollowStatusView.as_view(), name="follow-status"),
    path("toggle-follow/<int:user_id>/", ToggleFollowView.as_view(), name="toggle-follow"),

    # LIKE / COMMENT
    path("like/<int:post_id>/", ToggleLikeView.as_view(), name="toggle-like"),
    path("comment/<int:post_id>/", CreateCommentView.as_view(), name="create-comment"),
]
