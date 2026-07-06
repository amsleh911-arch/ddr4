class Config:
    SECRET_KEY = "smart-employment-2026"

    # ملاحظة: استخدم ترميز كلمة المرور بشكل صحيح (URL encoding)
    # مثال: password = "كلمة_المرور" لا يجب وضعها خام هنا لأنها تسبب UnicodeEncodeError في pymysql.
    SQLALCHEMY_DATABASE_URI = "mysql+pymysql://root:%D9%83%D9%84%D9%85%D8%A9_%D8%A7%D9%84%D9%85%D8%B1%D9%88%D8%B1@localhost/smart_employment"


    SQLALCHEMY_TRACK_MODIFICATIONS = False