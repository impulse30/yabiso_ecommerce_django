from django.test import TestCase
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from rest_framework import status
from .models import Category, Product, UserInteraction, UserCluster
from .services import RecommendationService

class RecommenderTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()

        # Create categories and products
        self.cat1 = Category.objects.create(name="Electronics")
        self.cat2 = Category.objects.create(name="Books")

        self.prod1 = Product.objects.create(name="Laptop", category=self.cat1, price=1000, description="Powerful laptop")
        self.prod2 = Product.objects.create(name="Smartphone", category=self.cat1, price=500, description="Latest smartphone")
        self.prod3 = Product.objects.create(name="Python Book", category=self.cat2, price=50, description="Learn Python")
        self.prod4 = Product.objects.create(name="Django Book", category=self.cat2, price=60, description="Learn Django")

        # Create users
        self.user1 = User.objects.create_user(username="user1", password="password")
        self.user2 = User.objects.create_user(username="user2", password="password")
        self.user3 = User.objects.create_user(username="user3", password="password")

    def test_clustering_workflow(self):
        # 1. Create interactions
        # User 1 & 2 like electronics
        UserInteraction.objects.create(user=self.user1, product=self.prod1, interaction_type='VIEW')
        UserInteraction.objects.create(user=self.user1, product=self.prod2, interaction_type='PURCHASE')
        UserInteraction.objects.create(user=self.user2, product=self.prod1, interaction_type='CART')

        # User 3 likes books
        UserInteraction.objects.create(user=self.user3, product=self.prod3, interaction_type='PURCHASE')
        UserInteraction.objects.create(user=self.user3, product=self.prod4, interaction_type='VIEW')

        # 2. Train model
        # We need at least 2 clusters for 3 users to see a difference, but K-Means with 2 clusters might work
        success = RecommendationService.train_clustering_model(n_clusters=2)
        self.assertTrue(success)

        # Check if clusters are assigned
        self.assertTrue(UserCluster.objects.filter(user=self.user1).exists())
        self.assertTrue(UserCluster.objects.filter(user=self.user2).exists())
        self.assertTrue(UserCluster.objects.filter(user=self.user3).exists())

        # user1 and user2 should probably be in the same cluster
        cluster1 = UserCluster.objects.get(user=self.user1).cluster_id
        cluster2 = UserCluster.objects.get(user=self.user2).cluster_id
        cluster3 = UserCluster.objects.get(user=self.user3).cluster_id

        self.assertEqual(cluster1, cluster2)
        self.assertNotEqual(cluster1, cluster3)

        # 3. Get recommendations
        recommendations = RecommendationService.get_recommendations(self.user2)
        # user2 should get recommendations similar to user1 (prod2 is purchased by user1)
        # But prod1 is also interacted by user1, but user2 already interacted with prod1 (CART)
        # Our logic recommends popular in cluster.
        self.assertTrue(recommendations.exists())

    def test_api_endpoints(self):
        self.client.force_authenticate(user=self.user1)

        # Test recording interaction
        response = self.client.post('/api/interactions/', {
            'product': self.prod3.id,
            'interaction_type': 'VIEW'
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(UserInteraction.objects.filter(user=self.user1, product=self.prod3).count(), 1)

        # Test getting recommendations
        response = self.client.get('/api/recommendations/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # It should return some products (even if random fallback)
        self.assertTrue(len(response.data) > 0)
