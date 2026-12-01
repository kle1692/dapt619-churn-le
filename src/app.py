"""Part 4: a churn prediction app for the retention team. Run from the repo root:  python src/app.py"""
import math

import gradio as gr
import joblib
import pandas as pd

bundle = joblib.load("models/churn_model.joblib")
model = bundle["model"]
columns = bundle["columns"]


def predict(age, tenure, monthly, contract, payment, internet, security, support, paperless, gender, phone):
    if monthly is None or not math.isfinite(monthly) or monthly <= 0:
        raise gr.Error("Enter a monthly charge greater than $0.")

    no_internet = internet == "No"
    customer = {
        "age": age,
        "tenure_months": tenure,
        "monthly_charges": monthly,
        "contract_type": contract,
        "payment_method": payment,
        "internet_service": internet,
        "online_security": "No internet service" if no_internet else security,
        "tech_support": "No internet service" if no_internet else support,
        "paperless_billing": paperless,
        "gender": gender,
        "phone_service": phone,
    }

    customer_table = pd.DataFrame([customer], columns=columns)
    probability = model.predict_proba(customer_table)[0, 1]
    return f"Churn probability: {probability:.0%}"



inputs = [
    gr.Slider(18, 90, value=35, step=1, label="Age"),
    gr.Slider(0, 72, value=6, step=1, label="Tenure (months)"),
    gr.Number(value=85, label="Monthly charges ($)"),
    gr.Dropdown(["Month-to-month", "One year", "Two year"], value="Month-to-month", label="Contract"),
    gr.Dropdown(["Electronic check", "Mailed check", "Bank transfer", "Credit card"], value="Electronic check", label="Payment method"),
    gr.Dropdown(["DSL", "Fiber optic", "No"], value="Fiber optic", label="Internet service"),
    gr.Radio(["Yes", "No"], value="No", label="Online security"),
    gr.Radio(["Yes", "No"], value="No", label="Tech support"),
    gr.Radio(["Yes", "No"], value="Yes", label="Paperless billing"),
    gr.Radio(["Male", "Female"], value="Female", label="Gender"),
    gr.Radio(["Yes", "No"], value="Yes", label="Phone service"),
]

# step 2: create a gr.Interface with fn=predict, inputs=inputs, outputs="text", and a title
# --

demo = gr.Interface(
    fn=predict,
    inputs=inputs,
    outputs=gr.Textbox(label="Prediction"),
    title="Customer Churn Prediction",
    submit_btn="Predict churn",
    flagging_mode="never",
)

if __name__ == "__main__":
    demo.launch()