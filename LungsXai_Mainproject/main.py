# ---------------------------------------------------
# DATABASE INITIALIZATION
# ---------------------------------------------------
from database import engine, SessionLocal, get_db

from models import Base, Doctor,Patient, Report 

from sqlalchemy import func
from datetime import date
from sqlalchemy.orm import Session
from utils.send_mail import send_account_email

Base.metadata.create_all(bind=engine)

# ---------------------------------------------------
# FASTAPI & LIBRARIES
# ---------------------------------------------------
from fastapi import FastAPI, File, UploadFile, Request, Body, Form, HTTPException, Depends
from fastapi.responses import (
    JSONResponse,
    HTMLResponse,
    StreamingResponse,
    RedirectResponse
)
from fastapi.templating import Jinja2Templates

import numpy as np
import base64
import cv2
from io import BytesIO
from datetime import datetime

# Password Hashing
from passlib.context import CryptContext

# PDF
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Image,
    Table,
    TableStyle
)
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.lib.pagesizes import A4

# Model Utils
from utils.gradcam import (
    load_trained_model,
    preprocess_image,
    generate_gradcam,
    overlay_heatmap,
    class_names
)

# AI Description
from utils.ai_description import generate_ai_description

# ---------------------------------------------------
# APP CONFIGURATION
# ---------------------------------------------------
app = FastAPI(title="Lung Disease Detection API")
templates = Jinja2Templates(directory="templates")

model = load_trained_model()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# ---------------------------------------------------
# AUTHENTICATION ROUTES
# ---------------------------------------------------

@app.get("/signup", response_class=HTMLResponse)
async def signup_page(request: Request):
    return templates.TemplateResponse("signup.html", {"request": request})


@app.post("/signup")
async def signup(
    request: Request,
    name: str = Form(...),
    email: str = Form(...),
    phone: str = Form(None),
    password: str = Form(...)
):
    db = SessionLocal()
    try:
        existing = db.query(Doctor).filter(Doctor.email == email).first()
        if existing:
            return templates.TemplateResponse(
                "signup.html",
                {"request": request, "error": "Email already registered"}
            )

        password = password[:72]  # bcrypt limit
        hashed_password = pwd_context.hash(password)

        new_doctor = Doctor(
            name=name,
            email=email,
            phone=phone,
            password=hashed_password
        )

        db.add(new_doctor)
        db.commit()

        return RedirectResponse(url="/login", status_code=303)

    finally:
        db.close()


@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})


@app.post("/login")
async def login(
    request: Request,
    email: str = Form(...),
    password: str = Form(...)
):
    db = SessionLocal()
    try:
        doctor = db.query(Doctor).filter(Doctor.email == email).first()

        if not doctor:
            return templates.TemplateResponse(
                "login.html",
                {"request": request, "error": "Invalid credentials"}
            )

        password = password[:72]

        if not pwd_context.verify(password, doctor.password):
            return templates.TemplateResponse(
                "login.html",
                {"request": request, "error": "Invalid credentials"}
            )

        response = RedirectResponse(url="/", status_code=303)
        response.set_cookie(key="doctor_id", value=str(doctor.id))
        response.set_cookie("must_change_password", str(doctor.must_change_password))

        return response

    finally:
        db.close()


# ---------------------------------------------------
# PROTECTED ROUTES
# ---------------------------------------------------


@app.get("/create-report", response_class=HTMLResponse)
async def create_report_page(request: Request):
    doctor_id = request.cookies.get("doctor_id")
    if not doctor_id:
        return RedirectResponse(url="/login")
    return templates.TemplateResponse("report.html", {"request": request})


# ---------------------------------------------------
# X-RAY VALIDATION FUNCTION
# ---------------------------------------------------

def is_valid_xray(image_bytes):
    try:
        file_bytes = np.asarray(bytearray(image_bytes), dtype=np.uint8)
        img = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)

        if img is None:
            return False

        # Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        # 1️⃣ Check if mostly grayscale
        b, g, r = cv2.split(img)
        color_variance = np.mean([
            np.var(b - g),
            np.var(g - r),
            np.var(r - b)
        ])

        if color_variance > 50:
            return False

        # 2️⃣ Check contrast
        contrast = gray.std()
        if contrast < 30:
            return False

        # 3️⃣ Check edge density (ribs pattern)
        edges = cv2.Canny(gray, 50, 150)
        edge_density = np.sum(edges) / (gray.shape[0] * gray.shape[1])

        if edge_density < 0.02:
            return False

        return True

    except:
        return False
    
# ---------------------------------------------------
# PREDICTION ROUTE
# ---------------------------------------------------

