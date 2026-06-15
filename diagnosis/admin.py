from django.contrib import admin
from .models import DiagnosisResult


@admin.register(DiagnosisResult)
class DiagnosisResultAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'disease', 'probability_score', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user__username', 'disease__name')
    filter_horizontal = ('selected_symptoms',)