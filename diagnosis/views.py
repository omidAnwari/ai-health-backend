from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import generics
from accounts.models import User

from symptoms.models import Disease, Symptom
from .models import DiagnosisResult
from .serializers import DiagnosisInputSerializer, DiagnosisHistorySerializer

from django.http import HttpResponse
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from .ml_predictor import predict_disease_ml
import os
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import arabic_reshaper
from bidi.algorithm import get_display


FONT_PATH = r"C:\Windows\Fonts\tahoma.ttf"

if not os.path.exists(FONT_PATH):
    FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

pdfmetrics.registerFont(
    TTFont("DariFont", FONT_PATH)
)

def fa(text):
    if text is None:
        return ""

    reshaped_text = arabic_reshaper.reshape(str(text))
    return get_display(reshaped_text)



SYMPTOM_WEIGHTS = {
    "تب": 1,
    "سرفه": 1,
    "سردرد": 1,
    "خستگی": 1,
    "تهوع": 1,
    "استفراغ": 1,
    "درد شکم": 2,
    "دانه‌های جلدی": 2,
    "خارش": 1,
    "زردی": 3,
    "خون‌ریزی": 3,
    "آبریزش بینی": 1,
    "سرخی چشم": 2,
    "گلو درد": 1,
    "تشنج": 3,
    "گیجی": 3,
    "لرزه": 2,
    "تعریق": 2,
    "کاهش اشتها": 2,
    "کاهش وزن": 3,
    "اسهال": 2,
    "تاول پوستی": 2,
    "زخم پوستی": 3,
    "تنگی نفس": 3,
    "درد عضلانی": 2,
    "خشکی پوست": 2,
    "اضطراب": 2,
    "گازگرفتگی حیوان": 4,
    "آب‌هراسی": 4,
}


class DiagnosisCheckView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = DiagnosisInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        symptom_ids = serializer.validated_data['symptom_ids']
        selected_symptoms = Symptom.objects.filter(id__in=symptom_ids)
        selected_symptom_names = set(selected_symptoms.values_list("name", flat=True))
        ml_result = predict_disease_ml(selected_symptom_names)

        matches = []

        for disease in Disease.objects.all():
            disease_symptoms = disease.symptoms.all()

            if not disease_symptoms.exists():
                continue

            total_weight = 0
            matched_weight = 0
            matched_symptoms = []

            for symptom in disease_symptoms:
                weight = SYMPTOM_WEIGHTS.get(symptom.name, 1)
                total_weight += weight

                if symptom.name in selected_symptom_names:
                    matched_weight += weight
                    matched_symptoms.append(symptom.name)

            if total_weight == 0:
                continue

            score = matched_weight / total_weight

            if score > 0:
                matches.append({
                    "disease": disease,
                    "score": score,
                    "matched_symptoms": matched_symptoms,
                    "matched_weight": matched_weight,
                    "total_weight": total_weight,
                })

        if not matches:
            return Response({"message": "هیچ بیماری مشابه پیدا نشد","ml_prediction": ml_result,})
            

        matches.sort(key=lambda x: x["score"], reverse=True)

        best_match_data = matches[0]
        best_match = best_match_data["disease"]
        best_score = best_match_data["score"]

        recommended_doctor = User.objects.filter(
            role='doctor',
            specialty=best_match.specialty
        ).first()

        warning = ""
        if best_match.is_emergency:
            warning = "⚠️ این حالت ممکن خطرناک باشد. لطفاً فوراً به داکتر مراجعه کنید."

        result = DiagnosisResult.objects.create(
            user=request.user,
            disease=best_match,
            probability_score=best_score,
            advice_text=best_match.advice,
            warning_message=warning,
        )
        result.selected_symptoms.set(selected_symptoms)

        other_possible_diseases = []
        for item in matches[1:4]:
            other_possible_diseases.append({
                "name": item["disease"].name,
                "score": f"{int(item['score'] * 100)}%",
                "matched_symptoms": item["matched_symptoms"],
            })

        return Response({
           "result_id": result.id,
           "ml_prediction": ml_result,
   
                "best_match": {
                "name": best_match.name,
                "score": f"{int(best_score * 100)}%",
                "severity_level": best_match.severity_level,
                "description": best_match.description,
                "advice_text": best_match.advice,
                "warning_message": warning,
                "matched_symptoms": best_match_data["matched_symptoms"],
            },

            "recommended_doctor": {
                "id": recommended_doctor.id,
                "name": recommended_doctor.full_name,
                "username": recommended_doctor.username,
                "specialty": recommended_doctor.specialty,
                "hospital_name": recommended_doctor.hospital_name,
                "bio": recommended_doctor.bio,
            } if recommended_doctor else None,

            "other_possible_diseases": other_possible_diseases
        })

