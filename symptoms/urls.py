
from django.urls import path
from .views import SymptomListView, DiseaseListView

urlpatterns = [
    path('', SymptomListView.as_view(), name='symptom-list'),
    path('diseases/', DiseaseListView.as_view(), name='disease-list'),
]