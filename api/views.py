from rest_framework import viewsets, views, response, permissions, status
from .models import Product, UserInteraction
from .serializers import ProductSerializer, UserInteractionSerializer
from .services import RecommendationService

class ProductViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [permissions.AllowAny]

class InteractionViewSet(viewsets.ModelViewSet):
    queryset = UserInteraction.objects.all()
    serializer_class = UserInteractionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return self.queryset.filter(user=self.request.user)

class RecommendationView(views.APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        limit = request.query_params.get('limit', 5)
        try:
            limit = int(limit)
        except ValueError:
            limit = 5

        recommendations = RecommendationService.get_recommendations(request.user, limit=limit)
        serializer = ProductSerializer(recommendations, many=True)
        return response.Response(serializer.data)

class TrainModelView(views.APIView):
    """
    Endpoint to manually trigger model training (for demo purposes).
    In production, this should be a background task.
    """
    permission_classes = [permissions.IsAdminUser]

    def post(self, request):
        success = RecommendationService.train_clustering_model()
        if success:
            return response.Response({"message": "Model trained successfully"}, status=status.HTTP_200_OK)
        return response.Response({"message": "Not enough data to train model"}, status=status.HTTP_400_BAD_REQUEST)
