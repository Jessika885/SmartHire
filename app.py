import os
from io import BytesIO

from flask import Flask, render_template, request, send_file, session
from werkzeug.utils import secure_filename
from pypdf import PdfReader
from reportlab.pdfgen import canvas

app = Flask(__name__)
app.secret_key = "smarthire_secret_key"
app.config["UPLOAD_FOLDER"] = os.path.join(app.root_path, "uploads")
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

SKILLS = [
    "Python", "Java", "C", "C++", "SQL",
    "HTML", "CSS", "JavaScript", "React",
    "Machine Learning", "Data Science",
    "AWS", "Cloud Computing", "Flask",
    "Django", "Data Engineering", "MongoDB",
    "MySQL", "Git", "Communication"
]

SKILL_SUGGESTIONS = {
    "JavaScript": "Learn JavaScript basics, functions, arrays and DOM manipulation.",
    "React": "Learn React components, props, state and hooks.",
    "Python": "Practice Python programming and build small projects.",
    "Java": "Learn OOP concepts, collections and exception handling.",
    "SQL": "Practice joins, subqueries and database queries.",
    "AWS": "Learn AWS basics like EC2, S3 and cloud deployment.",
    "Machine Learning": "Study supervised learning, algorithms and model evaluation.",
    "Git": "Practice Git commands, branches and GitHub collaboration.",
    "HTML": "Learn semantic HTML and forms.",
    "CSS": "Practice Flexbox, Grid and responsive web design."
}


def extract_skills(text):
    found_skills = []

    for skill in SKILLS:
        if skill.lower() in text.lower():
            found_skills.append(skill)

    return found_skills


@app.route("/", methods=["GET", "POST"])
def home():
    message = ""
    extracted_text = ""
    detected_skills = []
    missing_skills = []
    match_score = None
    improvement_suggestions = []

    if request.method == "POST":
        file = request.files.get("resume")
        job_description = request.form.get("job_description", "")

        if not file or file.filename == "":
            message = "Please select a PDF resume."

        elif not file.filename.lower().endswith(".pdf"):
            message = "Only PDF files are allowed."

        else:
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
            file.save(filepath)

            try:
                reader = PdfReader(filepath)

                if reader.is_encrypted:
                    message = "Encrypted PDFs are not supported."
                else:
                    for page in reader.pages:
                        extracted_text += page.extract_text() or ""

                    if extracted_text.strip():
                        message = "Resume uploaded and text extracted successfully!"
                        detected_skills = extract_skills(extracted_text)

                        if job_description.strip():
                            required_skills = extract_skills(job_description)

                            if required_skills:
                                missing_skills = [
                                    skill for skill in required_skills
                                    if skill not in detected_skills
                                ]

                                improvement_suggestions = [
                                    SKILL_SUGGESTIONS.get(
                                        skill,
                                        f"Learn {skill} basics and practice with projects."
                                    )
                                    for skill in missing_skills
                                ]

                                matched = len(required_skills) - len(missing_skills)
                                match_score = round(
                                    matched / len(required_skills) * 100
                                )
                    else:
                        message = "No readable text found in this PDF."

            except Exception:
                message = "Unable to read this PDF. Please try another file."
    session["detected_skills"] = detected_skills
    session["missing_skills"] = missing_skills
    session["match_score"] = match_score
    session["improvement_suggestions"] = improvement_suggestions
    return render_template(
        "index.html",
        message=message,
        extracted_text=extracted_text,
        detected_skills=detected_skills,
        missing_skills=missing_skills,
        match_score=match_score,
        improvement_suggestions=improvement_suggestions
    )




@app.route("/download-report")
def download_report():
    detected_skills = session.get("detected_skills", [])
    missing_skills = session.get("missing_skills", [])
    match_score = session.get("match_score")
    improvement_suggestions = session.get("improvement_suggestions", [])

    if match_score is None:
        return "Please analyze a resume first."

    buffer = BytesIO()
    pdf = canvas.Canvas(buffer)

    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(50, 800, "SmartHire - Resume Analysis Report")

    pdf.setFont("Helvetica", 12)
    pdf.drawString(50, 760, "Job Match Score: " + str(match_score) + "%")

    y = 720
    pdf.setFont("Helvetica-Bold", 13)
    pdf.drawString(50, y, "Detected Skills:")
    y -= 25

    pdf.setFont("Helvetica", 11)
    for skill in detected_skills:
        pdf.drawString(60, y, "- " + skill)
        y -= 20

    y -= 15
    pdf.setFont("Helvetica-Bold", 13)
    pdf.drawString(50, y, "Missing Skills:")
    y -= 25

    pdf.setFont("Helvetica", 11)
    for skill in missing_skills:
        pdf.drawString(60, y, "- " + skill)
        y -= 20

    y -= 15
    pdf.setFont("Helvetica-Bold", 13)
    pdf.drawString(50, y, "Improvement Suggestions:")
    y -= 25

    pdf.setFont("Helvetica", 10)
    for suggestion in improvement_suggestions:
        pdf.drawString(60, y, "- " + suggestion[:90])
        y -= 20

    pdf.save()
    buffer.seek(0)

    return send_file(
        buffer,
        as_attachment=True,
        download_name="SmartHire_Report.pdf",
        mimetype="application/pdf"
    )

if __name__ == "__main__":
    app.run(debug=True)