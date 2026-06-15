from django.db import models


class Symptom(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.name


# ✅ اول این را بیرون از کلاس تعریف کن
SPECIALTY_CHOICES = (
    ('general', 'General'),
    ('internal', 'Internal Medicine'),
    ('dermatology', 'Dermatology'),
    ('neurology', 'Neurology'),
    ('pediatrics', 'Pediatrics'),
)


class Disease(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    advice = models.TextField()
    severity_level = models.CharField(max_length=20)
    is_emergency = models.BooleanField(default=False)
    symptoms = models.ManyToManyField(Symptom)

    # ✅ داخل کلاس باشد
    specialty = models.CharField(
        max_length=30,
        choices=SPECIALTY_CHOICES,
        default='general'
    )

    def __str__(self):
        return self.name