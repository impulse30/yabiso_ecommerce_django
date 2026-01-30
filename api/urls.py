from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ProductViewSet, InteractionViewSet, RecommendationView, TrainModelView

router = DefaultRouter()
router.register(r'products', ProductViewSet)
router.register(r'interactions', InteractionViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('recommendations/', RecommendationView.as_view(), name='recommendations'),
    path('train/', TrainModelView.as_view(), name='train-model'),
]
