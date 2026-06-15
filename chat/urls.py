from django.urls import path

from .views import (
    SendMessageView,
    ConversationView,
    DoctorConversationsView,
    DoctorStatisticsView,
)

urlpatterns = [
    path(
        'send/',
        SendMessageView.as_view(),
        name='send-message',
    ),

    path(
        'conversation/<int:user_id>/',
        ConversationView.as_view(),
        name='conversation',
    ),

    path(
        'doctor/conversations/',
        DoctorConversationsView.as_view(),
        name='doctor-conversations',
    ),

    path(
        'doctor/statistics/',
        DoctorStatisticsView.as_view(),
        name='doctor-statistics',
    ),
]