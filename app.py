from flask import Flask, render_template, request, redirect, url_for, flash, session, make_response, abort
from flask_pymongo import PyMongo
from bson.objectid import ObjectId
from bson.errors import InvalidId
import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from gridfs import GridFS
from pdfminer.high_level import extract_text as pdf_extract_text
from docx import Document as DocxDocument
from openpyxl import load_workbook
import io

app = Flask(__name__)
app.config.from_object("config.Config")
mongo = PyMongo(app)
fs = GridFS(mongo.db)
SCIENCE_SUBJECTS = {"Physics", "Biology", "Chemistry"}


def get_allowed_grades(subject_name: str) -> list[str]:
    return ["MYP 4", "MYP 5"] if subject_name in SCIENCE_SUBJECTS else ["MYP 1", "MYP 2", "MYP 3", "MYP 4", "MYP 5"]


def ensure_preview_texts(subject_name: str, criteria_list: list[dict]) -> list[dict]:
    """Populate preview_text for file criteria that were stored before extraction existed."""
    if not criteria_list:
        return []

    for idx, criterion in enumerate(criteria_list):
        if criterion.get("type") != "file":
            continue
        if criterion.get("preview_text"):
            continue
        file_id = criterion.get("file_id")
        if not file_id:
            criterion["preview_text"] = "Preview not available: missing file reference."
            continue
        try:
            grid_file = fs.get(ObjectId(file_id))
            file_bytes = grid_file.read()
            preview_text = extract_preview_text(criterion.get("filename"), file_bytes)
            criterion["preview_text"] = preview_text
            mongo.db.subject_criteria.update_one(
                {"subject_name": subject_name, f"criteria.{idx}.file_id": file_id},
                {"$set": {f"criteria.{idx}.preview_text": preview_text, "updated_at": datetime.datetime.now(datetime.UTC)}}
            )
        except Exception as exc:
            criterion["preview_text"] = f"Preview not available: {exc}"
    return criteria_list


# ---------- CREATE DEFAULT USERS ----------
def create_default_users():
    """Create default users if they don't exist"""
    try:
        default_users = {
            'teachers': [
                {
                    'name': 'Default Teacher',
                    'email': 'teacher@mitgurukul.com',
                    'password': generate_password_hash('teacher@123'),
                    'created_at': datetime.datetime.now(datetime.UTC)
                }
            ],
            'students': [
                {
                    'name': 'Aarav',
                    'email': 'aarav@gmail.com',
                    'password': generate_password_hash('12345'),
                    'grade': '10',
                    'created_at': datetime.datetime.now(datetime.UTC)
                }
            ],
            'admins': [
                {
                    'name': 'Admin',
                    'email': 'admin@mitgurukul.com',
                    'password': generate_password_hash('admin@123'),
                    'created_at': datetime.datetime.now(datetime.UTC)
                }
            ]
        }

        for collection_name, users in default_users.items():
            collection = mongo.db[collection_name]
            for user in users:
                existing = collection.find_one({'email': user['email']})
                if not existing:
                    collection.insert_one(user)
                    print(f"✓ Created default user: {user['email']}")
    except Exception as e:
        print(f"⚠ Warning: Could not create default users - {e}")
        print("  This is normal if MongoDB is not connected yet.")


def create_sample_subjects():
    """Create sample subjects for testing if none exist"""
    try:
        # Check if subjects exist
        if mongo.db.subjects.count_documents({}) == 0:
            sample_subjects = [
                {
                    "name": "Mathematics",
                    "grade": "10",
                    "criteria": [
                        {
                            "letter": "A",
                            "name": "Knowing and understanding",
                            "strands": ["A.i", "A.ii", "A.iii"]
                        },
                        {
                            "letter": "B",
                            "name": "Investigating patterns",
                            "strands": ["B.i", "B.ii", "B.iii"]
                        }
                    ]
                },
                {
                    "name": "Science",
                    "grade": "10",
                    "criteria": [
                        {
                            "letter": "A",
                            "name": "Knowing and understanding",
                            "strands": ["A.i", "A.ii", "A.iii"]
                        },
                        {
                            "letter": "C",
                            "name": "Processing and evaluating",
                            "strands": ["C.i", "C.ii", "C.iii"]
                        }
                    ]
                },
                {
                    "name": "English",
                    "grade": "10",
                    "criteria": [
                        {
                            "letter": "A",
                            "name": "Analysing",
                            "strands": ["A.i", "A.ii", "A.iii"]
                        },
                        {
                            "letter": "D",
                            "name": "Using language",
                            "strands": ["D.i", "D.ii", "D.iii"]
                        }
                    ]
                }
            ]
            mongo.db.subjects.insert_many(sample_subjects)
            print(f"✓ Created {len(sample_subjects)} sample subjects")
    except Exception as e:
        print(f"⚠ Warning: Could not create sample subjects - {e}")
        print("  This is normal if MongoDB is not connected yet.")