@app.post("/predict")
async def predict(file: UploadFile = File(...)):

    try:
        # ✅ Validate file
        if not file.content_type.startswith("image/"):
            raise HTTPException(
                status_code=400,
                detail="Invalid file type. Please upload an image."
            )

        contents = await file.read()

        if not contents:
            raise HTTPException(
                status_code=400,
                detail="Empty file uploaded."
            )
        # 🔍 Validate X-ray image
        if not is_valid_xray(contents):
            raise HTTPException(
                status_code=400,
                detail="Uploaded image is not a valid chest X-ray. Please upload a proper chest radiograph."
            )

        original_img, img_array = preprocess_image(contents)

        predictions = model.predict(img_array)
        predicted_class = int(np.argmax(predictions[0]))
        confidence = float(predictions[0][predicted_class])

        heatmap = generate_gradcam(model, img_array, predicted_class)
        result_img = overlay_heatmap(original_img, heatmap)

        _, buffer = cv2.imencode(".jpg", result_img)
        img_base64 = base64.b64encode(buffer).decode("utf-8")

        all_probabilities = {
            class_names[i]: round(float(predictions[0][i]) * 100, 2)
            for i in range(len(class_names))
        }

        # AI Description
        ai_text = generate_ai_description(
            class_names[predicted_class],
            round(confidence * 100, 2)
        )

        original_base64 = base64.b64encode(contents).decode("utf-8")

        return JSONResponse({
            "predicted_class": class_names[predicted_class],
            "confidence": round(confidence * 100, 2),

            # send original xray
            "original_image": "data:image/jpeg;base64," + original_base64,

            # send heatmap
            "heatmap_image": img_base64,

            "all_probabilities": all_probabilities,
            "ai_description": {
                "analysis": ai_text
            }
        })

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ---------------------------------------------------
# GENERATE PDF REPORT
# ---------------------------------------------------

@app.post("/generate-report")
async def generate_report(request: Request, data: dict = Body(...)):

    doctor_id = request.cookies.get("doctor_id")
    if not doctor_id:
        raise HTTPException(status_code=401, detail="Unauthorized")

    db = SessionLocal()

    try:
        # =========================
        # CHECK OR CREATE PATIENT
        # =========================
        phone = data.get("phone")

        patient = db.query(Patient).filter(Patient.phone == phone).first()

        if not patient:
            patient = Patient(
                name=data.get("patient_name"),
                age=int(data.get("age")),
                gender=data.get("gender"),
                phone=phone
            )
            db.add(patient)
            db.commit()
            db.refresh(patient)

        # =========================
        # EXTRACT CLINICAL TEXT
        # =========================
        clinical_text = ""

        if isinstance(data.get("ai_description"), dict):
            if isinstance(data["ai_description"].get("analysis"), dict):
                clinical_text = data["ai_description"]["analysis"].get("analysis", "")
            else:
                clinical_text = data["ai_description"].get("analysis", "")

        # =========================
        # SAVE REPORT
        # =========================
        new_report = Report(
            predicted_class=data.get("predicted_class"),
            confidence=float(data.get("confidence")),
            clinical_text=clinical_text,
            doctor_id=int(doctor_id),
            patient_id=patient.id,
                original_image=data.get("original_image"),
    heatmap_image=data.get("heatmap_image")
        )

        db.add(new_report)
        db.commit()

    finally:
        db.close()

    # =========================
    # PDF GENERATION
    # =========================
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    elements = []
    styles = getSampleStyleSheet()

    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.colors import HexColor

    header_style = ParagraphStyle(
        'HeaderStyle',
        parent=styles['Heading1'],
        textColor=HexColor("#0ea5e9"),
        fontSize=22
    )

    elements.append(Paragraph(
        "<b>LungXAI Medical Diagnostic Report</b>",
        header_style
    ))
    elements.append(Spacer(1, 0.3 * inch))

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    elements.append(Paragraph(f"Generated On: {timestamp}", styles["Normal"]))
    elements.append(Spacer(1, 0.4 * inch))

    # =========================
    # PATIENT DETAILS TABLE
    # =========================
    patient_data = [
        ["Patient Name", data.get("patient_name", "")],
        ["Age", str(data.get("age", ""))],
        ["Gender", data.get("gender", "")],
        ["Phone", data.get("phone", "")],
        ["Predicted Condition", data.get("predicted_class", "")],
        ["Confidence", f"{data.get('confidence', '')} %"]
    ]

    table = Table(patient_data, colWidths=[2.5 * inch, 3 * inch])
    table.setStyle(TableStyle([
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('BACKGROUND', (0, 0), (-1, 0), colors.whitesmoke),
    ]))

    elements.append(table)
    elements.append(Spacer(1, 0.6 * inch))

    # =========================
    # ORIGINAL X-RAY
    # =========================
    if "original_image" in data:
        try:
            original_base64 = data["original_image"].split(",")[1]
            original_bytes = base64.b64decode(original_base64)

            elements.append(Paragraph("<b>Original X-Ray</b>", styles["Heading3"]))
            elements.append(Spacer(1, 0.2 * inch))
            elements.append(Image(BytesIO(original_bytes), width=4 * inch, height=4 * inch))
            elements.append(Spacer(1, 0.5 * inch))
        except:
            pass

    # =========================
    # HEATMAP IMAGE
    # =========================
    if "heatmap_image" in data:
        heatmap_bytes = base64.b64decode(data["heatmap_image"])
        elements.append(Paragraph("<b>AI Heatmap Visualization</b>", styles["Heading3"]))
        elements.append(Spacer(1, 0.2 * inch))
        elements.append(Image(BytesIO(heatmap_bytes), width=4 * inch, height=4 * inch))
        elements.append(Spacer(1, 0.6 * inch))

    # =========================
    # CLINICAL INTERPRETATION
    # =========================
    if clinical_text:
        elements.append(Paragraph("<b>Clinical Interpretation</b>", styles["Heading2"]))
        elements.append(Spacer(1, 0.3 * inch))
        elements.append(Paragraph(clinical_text, styles["Normal"]))
        elements.append(Spacer(1, 0.6 * inch))

    # =========================
    # DISCLAIMER
    # =========================
    elements.append(Paragraph(
        "This report is generated by LungXAI AI-based clinical decision-support system. "
        "Final diagnosis must be confirmed by a licensed medical professional.",
        styles["Normal"]
    ))

    doc.build(elements)
    buffer.seek(0)

    return StreamingResponse(
        buffer,
        media_type="application/pdf",
        headers={
            "Content-Disposition":
            "attachment; filename=LungXAI_Medical_Report.pdf"
        }
    )

