from django.db import models
from django.contrib.auth.models import AbstractUser


SPECIALTY_CHOICES = (
    ('general', 'General'),
    ('internal', 'Internal Medicine'),
    ('dermatology', 'Dermatology'),
    ('neurology', 'Neurology'),
    ('pediatrics', 'Pediatrics'),
)


class User(AbstractUser):
    ROLE_CHOICES = (
        ('patient', 'Patient'),
        ('doctor', 'Doctor'),
        ('admin', 'Admin'),
    )

    full_name = models.CharField(max_length=255)
    phone = models.CharField(max_length=20)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='patient')
    gender = models.CharField(max_length=10, blank=True, null=True)
    age = models.IntegerField(blank=True, null=True)

    specialty = models.CharField(
        max_length=30,
        choices=SPECIALTY_CHOICES,
        blank=True,
        null=True
    )
    bio = models.TextField(blank=True, null=True)
    hospital_name = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return self.username