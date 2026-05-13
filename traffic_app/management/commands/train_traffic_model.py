"""
Management command: python manage.py train_traffic_model
"""
from django.core.management.base import BaseCommand
from traffic_app.ml.train_model import train_and_save
from traffic_app.models import TrainingRun


class Command(BaseCommand):
    help = 'Train the Linear Regression traffic model and save metrics to DB.'

    def handle(self, *args, **options):
        self.stdout.write(self.style.NOTICE('Starting model training…'))
        try:
            result = train_and_save()
            TrainingRun.objects.create(
                mae           = result['mae'],
                mse           = result['mse'],
                rmse          = result['rmse'],
                r2_score      = result['r2'],
                train_samples = result['train_samples'],
                test_samples  = result['test_samples'],
                total_samples = result['total_samples'],
            )
            self.stdout.write(self.style.SUCCESS(
                f"Training complete! MAE={result['mae']} | RMSE={result['rmse']} | R²={result['r2']}"
            ))
        except Exception as exc:
            self.stderr.write(self.style.ERROR(f'Training failed: {exc}'))
            raise