@app.get("/admin", response_class=HTMLResponse)
async def admin_dashboard(request: Request):
    doctor_id = request.cookies.get("doctor_id")
    if not doctor_id:
        return RedirectResponse(url="/login")

    return templates.TemplateResponse("admin.html", {"request": request})

@app.post("/search-patient")
async def search_patient(data: dict = Body(...)):

    phone = data.get("phone")

    if not phone:
        raise HTTPException(status_code=400, detail="Phone number required")

    db = SessionLocal()
    try:
        patient = db.query(Patient).filter(Patient.phone == phone).first()

        if not patient:
            return JSONResponse({"success": False})

        reports = db.query(Report)\
            .filter(Report.patient_id == patient.id)\
            .order_by(Report.created_at.desc())\
            .all()

        report_list = []
        for r in reports:
            report_list.append({
                "date": r.created_at.strftime("%Y-%m-%d"),
                "condition": r.predicted_class,
                "confidence": r.confidence,
                "summary": r.clinical_text
            })

        return JSONResponse({
            "success": True,
            "patient": {
                "name": patient.name,
                "age": patient.age,
                "gender": patient.gender,
                "phone": patient.phone,
                "reports": report_list
            }
        })

    finally:
        db.close()

@app.get("/search", response_class=HTMLResponse)
async def search_page(request: Request):
    doctor_id = request.cookies.get("doctor_id")
    if not doctor_id:
        return RedirectResponse(url="/login")

    return templates.TemplateResponse("search.html", {"request": request})

@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard_page(request: Request):

    doctor_id = request.cookies.get("doctor_id")

    if not doctor_id:
        return RedirectResponse(url="/login")

    return templates.TemplateResponse("dashboard.html", {"request": request})


@app.get("/api/dashboard-stats")
async def dashboard_stats():

    db = SessionLocal()

    try:

        total_patients = db.query(Patient).count()

        total_reports = db.query(Report).count()

        today_reports = db.query(Report).filter(
            func.date(Report.created_at) == date.today()
        ).count()

        critical_cases = db.query(Report).filter(
            Report.predicted_class != "Normal"
        ).count()

        return {
            "total_patients": total_patients,
            "total_reports": total_reports,
            "today_reports": today_reports,
            "critical_cases": critical_cases
        }

    finally:
        db.close()
    
@app.get("/api/reports")
async def get_reports(
    page: int = 1,
    search: str = "",
    disease: str = ""
):

    db = SessionLocal()

    try:

        limit = 10
        offset = (page - 1) * limit

        query = db.query(Report).join(Patient)

        # 🔍 SEARCH BY NAME OR PHONE
        if search:
            query = query.filter(
                (Patient.name.ilike(f"%{search}%")) |
                (Patient.phone.ilike(f"%{search}%"))
            )

        # 🦠 DISEASE FILTER
        if disease:
            query = query.filter(Report.predicted_class == disease)

        # 📊 LATEST FIRST
        query = query.order_by(Report.created_at.desc())

        total = query.count()

        reports = query.offset(offset).limit(limit).all()

        results = []

        for r in reports:

            results.append({
    "id": r.id,
    "name": r.patient.name,
    "phone": r.patient.phone,
    "prediction": r.predicted_class,
    "confidence": round(r.confidence,2),
    "date": r.created_at.strftime("%Y-%m-%d")
})

        return {
            "reports": results,
            "total": total,
            "page": page
        }

    finally:
        db.close()