# ---------- LOGIN DECORATOR ----------
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash("Please log in to access this page.", "warning")
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


def teacher_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash("Please log in to access this page.", "warning")
            return redirect(url_for('login'))
        if session.get('role') != 'teacher':
            flash("Access denied. Teachers only.", "danger")
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function


def student_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash("Please log in to access this page.", "warning")
            return redirect(url_for('login'))
        if session.get('role') != 'student':
            flash("Access denied. Students only.", "danger")
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function


def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash("Please log in to access this page.", "warning")
            return redirect(url_for('login'))
        if session.get('role') != 'admin':
            flash("Access denied. Admins only.", "danger")
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function


# ---------- HOME: choose role ----------
@app.route("/")
def index():
    if 'user_id' in session:
        # Already logged in, redirect to appropriate dashboard
        if session.get('role') == 'teacher':
            return redirect(url_for('teacher_dashboard'))
        elif session.get('role') == 'student':
            return redirect(url_for('student_dashboard'))
        elif session.get('role') == 'admin':
            return redirect(url_for('admin_dashboard'))
    return redirect(url_for('login'))


# ---------- AUTHENTICATION ----------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")
        role = request.form.get("role")

        # Find user based on role
        if role == "teacher":
            user = mongo.db.teachers.find_one({"email": email})
        elif role == "admin":
            user = mongo.db.admins.find_one({"email": email})
        else:
            user = mongo.db.students.find_one({"email": email})

        if user and check_password_hash(user.get("password", ""), password):
            # Login successful
            session['user_id'] = str(user['_id'])
            session['email'] = user['email']
            session['name'] = user['name']
            session['role'] = role
            if role == 'student':
                session['grade'] = user.get('grade', '')


            # Redirect to appropriate dashboard
            if role == "teacher":
                return redirect(url_for('teacher_dashboard'))
            elif role == "admin":
                return redirect(url_for('admin_dashboard'))
            else:
                return redirect(url_for('student_dashboard'))
        else:
            flash("Invalid email or password.", "danger")

    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        password = request.form.get("password")
        confirm_password = request.form.get("confirm_password")
        role = request.form.get("role")
        grade = request.form.get("grade") if role == "student" else None

        # Validate passwords match
        if password != confirm_password:
            flash("Passwords do not match.", "danger")
            return render_template("login.html")

        # Check if email already exists
        if role == "teacher":
            existing_user = mongo.db.teachers.find_one({"email": email})
        elif role == "admin":
            existing_user = mongo.db.admins.find_one({"email": email})
        else:
            existing_user = mongo.db.students.find_one({"email": email})

        if existing_user:
            flash("Email already registered. Please log in.", "warning")
            return redirect(url_for('login'))

        # Create new user
        hashed_password = generate_password_hash(password)
        user_doc = {
            "name": name,
            "email": email,
            "password": hashed_password,
            "created_at": datetime.datetime.now(datetime.UTC)
        }

        if role == "student":
            user_doc["grade"] = grade
            user_id = mongo.db.students.insert_one(user_doc).inserted_id
        elif role == "admin":
            user_id = mongo.db.admins.insert_one(user_doc).inserted_id
        else:
            user_id = mongo.db.teachers.insert_one(user_doc).inserted_id

        # Auto-login after registration
        session['user_id'] = str(user_id)
        session['email'] = email
        session['name'] = name
        session['role'] = role
        if role == 'student':
            session['grade'] = grade

        flash("Registration successful! Welcome to IDP Portal.", "success")

        # Redirect to appropriate dashboard
        if role == "teacher":
            return redirect(url_for('teacher_dashboard'))
        elif role == "admin":
            return redirect(url_for('admin_dashboard'))
        else:
            return redirect(url_for('student_dashboard'))

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for('login'))


