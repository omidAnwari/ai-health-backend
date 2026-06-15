from django.urls import path

from .views import (
    DiagnosisCheckView,
    DiagnosisHistoryView,
    PatientDiagnosisHistoryView,
    DiagnosisPDFReportView,
    PatientStatisticsView,
)

urlpatterns = [

    path(
        'check/',
        DiagnosisCheckView.as_view(),
        name='diagnosis-check',
    ),
    

    path(
        'history/',
        DiagnosisHistoryView.as_view(),
        name='diagnosis-history',
    ),

    path(
        'patient/<int:patient_id>/history/',
        PatientDiagnosisHistoryView.as_view(),
        name='patient-diagnosis-history',
    ),

    path(
        'report/<int:diagnosis_id>/pdf/',
        DiagnosisPDFReportView.as_view(),
        name='diagnosis-pdf-report',
    ),

    path(
    'patient/statistics/',
    PatientStatisticsView.as_view(),
    name='patient-statistics',
),

]
