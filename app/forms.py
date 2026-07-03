"""WTForms form definitions."""
from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed, FileField
from wtforms import (
    BooleanField,
    FloatField,
    PasswordField,
    SelectField,
    StringField,
    SubmitField,
    TextAreaField,
)
from wtforms.validators import (
    DataRequired,
    Email,
    EqualTo,
    Length,
    NumberRange,
    Optional,
    URL,
)


class GraduateRegisterForm(FlaskForm):
    full_name = StringField("الاسم الكامل", validators=[DataRequired(), Length(max=150)])
    email = StringField("البريد الجامعي", validators=[DataRequired(), Email(), Length(max=255)])
    password = PasswordField("كلمة المرور", validators=[DataRequired(), Length(min=8)])
    confirm = PasswordField(
        "تأكيد كلمة المرور", validators=[DataRequired(), EqualTo("password", message="كلمتا المرور غير متطابقتين")]
    )
    submit = SubmitField("إنشاء حساب خريج")


class CompanyRegisterForm(FlaskForm):
    name = StringField("اسم الشركة", validators=[DataRequired(), Length(max=150)])
    email = StringField("البريد الإلكتروني", validators=[DataRequired(), Email(), Length(max=255)])
    password = PasswordField("كلمة المرور", validators=[DataRequired(), Length(min=8)])
    confirm = PasswordField(
        "تأكيد كلمة المرور", validators=[DataRequired(), EqualTo("password", message="كلمتا المرور غير متطابقتين")]
    )
    industry = StringField("القطاع", validators=[Optional(), Length(max=120)])
    location = StringField("الموقع", validators=[Optional(), Length(max=120)])
    submit = SubmitField("إنشاء حساب شركة")


class LoginForm(FlaskForm):
    email = StringField("البريد الإلكتروني", validators=[DataRequired(), Email()])
    password = PasswordField("كلمة المرور", validators=[DataRequired()])
    remember = BooleanField("تذكرني")
    submit = SubmitField("تسجيل الدخول")


class GraduateProfileForm(FlaskForm):
    full_name = StringField("الاسم الكامل", validators=[DataRequired(), Length(max=150)])
    phone = StringField("رقم الجوال", validators=[Optional(), Length(max=30)])
    major = StringField("التخصص", validators=[Optional(), Length(max=150)])
    gpa = FloatField("المعدل التراكمي", validators=[Optional(), NumberRange(min=0, max=5)])
    skills = StringField("المهارات (مفصولة بفواصل)", validators=[Optional(), Length(max=500)])
    qualifications = TextAreaField("المؤهلات", validators=[Optional(), Length(max=2000)])
    bio = TextAreaField("نبذة تعريفية", validators=[Optional(), Length(max=2000)])
    resume = FileField(
        "السيرة الذاتية (PDF/DOC/DOCX)",
        validators=[Optional(), FileAllowed(["pdf", "doc", "docx"], "الملفات المسموحة: PDF, DOC, DOCX")],
    )
    submit = SubmitField("حفظ الملف الشخصي")


class CompanyProfileForm(FlaskForm):
    name = StringField("اسم الشركة", validators=[DataRequired(), Length(max=150)])
    industry = StringField("القطاع", validators=[Optional(), Length(max=120)])
    website = StringField("الموقع الإلكتروني", validators=[Optional(), URL(), Length(max=255)])
    location = StringField("الموقع", validators=[Optional(), Length(max=120)])
    description = TextAreaField("نبذة عن الشركة", validators=[Optional(), Length(max=3000)])
    submit = SubmitField("حفظ بيانات الشركة")


class JobForm(FlaskForm):
    title = StringField("المسمى الوظيفي", validators=[DataRequired(), Length(max=180)])
    major = StringField("التخصص المطلوب", validators=[Optional(), Length(max=150)])
    location = StringField("موقع العمل", validators=[Optional(), Length(max=120)])
    job_type = SelectField(
        "نوع الدوام",
        choices=[
            ("دوام كامل", "دوام كامل"),
            ("دوام جزئي", "دوام جزئي"),
            ("تدريب", "تدريب"),
            ("عن بُعد", "عن بُعد"),
        ],
    )
    salary = StringField("الراتب", validators=[Optional(), Length(max=80)])
    skills = StringField("المهارات المطلوبة (مفصولة بفواصل)", validators=[Optional(), Length(max=500)])
    requirements = TextAreaField("المتطلبات", validators=[Optional(), Length(max=3000)])
    description = TextAreaField("الوصف الوظيفي", validators=[DataRequired(), Length(max=5000)])
    is_active = BooleanField("الوظيفة مفعّلة", default=True)
    submit = SubmitField("حفظ الوظيفة")


class ApplicationForm(FlaskForm):
    cover_letter = TextAreaField("رسالة تعريفية (اختياري)", validators=[Optional(), Length(max=2000)])
    submit = SubmitField("تقديم الطلب")