# ================== TEACHER SIDE ==================

@app.route("/teacher/dashboard", methods=["GET", "POST"])
@teacher_required
def teacher_dashboard():
    selected_year = request.form.get('academic_year') or request.args.get('academic_year') or '2025-26'
    selected_grade = request.form.get('grade') or request.args.get('grade') or ''
    selected_trimester = request.form.get('trimester') or request.args.get('trimester') or '1'

    # Fetch all subjects from the database
    subjects = list(mongo.db.subjects.find())

    return render_template('teacher/dashboard.html',
                         subjects=subjects,
                         selected_year=selected_year,
                         selected_grade=selected_grade,
                         selected_trimester=selected_trimester)


@app.route("/teacher/subject/<subject_name>", methods=["GET", "POST"])
@teacher_required
def teacher_subject_detail(subject_name):
    """Teacher subject detail page showing assessment criteria added by admin"""
    selected_year = request.args.get('academic_year') or '2025-26'

    # Fetch criteria for this subject from database (same as admin view)
    subject_data = mongo.db.subject_criteria.find_one({"subject_name": subject_name})

    criteria_list = []
    if subject_data and 'criteria' in subject_data:
        criteria_list = ensure_preview_texts(subject_name, subject_data['criteria'])

    allowed_grades = get_allowed_grades(subject_name)

    assessments = list(mongo.db.assessments.find({
        "subject_name": subject_name,
        "academic_year": selected_year
    }).sort("created_at", -1))

    return render_template('teacher/subject_detail.html',
                         subject_name=subject_name,
                         criteria_list=criteria_list,
                         selected_year=selected_year,
                         assessments=assessments,
                         allowed_grades=allowed_grades)


@app.route("/teacher/subject/<subject_name>/create-assessment", methods=["POST"])
@teacher_required
def teacher_create_assessment(subject_name):
    """Create a new assessment for a subject with selected grade and trimester"""
    grade = request.form.get("grade")
    trimester = int(request.form.get("trimester"))
    code = request.form.get("code")
    title = request.form.get("title")
    academic_year = request.form.get("academic_year")

    # Collect selected criteria and strands
    selected_criteria = []
    for criterion_letter in ['A', 'B', 'C', 'D']:
        strands = []
        for i in range(1, 5):  # 4 strands per criterion
            strand_name = f"strand_{criterion_letter}_{i}"
            if request.form.get(strand_name):
                strands.append(f"{criterion_letter}.{i}")

        if strands:  # Only add criterion if it has selected strands
            selected_criteria.append({
                "letter": criterion_letter,
                "strands": strands
            })

    if not selected_criteria:
        flash("Please select at least one criterion strand before creating an assessment.", "danger")
        return redirect(url_for('teacher_subject_detail', subject_name=subject_name, academic_year=academic_year))

    # Create assessment document
    assessment_doc = {
        "academic_year": academic_year,
        "grade": grade,
        "subject_name": subject_name,
        "trimester": trimester,
        "code": code,
        "title": title,
        "selected_criteria": selected_criteria,
        "created_by": session.get('name', 'Unknown Teacher'),
        "created_at": datetime.datetime.now(datetime.UTC)
    }

    mongo.db.assessments.insert_one(assessment_doc)
    flash(f"Assessment '{title}' created successfully for {grade} - Trimester {trimester}!", "success")

    return redirect(url_for('teacher_subject_detail', subject_name=subject_name, academic_year=academic_year))


