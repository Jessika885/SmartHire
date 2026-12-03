
import os
from flask import Flask, render_template, request
from werkzeug.utils import secure_filename
from pypdf import PdfReader

app = Flask(__name__)

app.config["UPLOAD_FOLDER"] = os.path.join(app.root_path, "uploads")
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)


def extract_skills(text):
    skills_list = [
        "Python", "Java", "C", "SQL",
        "HTML", "CSS", "JavaScript",
        "Machine Learning", "Artificial Intelligence",
        "AWS", "Data Engineering", "DBMS",
        "PHP", "IoT", "React"
    ]

    found_skills = []

    for skill in skills_list:
        if skill.lower() in text.lower():
            found_skills.append(skill)

    return found_skills


@app.route("/", methods=["GET", "POST"])
def home():
    message = ""
    extracted_text = ""
    skills = []
    score = None
    match_score = None
    missing_skills = []

    if request.method == "POST":
        job_description = request.form.get("job_description", "")
        file = request.files.get("resume")

        if not file or file.filename == "":
            message = "Please select a PDF file."

        elif not file.filename.lower().endswith(".pdf"):
            message = "Only PDF files are allowed."

        else:
            filename = secure_filename(file.filename)
            filepath = os.path.join(
                app.config["UPLOAD_FOLDER"], filename
            )
            file.save(filepath)

            try:
                reader = PdfReader(filepath)

                for page in reader.pages:
                    extracted_text += page.extract_text() or ""

                if extracted_text.strip():
                    message = "Resume uploaded and text extracted successfully!"

                    skills = extract_skills(extracted_text)
                    score = round((len(skills) / 15) * 100)

                    job_skills = extract_skills(job_description)

                    if job_skills:
                        matched = set(skills) & set(job_skills)
                        match_score = round(
                            (len(matched) / len(job_skills)) * 100
                        )
                        missing_skills = sorted(
                            set(job_skills) - set(skills)
                        )
                    else:
                        match_score = 0
                        missing_skills = []

                else:
                    message = "PDF uploaded, but no readable text found."

            except Exception:
                message = "Unable to read this PDF file."

    return render_template(
        "index.html",
        message=message,
        extracted_text=extracted_text,
        skills=skills,
        score=score,
        match_score=match_score,
        missing_skills=missing_skills
    )


if __name__ == "__main__":
    app.run(debug=True)
