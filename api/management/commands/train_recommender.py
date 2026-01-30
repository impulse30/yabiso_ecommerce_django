from django.core.management.base import BaseCommand
from api.services import RecommendationService

class Command(BaseCommand):
    help = 'Retrains the clustering model for user recommendations'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clusters',
            type=int,
            default=5,
            help='Number of clusters to use'
        )

    def handle(self, *args, **options):
        n_clusters = options['clusters']
        self.stdout.write(f'Starting model training with {n_clusters} clusters...')

        success = RecommendationService.train_clustering_model(n_clusters=n_clusters)

        if success:
            self.stdout.write(self.style.SUCCESS('Successfully trained clustering model and updated user assignments.'))
        else:
            self.stdout.write(self.style.WARNING('Model training failed or not enough data.'))
