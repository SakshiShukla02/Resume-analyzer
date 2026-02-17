from flask import Flask, render_template, request
import PyPDF2
import re
import os

app = Flask(__name__)


# Extract text from PDF
def extract_text(pdf_file):
    reader = PyPDF2.PdfReader(pdf_file)
    text = ""

    for page in reader.pages:
        content = page.extract_text()
        if content:
            text += content

    return text.lower()


# Get clean words
def get_words(text):
    return set(re.findall(r'\b[a-z]+\b', text))


# Load predefined skills
def load_skills():
    with open("skills.txt", "r") as f:
        return set(skill.strip() for skill in f.readlines())


@app.route("/", methods=["GET", "POST"])
def home():
    match = None
    common_skills = []
    missing_skills = []

    if request.method == "POST":
        pdf = request.files["resume"]
        job_desc = request.form["job"]

        if pdf and job_desc:
            resume_text = extract_text(pdf)
            job_text = job_desc.lower()

            resume_words = get_words(resume_text)
            job_words = get_words(job_text)
            skills = load_skills()

            resume_skills = resume_words.intersection(skills)
            job_skills = job_words.intersection(skills)

            if len(job_skills) > 0:
                common = resume_skills.intersection(job_skills)
                missing = job_skills.difference(resume_skills)

                match = int(len(common) / len(job_skills) * 100)
                common_skills = sorted(list(common))
                missing_skills = sorted(list(missing))

    return render_template(
        "index.html",
        match=match,
        common=common_skills,
        missing=missing_skills
    )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)

