from django.db import models

class TrainingRun(models.Model):
    trained_at    = models.DateTimeField(auto_now_add=True)
    mae           = models.FloatField()
    mse           = models.FloatField()
    rmse          = models.FloatField()
    r2_score      = models.FloatField()
    train_samples = models.IntegerField()
    test_samples  = models.IntegerField()
    total_samples = models.IntegerField()

    class Meta:
        ordering = ['-trained_at']

    def __str__(self):
        return f"Run @ {self.trained_at:%Y-%m-%d %H:%M} | R²={self.r2_score:.4f}"


class PredictionLog(models.Model):
    created_at       = models.DateTimeField(auto_now_add=True)
    time_interval    = models.IntegerField(default=0)
    hour             = models.IntegerField()
    day_of_month     = models.IntegerField(default=1)
    day_of_week      = models.IntegerField()
    month            = models.IntegerField()
    weather          = models.CharField(max_length=20)
    is_holiday       = models.BooleanField()
    is_weekend       = models.BooleanField()
    incident         = models.BooleanField(default=False)
    zone_id          = models.IntegerField(default=10)
    zone_name        = models.CharField(max_length=50, default='Markaz')
    predicted_volume = models.IntegerField()
    traffic_level    = models.CharField(max_length=20)

    class Meta:
        ordering = ['-created_at']


class ZonePredictionSnapshot(models.Model):
    """Barcha 10 zona uchun bir vaqtdagi to'liq bashorat."""
    created_at    = models.DateTimeField(auto_now_add=True)
    hour          = models.IntegerField()
    day_of_month  = models.IntegerField()
    day_of_week   = models.IntegerField()
    month         = models.IntegerField()
    weather       = models.CharField(max_length=20)
    is_holiday    = models.BooleanField()
    is_weekend    = models.BooleanField()
    incident      = models.BooleanField(default=False)
    results_json  = models.TextField()  # JSON: list of zone results

    class Meta:
        ordering = ['-created_at']
