import os
import joblib


MODEL_PATH = os.path.join(
    os.path.dirname(__file__),
    "ml",
    "disease_model.pkl"
)


FEATURES = [
    "fever",
    "cough",
    "headache",
    "fatigue",
    "sore_throat",
    "runny_nose",
]


SYMPTOM_MAP = {
    "تب": "fever",
    "سرفه": "cough",
    "سردرد": "headache",
    "سر درد": "headache",
    "خستگی": "fatigue",
    "گلو درد": "sore_throat",
    "آبریزش بینی": "runny_nose",
}


def predict_disease_ml(selected_symptom_names):
    model = joblib.load(MODEL_PATH)

    input_data = []

    for feature in FEATURES:
        value = 0

        for symptom_name in selected_symptom_names:
            mapped_feature = SYMPTOM_MAP.get(symptom_name)

            if mapped_feature == feature:
                value = 1
                break

        input_data.append(value)

    prediction = model.predict([input_data])[0]

    return {
        "ml_predicted_disease": prediction,
        "features_used": dict(zip(FEATURES, input_data)),
    }