@app.route("/teacher/assessment/<assessment_id>/delete", methods=["POST"])
@teacher_required
def teacher_delete_assessment(assessment_id):
    assessment = mongo.db.assessments.find_one({"_id": ObjectId(assessment_id)})
    if not assessment:
        flash("Assessment not found.", "danger")
        return redirect(request.referrer or url_for('teacher_dashboard'))

    mongo.db.assessments.delete_one({"_id": assessment["_id"]})
    flash(f"Assessment '{assessment.get('title', 'Untitled')}' deleted successfully.", "info")
    return redirect(url_for('teacher_subject_detail',
                            subject_name=assessment.get('subject_name'),
                            academic_year=assessment.get('academic_year', '2025-26')))


@app.route("/teacher/assignments/<subject_name>/<grade>/<int:trimester>", methods=["GET"])
@teacher_required
def teacher_assignment_view(subject_name, grade, trimester):
    """View and manage assignments for a specific subject, grade, and trimester"""
    selected_year = request.args.get('academic_year') or '2025-26'

    # Fetch assignments from database
    assignments = list(mongo.db.assignments.find({
        'subject_name': subject_name,
        'grade': grade,
        'trimester': trimester,
        'academic_year': selected_year
    }))

    return render_template('teacher/assignment_view.html',
                         subject_name=subject_name,
                         grade=grade,
                         trimester=trimester,
                         academic_year=selected_year,
                         assignments=assignments)


@app.route("/teacher/assignments/create/<subject_name>/<grade>/<int:trimester>/<academic_year>", methods=["POST"])
@teacher_required
def teacher_create_assignment_direct(subject_name, grade, trimester, academic_year):
    """Create a new assignment directly"""
    code = request.form.get("code")
    title = request.form.get("title")

    # Collect selected criteria
    selected_criteria = []
    for letter in ['A', 'B', 'C', 'D']:
        if request.form.get(f"criteria_{letter}"):
            selected_criteria.append({"letter": letter, "strands": []})

    assignment_doc = {
        "academic_year": academic_year,
        "grade": grade,
        "subject_name": subject_name,
        "trimester": trimester,
        "code": code,
        "title": title,
        "selected_criteria": selected_criteria,
        "created_by": session.get('name', 'Unknown Teacher'),
        "created_at": datetime.datetime.now(datetime.UTC)
    }

    mongo.db.assignments.insert_one(assignment_doc)
    flash("Assignment created successfully!", "success")

    return redirect(url_for('teacher_assignment_view',
                           subject_name=subject_name,
                           grade=grade,
                           trimester=trimester,
                           academic_year=academic_year))


@app.route("/teacher/assignments/new/<subject_id>", methods=["GET", "POST"])
@teacher_required
def create_assignment(subject_id):
    subject = mongo.db.subjects.find_one({"_id": ObjectId(subject_id)})
    if not subject:
        flash("Subject not found", "danger")
        return redirect(url_for("teacher_dashboard"))

    if request.method == "POST":
        academic_year = request.form.get("academic_year")
        grade = request.form.get("grade")
        trimester = int(request.form.get("trimester"))
        code = request.form.get("code")  # FA1, FA2...
        title = request.form.get("title")

        selected_criteria = []
        # criteria checkboxes like criteria_A, criteria_B...
        for crit in subject["criteria"]:
            letter = crit["letter"]
            if request.form.get(f"criteria_{letter}"):
                # collect selected strands for this criterion
                strands = []
                for strand in crit["strands"]:
                    # name like strand_A_i etc (we'll define in template)
                    field_name = f"strand_{letter}_{strand.replace('.', '_')}"
                    if request.form.get(field_name):
                        strands.append(strand)
                selected_criteria.append({"letter": letter, "strands": strands})

        assignment_doc = {
            "academic_year": academic_year,
            "grade": grade,
            "subject_id": subject["_id"],
            "subject_name": subject["name"],
            "trimester": trimester,
            "code": code,
            "title": title,
            "selected_criteria": selected_criteria,
            "created_by": "demo_teacher",  # later replace with login
            "created_at": datetime.datetime.now(datetime.UTC)
        }

        mongo.db.assignments.insert_one(assignment_doc)
        flash("Assignment created successfully", "success")
        return redirect(url_for("teacher_dashboard"))

    # GET -> show form
    academic_year = request.args.get("academic_year", "")
    grade = request.args.get("grade", "")
    trimester = request.args.get("trimester", "1")

    return render_template(
        "teacher/create_assignment.html",
        subject=subject,
        academic_year=academic_year,
        grade=grade,
        trimester=trimester,
        allowed_grades=get_allowed_grades(subject.get("name", ""))
    )


