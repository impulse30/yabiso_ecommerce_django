import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from django.db.models import Count, Sum
from django.contrib.auth.models import User
from .models import Product, UserInteraction, UserCluster

class RecommendationService:
    @staticmethod
    def preprocess_data():
        """
        Converts UserInteraction data into a user-product matrix.
        """
        interactions = UserInteraction.objects.all().values('user_id', 'product_id', 'interaction_type')
        if not interactions:
            return None

        df = pd.DataFrame(list(interactions))

        # Assign weights to interaction types
        weights = {'VIEW': 1, 'CART': 3, 'PURCHASE': 5}
        df['score'] = df['interaction_type'].map(weights)

        # Aggregate scores per user/product
        user_product_matrix = df.pivot_table(index='user_id', columns='product_id', values='score', aggfunc='sum').fillna(0)

        return user_product_matrix

    @staticmethod
    def train_clustering_model(n_clusters=5):
        """
        Trains a K-Means model on user behavior and updates UserCluster assignments.
        """
        matrix = RecommendationService.preprocess_data()
        if matrix is None or len(matrix) < n_clusters:
            # Not enough data to cluster effectively
            if matrix is not None and len(matrix) > 0:
                user_ids = matrix.index
                users = User.objects.filter(id__in=user_ids)
                for user in users:
                    UserCluster.objects.update_or_create(user=user, defaults={'cluster_id': 0})
            return False

        kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init='auto')
        clusters = kmeans.fit_predict(matrix)

        # Update UserCluster assignments in DB
        user_ids = matrix.index
        user_map = {u.id: u for u in User.objects.filter(id__in=user_ids)}

        for user_id, cluster_id in zip(user_ids, clusters):
            user = user_map.get(user_id)
            if user:
                UserCluster.objects.update_or_create(user=user, defaults={'cluster_id': int(cluster_id)})

        return True

    @staticmethod
    def get_recommendations(user, limit=5):
        """
        Returns recommended products for a user based on their cluster's popular products.
        """
        try:
            user_cluster = UserCluster.objects.get(user=user)
        except UserCluster.DoesNotExist:
            # Fallback to general popular products if user has no cluster
            return Product.objects.annotate(interaction_count=Count('interactions')).order_by('-interaction_count')[:limit]

        # Find users in the same cluster
        peer_users = UserCluster.objects.filter(cluster_id=user_cluster.cluster_id).values_list('user_id', flat=True)

        # Find products popular among these users that the current user hasn't purchased yet
        # We rank by the number of interactions within the cluster
        recommended_products = Product.objects.filter(
            interactions__user_id__in=peer_users
        ).annotate(
            cluster_score=Count('interactions')
        ).exclude(
            interactions__user=user, interactions__interaction_type='PURCHASE'
        ).order_by('-cluster_score').distinct()[:limit]

        if not recommended_products.exists():
             # Fallback
             return Product.objects.all().order_by('?')[:limit]

        return recommended_products
