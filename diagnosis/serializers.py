from rest_framework import serializers
from .models import DiagnosisResult


class DiagnosisInputSerializer(serializers.Serializer):
    symptom_ids = serializers.ListField(
        child=serializers.IntegerField()
    )


class DiagnosisHistorySerializer(serializers.ModelSerializer):
    disease = serializers.CharField(source='disease.name')

    class Meta:
        model = DiagnosisResult
        fields = [
            'id',
            'disease',
            'probability_score',
            'advice_text',
            'warning_message',
            'created_at',
        ]