@app.get("/api/report/{report_id}")
async def get_report_details(report_id: int):

    db = SessionLocal()

    try:

        report = db.query(Report).filter(Report.id == report_id).first()

        if not report:
            raise HTTPException(status_code=404, detail="Report not found")

        patient = report.patient

        return {
            "id": report.id,
            "name": patient.name,
            "age": patient.age,
            "gender": patient.gender,
            "phone": patient.phone,
            "prediction": report.predicted_class,
            "confidence": report.confidence,
            "clinical_text": report.clinical_text,
            "date": report.created_at.strftime("%Y-%m-%d"),
            "original_image": report.original_image,
    "heatmap_image": report.heatmap_image
        }

    finally:
        db.close()

@app.get("/report-view/{report_id}", response_class=HTMLResponse)
async def report_view(request: Request, report_id: int):

    doctor_id = request.cookies.get("doctor_id")

    if not doctor_id:
        return RedirectResponse(url="/login")

    return templates.TemplateResponse(
        "report_view.html",
        {"request": request, "report_id": report_id}
    )

@app.get("/download-report/{report_id}")
async def download_saved_report(report_id: int):

    db = SessionLocal()

    try:

        report = db.query(Report).filter(Report.id == report_id).first()

        if not report:
            raise HTTPException(status_code=404, detail="Report not found")

        patient = report.patient

        buffer = BytesIO()

        doc = SimpleDocTemplate(buffer, pagesize=A4)

        elements = []

        styles = getSampleStyleSheet()

        elements.append(Paragraph(
            "<b>LungXAI Medical Diagnostic Report</b>",
            styles["Heading1"]
        ))

        elements.append(Spacer(1,20))

        elements.append(Paragraph(
            f"Patient: {patient.name}", styles["Normal"]
        ))

        elements.append(Paragraph(
            f"Age: {patient.age}", styles["Normal"]
        ))

        elements.append(Paragraph(
            f"Gender: {patient.gender}", styles["Normal"]
        ))

        elements.append(Paragraph(
            f"Phone: {patient.phone}", styles["Normal"]
        ))

        elements.append(Spacer(1,20))

        elements.append(Paragraph(
            f"Prediction: {report.predicted_class}", styles["Normal"]
        ))

        elements.append(Paragraph(
            f"Confidence: {report.confidence}%", styles["Normal"]
        ))

        elements.append(Spacer(1,20))

        elements.append(Paragraph(
            report.clinical_text or "", styles["Normal"]
        ))

        doc.build(elements)

        buffer.seek(0)

        return StreamingResponse(
            buffer,
            media_type="application/pdf",
            headers={
                "Content-Disposition":
                "attachment; filename=LungXAI_Report.pdf"
            }
        )

    finally:
        db.close()

@app.get("/admin")
def admin_dashboard(request: Request):
    return templates.TemplateResponse("admin.html", {"request": request})


@app.get("/create-user")
def create_user_page(request: Request):
    return templates.TemplateResponse("create_user.html", {"request": request})


@app.get("/settings")
def settings_page(request: Request):
    return templates.TemplateResponse("settings.html", {"request": request})

@app.get("/logout")
def logout():

    response = RedirectResponse("/login", status_code=303)
    response.delete_cookie("doctor_id")

    return response

@app.get("/logout")
def logout():

    response = RedirectResponse("/login", status_code=303)
    response.delete_cookie("doctor_id")

    return response

@app.get("/feedback")
def feedback_page(request: Request):
    return templates.TemplateResponse("feedback.html", {"request": request})

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):

    doctor_id = request.cookies.get("doctor_id")

    if not doctor_id:
        return RedirectResponse("/login")
    
    must_change = request.cookies.get("must_change_password")

    return templates.TemplateResponse(
        "index.html",
        {"request": request}
    )

@app.post("/create-user")
async def create_user(
    full_name: str = Form(...),
    email: str = Form(...),
    phone: str = Form(...),
    generated_password: str = Form(...)
):

    db = SessionLocal()

    try:
        # Check if email exists
        existing = db.query(Doctor).filter(Doctor.email == email).first()

        if existing:
            raise HTTPException(status_code=400, detail="Email already exists")

        # Hash password
        hashed_password = pwd_context.hash(generated_password)

        doctor = Doctor(
            name=full_name,
            email=email,
            phone=phone,
            password=hashed_password,
            must_change_password=True 
        )

        db.add(doctor)
        db.commit()

        # SEND EMAIL
        await send_account_email(email, full_name, generated_password)

        return RedirectResponse("/admin", status_code=303)

    finally:
        db.close()