# ================== STUDENT SIDE ==================

@app.route("/student/dashboard", methods=["GET", "POST"])
@student_required
def student_dashboard():
    grade_options = ["MYP 1", "MYP 2", "MYP 3", "MYP 4", "MYP 5"]

    assignments = []
    selected_grade = request.args.get("grade")
    selected_subject = None
    selected_trimester = None
    student_name = None
    student = None

    if selected_grade not in grade_options:
        selected_grade = None

    if request.method == "POST":
        student_name = request.form.get("student_name")
        selected_grade = request.form.get("grade") if request.form.get("grade") in grade_options else selected_grade
        selected_subject = request.form.get("subject_name")
        selected_trimester = request.form.get("trimester")

        if selected_grade and student_name:
            student = mongo.db.students.find_one({"name": student_name, "grade": selected_grade})
            if not student:
                student_id = mongo.db.students.insert_one(
                    {"name": student_name, "grade": selected_grade}
                ).inserted_id
                student = mongo.db.students.find_one({"_id": student_id})

        if selected_grade and selected_subject:
            query = {"grade": selected_grade, "subject_name": selected_subject}
            if selected_trimester:
                query["trimester"] = int(selected_trimester)
            assignments = list(mongo.db.assignments.find(query).sort("code", 1))

    subjects_with_criteria = list(mongo.db.subject_criteria.find().sort("subject_name", 1))

    assignment_counts = {}
    if selected_grade:
        for row in mongo.db.assessments.aggregate([
            {"$match": {"grade": selected_grade}},
            {"$group": {"_id": "$subject_name", "count": {"$sum": 1}}}
        ]):
            subject_key = row.get("_id")
            if subject_key:
                assignment_counts[subject_key] = row.get("count", 0)

    return render_template(
        "student/dashboard.html",
        assignments=assignments,
        subjects_with_criteria=subjects_with_criteria,
        selected_grade=selected_grade,
        selected_subject=selected_subject,
        selected_trimester=selected_trimester,
        student=student,
        student_name=student_name,
        grade_options=grade_options,
        assignment_counts=assignment_counts
    )


@app.route("/student/assignment/<assignment_id>", methods=["GET", "POST"])
@student_required
def student_assignment_form(assignment_id):
    assessment_doc = mongo.db.assessments.find_one({"_id": ObjectId(assignment_id)})
    if not assessment_doc:
        assessment_doc = mongo.db.assignments.find_one({"_id": ObjectId(assignment_id)})  # legacy fallback
    if not assessment_doc:
        flash("Assignment not found", "danger")
        return redirect(url_for("student_dashboard"))

    if request.method == "POST":
        student_name = request.form.get("student_name")
        grade = request.form.get("grade")
        reflection_id = request.form.get("reflection_id")

        student = None
        current_user_id = session.get('user_id')
        if current_user_id:
            try:
                student = mongo.db.students.find_one({"_id": ObjectId(current_user_id)})
            except (InvalidId, TypeError):
                student = None
        if not student and student_name and grade:
            student = mongo.db.students.find_one({"name": student_name, "grade": grade})
        if not student:
            student_id = mongo.db.students.insert_one({"name": student_name or session.get('name', 'Student'), "grade": grade}).inserted_id
            student = mongo.db.students.find_one({"_id": student_id})

        achieved = min(max(float(request.form.get("achieved_marks", 0)), 0), 100)
        goal = min(max(float(request.form.get("goal_marks", 0)), 0), 100)
        remark = request.form.get("remark")

        update_fields = {
            "achieved_marks": achieved,
            "goal_marks": goal,
            "remark": remark,
            "updated_at": datetime.datetime.now(datetime.UTC)
        }

        if reflection_id:
            mongo.db.student_assessments.update_one(
                {"_id": ObjectId(reflection_id), "student_id": student["_id"]},
                {"$set": update_fields}
            )
            flash("Reflection updated.", "success")
        else:
            doc = {
                "student_id": student["_id"],
                "assignment_id": assessment_doc["_id"],
                "academic_year": assessment_doc.get("academic_year"),
                "grade": grade,
                "subject_name": assessment_doc.get("subject_name"),
                "trimester": assessment_doc.get("trimester"),
                "assignment_code": assessment_doc.get("code"),
                **update_fields,
                "created_at": datetime.datetime.now(datetime.UTC)
            }
            mongo.db.student_assessments.insert_one(doc)
            flash("Reflection saved.", "success")
        return redirect(request.referrer or url_for("student_dashboard"))

    return render_template("student/assignment_form.html", assignment=assessment_doc)


