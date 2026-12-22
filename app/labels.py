"""All text the user sees, in Arabic and English.

Python code:    labels.t("LOGIN_FAILED")
Templates:      {{ t("LOGIN_TITLE") }}
t() picks the language the user chose (saved in the session); Arabic is
the default. To add a sentence, add the same key to BOTH "ar" and "en".
"""
from flask import has_request_context, session

APP_NAME = "BizBudget"

DEFAULT_LANGUAGE = "ar"
LANGUAGES = ("ar", "en")
# Text direction for each language: Arabic right-to-left, English left-to-right.
DIRECTIONS = {"ar": "rtl", "en": "ltr"}

TEXT = {
    "ar": {
        # General
        "HELLO": "مرحباً بك في BizBudget",
        "PAGE_NOT_FOUND": "الصفحة غير موجودة.",
        "SERVER_ERROR": "حدث خطأ غير متوقع. يرجى المحاولة مرة أخرى.",
        "BACK_HOME": "العودة إلى الصفحة الرئيسية",
        "MENU": "القائمة",
        "CLOSE": "إغلاق",
        "SWITCH_LANGUAGE": "English",
        # Navbar
        "NAV_GREETING": "أهلاً، {name}",
        "NAV_BUSINESS": "بيانات المشروع",
        "NAV_LOGIN": "تسجيل الدخول",
        "NAV_REGISTER": "إنشاء حساب",
        "NAV_LOGOUT": "تسجيل الخروج",
        # Forms
        "FIELD_FULL_NAME": "الاسم الكامل",
        "FIELD_EMAIL": "البريد الإلكتروني",
        "FIELD_PASSWORD": "كلمة المرور",
        "PASSWORD_HINT": "8 أحرف على الأقل، وتحتوي على حرف كبير وحرف صغير ورقم ورمز خاص مثل ! أو @",
        # Login page
        "LOGIN_TITLE": "تسجيل الدخول",
        "LOGIN_BUTTON": "دخول",
        "NO_ACCOUNT": "ليس لديك حساب؟",
        # Register page
        "REGISTER_TITLE": "إنشاء حساب جديد",
        "REGISTER_BUTTON": "إنشاء الحساب",
        "HAVE_ACCOUNT": "لديك حساب؟",
        # Business page
        "BUSINESS_PAGE_TITLE": "بيانات المشروع",
        "BUSINESS_SETUP_TITLE": "إعداد مشروعك",
        "BUSINESS_EDIT_TITLE": "تعديل بيانات مشروعك",
        "FIELD_BUSINESS_NAME": "اسم المشروع",
        "FIELD_BUSINESS_TYPE": "نوع المشروع",
        "SAVE": "حفظ",
        # Register messages
        "REGISTER_MISSING_FIELDS": "يرجى تعبئة جميع الحقول.",
        "EMAIL_INVALID": "صيغة البريد الإلكتروني غير صحيحة. مثال: name@example.com",
        "PASSWORD_WEAK": ("كلمة المرور يجب أن تكون 8 أحرف على الأقل، وتحتوي على حرف كبير "
                          "وحرف صغير ورقم ورمز خاص مثل ! أو @."),
        "EMAIL_TAKEN": "هذا البريد الإلكتروني مسجّل مسبقاً.",
        "REGISTER_SUCCESS": "تم إنشاء الحساب. يرجى تسجيل الدخول.",
        # Login / logout messages
        "LOGIN_SUCCESS": "تم تسجيل الدخول بنجاح.",
        "LOGIN_FAILED": "البريد الإلكتروني أو كلمة المرور غير صحيحة.",
        "LOGIN_REQUIRED": "يرجى تسجيل الدخول أولاً.",
        "LOGOUT_SUCCESS": "تم تسجيل الخروج.",
        # Business messages
        "BUSINESS_SETUP_FIRST": "يرجى إعداد بيانات مشروعك أولاً.",
        "BUSINESS_NAME_REQUIRED": "اسم المشروع مطلوب.",
        "BUSINESS_SAVED": "تم حفظ بيانات المشروع.",
    },
    "en": {
        # General
        "HELLO": "Welcome to BizBudget",
        "PAGE_NOT_FOUND": "Page not found.",
        "SERVER_ERROR": "Something went wrong. Please try again.",
        "BACK_HOME": "Back to home page",
        "MENU": "Menu",
        "CLOSE": "Close",
        "SWITCH_LANGUAGE": "العربية",
        # Navbar
        "NAV_GREETING": "Hello, {name}",
        "NAV_BUSINESS": "Business details",
        "NAV_LOGIN": "Log in",
        "NAV_REGISTER": "Register",
        "NAV_LOGOUT": "Log out",
        # Forms
        "FIELD_FULL_NAME": "Full name",
        "FIELD_EMAIL": "Email",
        "FIELD_PASSWORD": "Password",
        "PASSWORD_HINT": "At least 8 characters, with an uppercase letter, a lowercase letter, a number and a special character like ! or @",
        # Login page
        "LOGIN_TITLE": "Log in",
        "LOGIN_BUTTON": "Log in",
        "NO_ACCOUNT": "No account?",
        # Register page
        "REGISTER_TITLE": "Create a new account",
        "REGISTER_BUTTON": "Create account",
        "HAVE_ACCOUNT": "Already have an account?",
        # Business page
        "BUSINESS_PAGE_TITLE": "Business details",
        "BUSINESS_SETUP_TITLE": "Set up your business",
        "BUSINESS_EDIT_TITLE": "Edit your business",
        "FIELD_BUSINESS_NAME": "Business name",
        "FIELD_BUSINESS_TYPE": "Business type",
        "SAVE": "Save",
        # Register messages
        "REGISTER_MISSING_FIELDS": "Please fill in all fields.",
        "EMAIL_INVALID": "The email format is not valid. Example: name@example.com",
        "PASSWORD_WEAK": ("The password must be at least 8 characters, with an uppercase letter, "
                          "a lowercase letter, a number and a special character like ! or @."),
        "EMAIL_TAKEN": "This email is already registered.",
        "REGISTER_SUCCESS": "Account created. Please log in.",
        # Login / logout messages
        "LOGIN_SUCCESS": "Logged in successfully.",
        "LOGIN_FAILED": "Wrong email or password.",
        "LOGIN_REQUIRED": "Please log in first.",
        "LOGOUT_SUCCESS": "You have been logged out.",
        # Business messages
        "BUSINESS_SETUP_FIRST": "Please set up your business first.",
        "BUSINESS_NAME_REQUIRED": "Business name is required.",
        "BUSINESS_SAVED": "Business details saved.",
    },
}

