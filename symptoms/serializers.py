from rest_framework import serializers
from .models import Symptom, Disease


class SymptomSerializer(serializers.ModelSerializer):
    class Meta:
        model = Symptom
        fields = ['id', 'name', 'description']


class DiseaseSerializer(serializers.ModelSerializer):
    symptoms = SymptomSerializer(many=True, read_only=True)

    class Meta:
        model = Disease
        fields = [
            'id',
            'name',
            'description',
            'advice',
            'severity_level',
            'is_emergency',
            'symptoms',
        ]