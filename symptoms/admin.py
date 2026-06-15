from django.contrib import admin
from .models import Symptom, Disease


@admin.register(Symptom)
class SymptomAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)


@admin.register(Disease)
class DiseaseAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'severity_level', 'is_emergency')
    list_filter = ('severity_level', 'is_emergency')
    search_fields = ('name',)
    filter_horizontal = ('symptoms',)