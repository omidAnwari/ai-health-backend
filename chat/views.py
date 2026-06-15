from django.db.models import Q
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import generics

from accounts.models import User
from .models import Message
from .serializers import MessageSerializer, SendMessageSerializer
from diagnosis.models import DiagnosisResult
from django.db.models import Count


class SendMessageView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = SendMessageSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        receiver_id = serializer.validated_data['receiver_id']
        message_text = serializer.validated_data['message_text']

        try:
            receiver = User.objects.get(id=receiver_id)
        except User.DoesNotExist:
            return Response({"message": "Receiver not found"}, status=404)

        message = Message.objects.create(
            sender=request.user,
            receiver=receiver,
            message_text=message_text,
        )

        return Response(MessageSerializer(message).data, status=201)


class ConversationView(generics.ListAPIView):
    serializer_class = MessageSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        other_user_id = self.kwargs['user_id']

        return Message.objects.filter(
            Q(sender=self.request.user, receiver_id=other_user_id) |
            Q(sender_id=other_user_id, receiver=self.request.user)
        ).order_by('created_at')


class DoctorConversationsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if request.user.role != 'doctor':
            return Response(
                {"error": "تنها داکتر می‌تواند به این صفحه دسترسی داشته باشد"},
                status=403
            )

        patient_ids = set()

        sent_messages = Message.objects.filter(sender=request.user)
        for msg in sent_messages:
            if msg.receiver.role == 'patient':
                patient_ids.add(msg.receiver.id)

        received_messages = Message.objects.filter(receiver=request.user)
        for msg in received_messages:
            if msg.sender.role == 'patient':
                patient_ids.add(msg.sender.id)

        patients = User.objects.filter(id__in=patient_ids)

        data = []

        for patient in patients:
            last_message = Message.objects.filter(
                Q(sender=request.user, receiver=patient) |
                Q(sender=patient, receiver=request.user)
            ).order_by('-created_at').first()

            data.append({
                "id": patient.id,
                "name": patient.full_name,
                "username": patient.username,
                "last_message": last_message.message_text if last_message else "",
                "last_message_time": last_message.created_at if last_message else None,
            })

            

        return Response(data)
    



class DoctorStatisticsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):

        if request.user.role != 'doctor':
            return Response(
                {"error": "Only doctors can access statistics"},
                status=403
            )

        total_patients = User.objects.filter(
            role='patient'
        ).count()

        total_diagnoses = DiagnosisResult.objects.count()

        emergency_cases = DiagnosisResult.objects.exclude(
            warning_message=""
        ).count()

        common_disease = (
            DiagnosisResult.objects
            .values('disease__name')
            .annotate(count=Count('id'))
            .order_by('-count')
            .first()
        )

        return Response({
            "total_patients": total_patients,
            "total_diagnoses": total_diagnoses,
            "emergency_cases": emergency_cases,
            "most_common_disease":
                common_disease['disease__name']
                if common_disease else "ندارد"
        }) 
    

    