class DiagnosisHistoryView(generics.ListAPIView):
    serializer_class = DiagnosisHistorySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return DiagnosisResult.objects.filter(
            user=self.request.user
        ).order_by('-created_at')


class PatientDiagnosisHistoryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, patient_id):
        if request.user.role != 'doctor':
            return Response(
                {"error": "تنها داکتر می‌تواند به این بخش دسترسی داشته باشد"},
                status=403
            )

        try:
            patient = User.objects.get(
                id=patient_id,
                role='patient'
            )
        except User.DoesNotExist:
            return Response(
                {"error": "مریض پیدا نشد"},
                status=404
            )

        diagnoses = DiagnosisResult.objects.filter(
            user=patient
        ).order_by('-created_at')[:5]

        data = []

        for diagnosis in diagnoses:
            symptoms = diagnosis.selected_symptoms.all()

            data.append({
                "disease_name": diagnosis.disease.name,
                "probability_score": diagnosis.probability_score,
                "advice_text": diagnosis.advice_text,
                "warning_message": diagnosis.warning_message,
                "created_at": diagnosis.created_at,
                "symptoms": [
                    symptom.name for symptom in symptoms
                ],
            })

        return Response(data)
    


   
class DiagnosisPDFReportView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, diagnosis_id):
        try:
            diagnosis = DiagnosisResult.objects.get(
                id=diagnosis_id,
                user=request.user
            )
        except DiagnosisResult.DoesNotExist:
            return Response(
                {"error": "راپور تشخیص پیدا نشد"},
                status=404
            )

        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = (
            f'attachment; filename="diagnosis_report_{diagnosis.id}.pdf"'
        )

        p = canvas.Canvas(response, pagesize=A4)

        width, height = A4
        y = height - 50

        p.setFont("DariFont", 16)
        p.drawCentredString(
            width / 2,
            y,
            fa("گزارش تشخیص صحی")
        )

        y -= 50

        p.setFont("DariFont", 11)

        p.drawRightString(
            width - 50,
            y,
            fa(f"نام مریض: {diagnosis.user.full_name}")
        )
        y -= 25

        p.drawRightString(
            width - 50,
            y,
            fa(f"نام کاربری: {diagnosis.user.username}")
        )
        y -= 25

        p.drawRightString(
            width - 50,
            y,
            fa(f"بیماری تشخیص شده: {diagnosis.disease.name}")
        )
        y -= 25

        p.drawRightString(
            width - 50,
            y,
            fa(f"درجه احتمال: {int(diagnosis.probability_score * 100)} درصد")
        )
        y -= 25

        p.drawRightString(
            width - 50,
            y,
            fa(f"تاریخ تشخیص: {diagnosis.created_at}")
        )
        y -= 35

        p.setFont("DariFont", 12)
        p.drawRightString(
            width - 50,
            y,
            fa("علایم انتخاب شده:")
        )
        y -= 25

        p.setFont("DariFont", 11)

        for symptom in diagnosis.selected_symptoms.all():
            p.drawRightString(
                width - 70,
                y,
                fa(symptom.name)
            )
            y -= 20

        y -= 10

        p.setFont("DariFont", 12)
        p.drawRightString(
            width - 50,
            y,
            fa("توصیه صحی:")
        )
        y -= 25

        p.setFont("DariFont", 10)
        p.drawRightString(
            width - 50,
            y,
            fa(diagnosis.advice_text[:120])
        )
        y -= 30

        if diagnosis.warning_message:
            p.setFont("DariFont", 12)
            p.drawRightString(
                width - 50,
                y,
                fa("هشدار:")
            )
            y -= 25

            p.setFont("DariFont", 10)
            p.drawRightString(
                width - 50,
                y,
                fa(diagnosis.warning_message[:120])
            )

        p.showPage()
        p.save()

        return response
     
     
     
     
     
     
class  PatientStatisticsView(APIView):
     permission_classes = [IsAuthenticated]

     def get(self, request):
        diagnoses = DiagnosisResult.objects.filter(user=request.user)

        total_diagnoses = diagnoses.count()

        emergency_cases = diagnoses.exclude(
            warning_message=""
        ).exclude(
            warning_message__isnull=True
        ).count()

        last_diagnosis = diagnoses.order_by('-created_at').first()

        return Response({
            "total_diagnoses": total_diagnoses,
            "emergency_cases": emergency_cases,
            "last_disease": last_diagnosis.disease.name if last_diagnosis else "ندارد",
            "last_date": last_diagnosis.created_at if last_diagnosis else None,
         })