@app.route("/student/subject/<subject_name>")
@student_required
def student_subject_detail(subject_name):
    selected_grade = request.args.get("grade") or session.get("grade")
    if not selected_grade:
        flash("Please select a grade before opening a subject.", "warning")
        return redirect(url_for("student_dashboard"))

    subject_data = mongo.db.subject_criteria.find_one({"subject_name": subject_name})
    criteria_list = subject_data['criteria'] if subject_data and 'criteria' in subject_data else []

    assessments = list(mongo.db.assessments.find({
        "subject_name": subject_name,
        "grade": selected_grade
    }).sort([("trimester", 1), ("created_at", -1)]))

    student_name = session.get('name', '')
    student_doc = None
    current_user_id = session.get('user_id')
    if current_user_id:
        try:
            student_doc = mongo.db.students.find_one({"_id": ObjectId(current_user_id)})
        except (InvalidId, TypeError):
            student_doc = None
    if not student_doc:
        student_doc = mongo.db.students.find_one({"name": student_name, "grade": selected_grade})

    student_reflections = {}
    if student_doc:
        for reflection in mongo.db.student_assessments.find({
            "student_id": student_doc["_id"],
            "subject_name": subject_name,
            "grade": selected_grade
        }):
            student_reflections[str(reflection["assignment_id"])] = reflection

    return render_template(
        "student/subject_detail.html",
        subject_name=subject_name,
        criteria_list=criteria_list,
        assessments=assessments,
        selected_grade=selected_grade,
        student_name=student_name,
        student_reflections=student_reflections
    )


# ================== ADMIN SIDE ==================

@app.route("/admin/dashboard")
@admin_required
def admin_dashboard():
    # Get statistics
    total_teachers = mongo.db.teachers.count_documents({})
    total_students = mongo.db.students.count_documents({})
    total_assignments = mongo.db.assignments.count_documents({})
    total_submissions = mongo.db.student_assessments.count_documents({})

    # Get recent activity
    recent_teachers = list(mongo.db.teachers.find().sort("created_at", -1).limit(5))
    recent_students = list(mongo.db.students.find().sort("created_at", -1).limit(5))
    recent_assignments = list(mongo.db.assignments.find().sort("created_at", -1).limit(5))

    return render_template(
        "admin/dashboard.html",
        total_teachers=total_teachers,
        total_students=total_students,
        total_assignments=total_assignments,
        total_submissions=total_submissions,
        recent_teachers=recent_teachers,
        recent_students=recent_students,
        recent_assignments=recent_assignments
    )


@app.route("/admin/subject/<subject_name>", methods=["GET"])
@admin_required
def admin_subject_detail(subject_name):
    """Admin subject detail page showing assessment criteria"""
    # Fetch criteria for this subject from database
    subject_data = mongo.db.subject_criteria.find_one({"subject_name": subject_name})

    criteria_list = []
    if subject_data and 'criteria' in subject_data:
        criteria_list = ensure_preview_texts(subject_name, subject_data['criteria'])

    return render_template('admin/subject_detail.html',
                         subject_name=subject_name,
                         criteria_list=criteria_list,
                         allowed_grades=get_allowed_grades(subject_name))