# Business types: the key is saved in the database, the text is shown.
BUSINESS_TYPES = {
    "ar": {
        "retail": "متجر تجزئة",
        "home": "مشروع منزلي",
        "food": "مقهى / مطعم",
        "online": "متجر إلكتروني",
        "services": "مشروع خدمات",
        "other": "أخرى",
    },
    "en": {
        "retail": "Retail shop",
        "home": "Home-based business",
        "food": "Café / Restaurant",
        "online": "Online store",
        "services": "Service business",
        "other": "Other",
    },
}

# The 9 categories every new business starts with: (key, type).
# The key is saved in categories.category_key, so the name can be shown
# in either language. Type is saved as 'income' or 'expense'.
DEFAULT_CATEGORIES = [
    ("rent", "expense"),
    ("salaries", "expense"),
    ("utilities", "expense"),
    ("supplies", "expense"),
    ("marketing", "expense"),
    ("other_expenses", "expense"),
    ("sales", "income"),
    ("services", "income"),
    ("other_income", "income"),
]

CATEGORY_NAMES = {
    "ar": {
        "rent": "الإيجار",
        "salaries": "الرواتب",
        "utilities": "الكهرباء والماء",
        "supplies": "المستلزمات",
        "marketing": "التسويق",
        "other_expenses": "مصروفات أخرى",
        "sales": "المبيعات",
        "services": "الخدمات",
        "other_income": "دخل آخر",
    },
    "en": {
        "rent": "Rent",
        "salaries": "Salaries",
        "utilities": "Utilities",
        "supplies": "Supplies",
        "marketing": "Marketing",
        "other_expenses": "Other expenses",
        "sales": "Sales",
        "services": "Services",
        "other_income": "Other income",
    },
}


def current_language():
    """The language the user chose, or Arabic if none (or outside a request)."""
    if has_request_context():
        language = session.get("language")
        if language in LANGUAGES:
            return language
    return DEFAULT_LANGUAGE


def t(key, language=None, **values):
    """Text for `key` in the current language, e.g. t("NAV_GREETING", name="Lujain")."""
    text = TEXT[language or current_language()][key]
    return text.format(**values) if values else text


def business_types(language=None):
    """{key: shown text} for the business type dropdown."""
    return BUSINESS_TYPES[language or current_language()]


def category_name(category, language=None):
    """Name to show for a category row: translated for the 9 defaults,
    exactly as typed for categories the user created."""
    key = category["category_key"]
    if key:
        return CATEGORY_NAMES[language or current_language()][key]
    return category["category_name"]
