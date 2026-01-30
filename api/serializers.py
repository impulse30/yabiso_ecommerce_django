from rest_framework import serializers
from .models import Category, Product, UserInteraction

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = '__all__'

class ProductSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)

    class Meta:
        model = Product
        fields = '__all__'

class UserInteractionSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserInteraction
        fields = ['product', 'interaction_type']

    def create(self, validated_data):
        user = self.context['request'].user
        return UserInteraction.objects.create(user=user, **validated_data)