@app.route("/admin/subject/<subject_name>/add-criteria", methods=["POST"])
@admin_required
def admin_add_criteria(subject_name):
    """Add assessment criteria for a subject"""
    input_method = request.form.get("inputMethod", "manual")

    if input_method == "file":
        # Handle file upload
        if 'criteria_file' not in request.files:
            flash("No file uploaded", "danger")
            return redirect(url_for('admin_subject_detail', subject_name=subject_name))
        criteria_file = request.files['criteria_file']
        if not criteria_file or criteria_file.filename == '':
            flash("No file selected", "danger")
            return redirect(url_for('admin_subject_detail', subject_name=subject_name))
        file_bytes = criteria_file.read()
        try:
            file_id = fs.put(file_bytes, filename=criteria_file.filename, content_type=criteria_file.content_type)
        except Exception as exc:
            flash(f"Could not store file: {exc}", "danger")
            return redirect(url_for('admin_subject_detail', subject_name=subject_name))

        preview_text = extract_preview_text(criteria_file.filename, file_bytes)

        new_criterion = {
            "type": "file",
            "file_id": str(file_id),
            "filename": criteria_file.filename,
            "content_type": criteria_file.content_type,
            "preview_text": preview_text,
            "created_at": datetime.datetime.now(datetime.UTC)
        }
    else:
        # Handle manual text input
        criteria_text = request.form.get("criteria_text", "").strip()

        if not criteria_text:
            flash("Please enter assessment criteria text", "danger")
            return redirect(url_for('admin_subject_detail', subject_name=subject_name))

        # Store the criteria as a single text document
        new_criterion = {
            "type": "text",
            "content": criteria_text,
            "created_at": datetime.datetime.now(datetime.UTC)
        }

    # Check if subject criteria exists
    subject_data = mongo.db.subject_criteria.find_one({"subject_name": subject_name})

    if subject_data:
        # Update existing document - add to criteria array
        mongo.db.subject_criteria.update_one(
            {"subject_name": subject_name},
            {
                "$push": {"criteria": new_criterion},
                "$set": {"updated_at": datetime.datetime.now(datetime.UTC)}
            }
        )
    else:
        # Create new document
        mongo.db.subject_criteria.insert_one({
            "subject_name": subject_name,
            "criteria": [new_criterion],
            "created_at": datetime.datetime.now(datetime.UTC),
            "updated_at": datetime.datetime.now(datetime.UTC)
        })

    flash("Assessment criteria added successfully!", "success")
    return redirect(url_for('admin_subject_detail', subject_name=subject_name))


@app.route("/criteria/file/<file_id>")
@login_required
def serve_criteria_file(file_id):
    try:
        grid_file = fs.get(ObjectId(file_id))
    except Exception:
        abort(404)
    response = make_response(grid_file.read())
    response.mimetype = grid_file.content_type or 'application/octet-stream'
    response.headers['Content-Disposition'] = f"inline; filename=\"{grid_file.filename}\""
    return response


def extract_preview_text(filename: str, file_bytes: bytes) -> str:
    """Attempt to extract plain text from common document types."""
    if not filename:
        return ""
    name_lower = filename.lower()
    try:
        if name_lower.endswith('.pdf'):
            return pdf_extract_text(io.BytesIO(file_bytes))
        if name_lower.endswith('.docx'):
            document = DocxDocument(io.BytesIO(file_bytes))
            return "\n".join([para.text for para in document.paragraphs])
        if name_lower.endswith('.doc'):
            # Basic fallback for legacy DOC files
            return "Preview not available for .doc files. Please download to view.";
        if name_lower.endswith('.txt') or name_lower.endswith('.csv'):
            return file_bytes.decode('utf-8', errors='ignore')
        if name_lower.endswith('.xlsx'):
            wb = load_workbook(io.BytesIO(file_bytes), read_only=True)
            sheet = wb.active
            rows = []
            for row in sheet.iter_rows(values_only=True):
                rows.append("\t".join([str(cell) if cell is not None else '' for cell in row]))
            return "\n".join(rows)
    except Exception as exc:
        return f"Preview not available: {exc}"

    return "Preview not available for this file type."


if __name__ == "__main__":
    # Create default users and sample subjects on startup
    with app.app_context():
        create_default_users()
        create_sample_subjects()

    app.run(debug=True, port=8800)
