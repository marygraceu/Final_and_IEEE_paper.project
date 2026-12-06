import os
import pandas as pd

from flask import Flask, render_template, request, redirect, url_for, flash, send_from_directory, abort

from flask_wtf.csrf import CSRFProtect

from flask_login import (
    LoginManager,
    login_user,
    login_required,
    logout_user,
    current_user
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from werkzeug.utils import secure_filename

from PIL import Image, UnidentifiedImageError

from forms import RegisterForm, LoginForm
from models import db, User, Student


# STEP 1: INITIALIZE FLASK APPLICATION

app = Flask(__name__, instance_relative_config=True)
csrf = CSRFProtect(app)


# STEP 2: APPLICATION CONFIGURATION

os.makedirs(app.instance_path, exist_ok=True)

app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY')

if not app.config['SECRET_KEY']:
    raise RuntimeError(
        "SECRET_KEY is not set. Please configure the SECRET_KEY environment variable."
    )

app.config['SQLALCHEMY_DATABASE_URI'] = (
    'sqlite:///' + os.path.join(app.instance_path, 'app.db')
)

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

app.config['UPLOAD_FOLDER'] = os.path.join(
    app.static_folder,
    'uploads'
)

app.config['MAX_CONTENT_LENGTH'] = 2 * 1024 * 1024

csrf = CSRFProtect(app)

RESEARCH_FOLDER = os.path.join(
    app.static_folder,
    "research"
)
ALLOWED_RESEARCH_FILES = {
    "battery_mode_distribution.png",
    "average_load_per_battery_mode.png",
    "battery_power_vs_soc.png",
    "battery_power_boxplot.png",
    "correlation_heatmap.png",
    "electrical_load_timeseries.png",
    "electrical_load_battery_animation.gif",
    "battery_soc_animation.gif",
    "battery_mode_counts.csv",
    "battery_mode_averages.csv",
    "correlation_matrix.csv",
    "electrical_load_battery_interactive.html",
    "battery_soc_interactive.html",
    "cleaned_dataset_preview.csv",
}

@app.route("/research-files/<path:filename>")
@login_required
def research_file(filename):
    if filename not in ALLOWED_RESEARCH_FILES:
        abort(404)

    return send_from_directory(RESEARCH_FOLDER, filename)

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png'}
ALLOWED_MIME_TYPES = {'image/jpeg', 'image/png'}


# STEP 3: INITIALIZE DATABASE

db.init_app(app)


# STEP 4: INITIALIZE LOGIN MANAGER

login_manager = LoginManager(app)
login_manager.login_view = 'login'


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


# STEP 5: FILE VALIDATION

def allowed_file(filename):
    return (
        '.' in filename
        and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS
    )


# STEP 6: HOME ROUTES

@app.route('/')
def home():
    return render_template('home.html')


@app.route('/about')
def about():
    return render_template('about.html')


@app.route('/contact')
def contact():
    return render_template('contact.html')


# STEP 7: USER REGISTRATION

@app.route('/register', methods=['GET', 'POST'])
def register():

    form = RegisterForm()

    if form.validate_on_submit():

        existing_user = User.query.filter_by(
            email=form.email.data
        ).first()

        if existing_user:
            flash("Email already registered.")
            return redirect(url_for('register'))

        hashed_password = generate_password_hash(
            form.password.data
        )

        user = User(
            email=form.email.data,
            password=hashed_password,
            role='viewer'
        )

        db.session.add(user)
        db.session.commit()

        flash("Registration successful!")

        return redirect(url_for('login'))

    return render_template(
        'register.html',
        form=form
    )


# STEP 8: USER LOGIN

@app.route('/login', methods=['GET', 'POST'])
def login():

    form = LoginForm()

    if form.validate_on_submit():

        user = User.query.filter_by(
            email=form.email.data
        ).first()

        if user and check_password_hash(
            user.password,
            form.password.data
        ):

            login_user(user)

            flash("Logged in successfully!")

            return redirect(url_for('students'))

        flash("Invalid email or password.")

    return render_template(
        'login.html',
        form=form
    )


# STEP 9: USER LOGOUT

@app.route('/logout', methods=['POST'])
@login_required
def logout():
    logout_user()
    flash("You have been logged out.")
    return redirect(url_for('logout_confirmation'))


@app.route('/logout-confirmation')
def logout_confirmation():
    return render_template('logout.html')

# STEP 10: STUDENT LIST

@app.route('/students')
@login_required
def students():

    student_list = Student.query.order_by(
        Student.full_name
    ).all()

    return render_template(
        'students.html',
        students=student_list
    )


# STEP 11: RESEARCH DASHBOARD

@app.route('/research')
@login_required
def research():
    preview_file = os.path.join(
        RESEARCH_FOLDER,
        "cleaned_dataset_preview.csv"
    )

    preview_df = pd.read_csv(preview_file)
    preview = preview_df.to_dict(orient="records")
    columns = preview_df.columns.tolist()

    filter_summary = {
        "filter": "February 13–28, 2019",
        "rows": 23040,
        "start": "2019-02-13 00:00:00",
        "end": "2019-02-28 23:59:00"
    }

    return render_template(
        'research.html',
        preview=preview,
        columns=columns,
        filter_summary=filter_summary
    )
# STEP 12: ADD STUDENT - ADMIN ONLY

@app.route('/add-student', methods=['POST'])
@login_required
def add_student():

    if current_user.role != 'admin':
        flash("Permission denied. Admin access required.")
        return redirect(url_for('students'))

    name = request.form.get('name', '').strip()
    email = request.form.get('email', '').strip()

    if not name or not email:
        flash("Please complete all student fields.")
        return redirect(url_for('students'))

    existing_student = Student.query.filter_by(
        email=email
    ).first()

    if existing_student:
        flash("Student email already exists.")
        return redirect(url_for('students'))

    student = Student(
        full_name=name,
        email=email
    )

    db.session.add(student)
    db.session.commit()

    flash("Student added successfully!")

    return redirect(url_for('students'))


# STEP 13: DELETE STUDENT - ADMIN ONLY

@app.route('/delete-student/<int:id>', methods=['POST'])
@login_required
def delete_student(id):

    if current_user.role != 'admin':
        flash("Permission denied. Admin access required.")
        return redirect(url_for('students'))

    student = db.session.get(Student, id)

    if student is None:
        flash("Student not found.")
        return redirect(url_for('students'))

    db.session.delete(student)
    db.session.commit()

    flash("Student deleted successfully!")

    return redirect(url_for('students'))


# STEP 14: PROFILE MANAGEMENT AND IMAGE UPLOAD

@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():

    if request.method == 'POST':

        display_name = request.form.get(
            'display_name',
            ''
        ).strip()

        if not display_name:
            flash("Display name cannot be empty.")
            return redirect(url_for('profile'))

        current_user.display_name = display_name

        uploaded_file = request.files.get('profile_image')

        if uploaded_file and uploaded_file.filename:

            filename = secure_filename(
                uploaded_file.filename
            )

            if not filename or not allowed_file(filename):
                flash("Only JPG, JPEG, and PNG files are allowed.")
                return redirect(url_for('profile'))

            if uploaded_file.mimetype not in ALLOWED_MIME_TYPES:
                flash("Invalid image MIME type.")
                return redirect(url_for('profile'))

            try:

                uploaded_file.stream.seek(0)

                image = Image.open(uploaded_file.stream)
                image_format = image.format
                image.verify()

                valid_formats = {
                    'JPEG': ('jpg', 'jpeg'),
                    'PNG': ('png',)
                }

                extension = filename.rsplit('.', 1)[1].lower()

                if (
                    image_format not in valid_formats
                    or extension not in valid_formats[image_format]
                ):
                    flash(
                        "Image content does not match its file extension."
                    )
                    return redirect(url_for('profile'))

                uploaded_file.stream.seek(0)

                new_filename = (
                    f"user_{current_user.id}.{extension}"
                )

                save_path = os.path.join(
                    app.config['UPLOAD_FOLDER'],
                    new_filename
                )

                uploaded_file.save(save_path)

                current_user.image_filename = new_filename

            except (UnidentifiedImageError, OSError):
                flash("The uploaded file is not a valid image.")
                return redirect(url_for('profile'))

        db.session.commit()

        flash("Profile updated successfully!")

        return redirect(url_for('profile'))

    return render_template('profile.html')


# STEP 15: ERROR HANDLING

@app.errorhandler(404)
def page_not_found(error):
    return render_template('404.html'), 404


@app.errorhandler(413)
def file_too_large(error):
    flash("The uploaded file is too large. Maximum size is 2 MB.")
    return redirect(url_for('profile'))


# STEP 16: DATABASE INITIALIZATION AND RUN APPLICATION

def initialize_database():

    with app.app_context():

        db.create_all()

        table_name = User.__tablename__

        columns = [
            row[1]
            for row in db.session.execute(
                db.text(f"PRAGMA table_info('{table_name}')")
            ).fetchall()
        ]

        if 'role' not in columns:
            db.session.execute(
                db.text(
                    f"ALTER TABLE {table_name} "
                    "ADD COLUMN role VARCHAR(20) DEFAULT 'viewer' "
                    "NOT NULL"
                )
            )

        if 'display_name' not in columns:
            db.session.execute(
                db.text(
                    f"ALTER TABLE {table_name} "
                    "ADD COLUMN display_name VARCHAR(150)"
                )
            )

        if 'image_filename' not in columns:
            db.session.execute(
                db.text(
                    f"ALTER TABLE {table_name} "
                    "ADD COLUMN image_filename VARCHAR(255)"
                )
            )

        db.session.commit()


if __name__ == '__main__':
    initialize_database()
    app.run(debug=True)