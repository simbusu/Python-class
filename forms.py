"""Student profile (collected at sign-up) and course feedback form.

You can change the choices or questions here. Each field:
  name      column / form field name (don't change it once students have filled it in)
  label     what students see
  kind      "choice" (one of `options`), "text", "textarea", "phone", "number", "rating" (1-5)
  required  True -> must be filled in
  help      small hint under the label
"""
import re

PROFILE_FIELDS = [
    {"name": "phone", "label": "Phone number", "kind": "phone", "required": True,
     "help": "10-digit mobile number"},
    {"name": "python_experience", "label": "Python experience", "kind": "choice", "required": True,
     "options": ["No", "Basic", "Intermediate", "High"]},
    {"name": "profession", "label": "Profession", "kind": "choice", "required": True,
     "options": ["Working", "Student", "Job seeking"]},
    {"name": "qualification", "label": "Qualification", "kind": "text", "required": True,
     "help": "e.g. B.E. CSE, B.Sc, MCA, Diploma"},
    {"name": "years_experience", "label": "Years of work experience", "kind": "number", "required": True,
     "help": "Enter 0 if you have none", "min": 0, "max": 60},
    {"name": "address", "label": "Contact address", "kind": "textarea", "required": True,
     "help": "Your course completion certificate will be sent to this address. Please include PIN code."},
]

FEEDBACK_FIELDS = [
    {"name": "overall", "label": "Overall, how would you rate this course?", "kind": "rating", "required": True},
    {"name": "trainer", "label": "How clearly did the trainer explain the topics?", "kind": "rating", "required": True},
    {"name": "content", "label": "Course content and slides", "kind": "rating", "required": True},
    {"name": "website", "label": "Online tests and coding website", "kind": "rating", "required": True},
    {"name": "pace", "label": "The pace of the course was", "kind": "choice", "required": True,
     "options": ["Too slow", "Just right", "Too fast"]},
    {"name": "confidence", "label": "After this course, how confident are you writing Python programs?", "kind": "choice",
     "required": True, "options": ["Not confident", "Somewhat confident", "Confident", "Very confident"]},
    {"name": "recommend", "label": "Would you recommend this course to a friend?", "kind": "choice", "required": True,
     "options": ["Yes", "Maybe", "No"]},
    {"name": "liked", "label": "What did you like most?", "kind": "textarea", "required": False},
    {"name": "improve", "label": "What should we improve?", "kind": "textarea", "required": False},
    {"name": "next_topics", "label": "Which topics would you like in an advanced course?", "kind": "textarea", "required": False,
     "help": "e.g. Django, data analysis with pandas, automation, machine learning"},
]

RATING_LABELS = {1: "Poor", 2: "Fair", 3: "Good", 4: "Very good", 5: "Excellent"}


def parse(fields, form):
    """Validate submitted form data. Returns (values, errors)."""
    values, errors = {}, []
    for f in fields:
        raw = " ".join((form.get(f["name"]) or "").split()) if f["kind"] != "textarea" else (form.get(f["name"]) or "").strip()
        if not raw:
            if f["required"]:
                errors.append(f"Please fill in: {f['label']}")
            values[f["name"]] = ""
            continue
        if f["kind"] == "choice" and raw not in f["options"]:
            errors.append(f"Please choose an option for: {f['label']}")
        elif f["kind"] == "rating" and raw not in {"1", "2", "3", "4", "5"}:
            errors.append(f"Please give a rating for: {f['label']}")
        elif f["kind"] == "number":
            if not raw.isdigit() or not (f.get("min", 0) <= int(raw) <= f.get("max", 100)):
                errors.append(f"{f['label']}: please enter a whole number from {f.get('min', 0)} to {f.get('max', 100)}")
            else:
                raw = str(int(raw))
        elif f["kind"] == "phone":
            digits = re.sub(r"[\s\-()]", "", raw)
            if not re.fullmatch(r"\+?\d{10,13}", digits):
                errors.append("Phone number: please enter a valid number (10 digits, optionally with +91)")
            else:
                raw = digits
        elif f["kind"] == "textarea" and len(raw) > 2000:
            errors.append(f"{f['label']}: please keep it under 2000 characters")
        elif f["kind"] in ("text",) and len(raw) > 200:
            errors.append(f"{f['label']}: please keep it under 200 characters")
        if f["name"] == "address" and raw and len(raw) < 10:
            errors.append("Contact address: please enter your full address with PIN code")
        values[f["name"]] = raw
    return values, errors
