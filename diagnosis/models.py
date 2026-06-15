from django.db import models
from django.conf import settings
from symptoms.models import Disease, Symptom


class DiagnosisResult(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    disease = models.ForeignKey(Disease, on_delete=models.CASCADE)
    selected_symptoms = models.ManyToManyField(Symptom)
    probability_score = models.FloatField()
    advice_text = models.TextField()
    warning_message = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user} - {self.disease}"

# Create your models here.
