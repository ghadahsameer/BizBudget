"""All Arabic text used in Python code (flash messages, choices).

Page text lives in the templates. Anything that Python sends to the
user goes here, so we can find and fix wording in one place.
"""

APP_NAME = "BizBudget"

# General
HELLO = "مرحباً بك في BizBudget"
PAGE_NOT_FOUND = "الصفحة غير موجودة."
SERVER_ERROR = "حدث خطأ غير متوقع. يرجى المحاولة مرة أخرى."

# Register
REGISTER_MISSING_FIELDS = "يرجى تعبئة جميع الحقول."
EMAIL_INVALID = "صيغة البريد الإلكتروني غير صحيحة. مثال: name@example.com"
PASSWORD_WEAK = ("كلمة المرور يجب أن تكون 8 أحرف على الأقل، وتحتوي على حرف كبير "
                 "وحرف صغير ورقم ورمز خاص مثل ! أو @.")
EMAIL_TAKEN = "هذا البريد الإلكتروني مسجّل مسبقاً."
REGISTER_SUCCESS = "تم إنشاء الحساب. يرجى تسجيل الدخول."

# Login / logout
LOGIN_SUCCESS = "تم تسجيل الدخول بنجاح."
LOGIN_FAILED = "البريد الإلكتروني أو كلمة المرور غير صحيحة."
LOGIN_REQUIRED = "يرجى تسجيل الدخول أولاً."
LOGOUT_SUCCESS = "تم تسجيل الخروج."

# Business
BUSINESS_SETUP_FIRST = "يرجى إعداد بيانات مشروعك أولاً."
BUSINESS_NAME_REQUIRED = "اسم المشروع مطلوب."
BUSINESS_SAVED = "تم حفظ بيانات المشروع."

# Business types: the key is saved in the database, the value is shown.
BUSINESS_TYPES = {
    "retail": "متجر تجزئة",
    "home": "مشروع منزلي",
    "food": "مقهى / مطعم",
    "online": "متجر إلكتروني",
    "services": "مشروع خدمات",
    "other": "أخرى",
}

# The 9 categories every new business starts with: (name, type).
# Same list as the old prototype, in Arabic. Type is saved as 'income' or 'expense'.
DEFAULT_CATEGORIES = [
    ("الإيجار", "expense"),
    ("الرواتب", "expense"),
    ("الكهرباء والماء", "expense"),
    ("المستلزمات", "expense"),
    ("التسويق", "expense"),
    ("مصروفات أخرى", "expense"),
    ("المبيعات", "income"),
    ("الخدمات", "income"),
    ("دخل آخر", "income"),
]
