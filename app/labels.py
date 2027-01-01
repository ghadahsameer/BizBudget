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
        "NAV_ACCOUNT": "حسابي",
        "FIELD_NEW_PASSWORD": "كلمة مرور جديدة (اتركها فارغة للإبقاء على الحالية)",
        "FIELD_CURRENT_PASSWORD": "كلمة المرور الحالية",
        "CURRENT_PASSWORD_WRONG": "كلمة المرور الحالية غير صحيحة.",
        "ACCOUNT_SAVED": "تم حفظ بيانات الحساب.",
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
        # Transactions page
        "NAV_TRANSACTIONS": "المعاملات",
        "TXN_PAGE_TITLE": "المعاملات",
        "TXN_ADD": "إضافة معاملة",
        "TXN_ADD_TITLE": "إضافة معاملة جديدة",
        "TXN_EDIT_TITLE": "تعديل المعاملة",
        "FIELD_TYPE": "النوع",
        "TYPE_INCOME": "دخل",
        "TYPE_EXPENSE": "مصروف",
        "FIELD_CATEGORY": "التصنيف",
        "FIELD_AMOUNT": "المبلغ (دينار أردني)",
        "AMOUNT_HINT": "مثال: 12.500 — حتى 3 خانات بعد الفاصلة",
        "FIELD_DATE": "التاريخ",
        "FIELD_DESCRIPTION": "الوصف (اختياري)",
        "MONTH": "الشهر",
        "SHOW": "عرض",
        "TOTAL_INCOME": "إجمالي الدخل",
        "TOTAL_EXPENSE": "إجمالي المصروفات",
        "NET": "الصافي",
        "CURRENCY": "د.أ",
        "TXN_NONE": "لا توجد معاملات في هذا الشهر.",
        "ACTIONS": "إجراءات",
        "EDIT": "تعديل",
        "DELETE": "حذف",
        "DELETE_CONFIRM": "هل أنت متأكد من حذف هذه المعاملة؟",
        "CANCEL": "إلغاء",
        # Transaction messages
        "TXN_SAVED": "تم حفظ المعاملة.",
        "TXN_DELETED": "تم حذف المعاملة.",
        "TXN_TYPE_REQUIRED": "يرجى اختيار نوع المعاملة (دخل أو مصروف).",
        "TXN_CATEGORY_INVALID": "يرجى اختيار تصنيف يطابق نوع المعاملة.",
        "TXN_AMOUNT_INVALID": "المبلغ غير صحيح. أدخل رقماً أكبر من صفر بثلاث خانات عشرية كحد أقصى.",
        "TXN_DATE_INVALID": "يرجى إدخال تاريخ صحيح.",
        "TXN_DESCRIPTION_TOO_LONG": "الوصف طويل جداً (200 حرف كحد أقصى).",
        # Budgets page
        "NAV_BUDGETS": "الميزانيات",
        "BUDGET_PAGE_TITLE": "الميزانيات",
        "BUDGET_ADD": "إضافة ميزانية",
        "BUDGET_ADD_TITLE": "إضافة ميزانية جديدة",
        "BUDGET_EDIT_TITLE": "تعديل الميزانية",
        "BUDGET_OVERALL": "الميزانية العامة (كل المصروفات)",
        "BUDGET_FOR": "الميزانية لـ",
        "FIELD_PLANNED": "المبلغ المخطط (دينار أردني)",
        "PLANNED": "المخطط",
        "SPENT": "المصروف",
        "REMAINING": "المتبقي",
        "USED": "المستخدم",
        "BUDGET_NONE": "لا توجد ميزانيات لهذا الشهر.",
        "BUDGET_HINT": "التنبيهات تظهر عند 75٪ و90٪ و100٪ من الميزانية.",
        "STATUS_OK": "ضمن الميزانية",
        "STATUS_WARNING": "اقتربت من الحد",
        "STATUS_CRITICAL": "قريبة جداً من الحد",
        "STATUS_EXCEEDED": "تجاوزت الميزانية",
        "DELETE_BUDGET_CONFIRM": "هل أنت متأكد من حذف هذه الميزانية؟",
        # Budget messages
        "BUDGET_SAVED": "تم حفظ الميزانية.",
        "BUDGET_DELETED": "تم حذف الميزانية.",
        "BUDGET_DUPLICATE": "توجد ميزانية لهذا التصنيف في هذا الشهر. يمكنك تعديلها بدلاً من ذلك.",
        "BUDGET_CATEGORY_INVALID": "يرجى اختيار تصنيف مصروفات صحيح.",
        "BUDGET_MONTH_INVALID": "يرجى اختيار شهر صحيح.",
        # Alerts (name = budget name, month = YYYY-MM, pct = 75 / 90)
        "ALERT_REACHED": "تنبيه: وصلت «{name}» لشهر {month} إلى {pct}٪ من الميزانية.",
        "ALERT_EXCEEDED": "تنبيه: تجاوزت «{name}» لشهر {month} الميزانية (100٪).",
        # Dashboard
        "NAV_DASHBOARD": "لوحة التحكم",
        "DASHBOARD_TITLE": "لوحة التحكم",
        "PROFIT": "صافي الربح",
        "BUDGETS_THIS_MONTH": "ميزانيات الشهر",
        "LATEST_ALERTS": "آخر التنبيهات",
        "NO_ALERTS": "لا توجد تنبيهات جديدة.",
        "CHART_TREND": "الدخل والمصروفات (آخر 6 أشهر)",
        "CHART_BY_CATEGORY": "المصروفات حسب التصنيف",
        "NO_DATA": "لا توجد بيانات لهذا الشهر.",
        "FORECAST_TITLE": "التوقع لهذا الشهر",
        "FORECAST_INCOME": "الدخل المتوقع",
        "FORECAST_EXPENSE": "المصروفات المتوقعة",
        "FORECAST_RANGE": "غالباً بين {low} و{high} د.أ",
        "FORECAST_BASED_ON": "الطريقة: {method} — عدد الأشهر: {months}",
        "FORECAST_NOT_ENOUGH": "يلزم 3 أشهر من البيانات على الأقل قبل هذا الشهر.",
        "METHOD_MOVING_AVERAGE": "متوسط آخر 3 أشهر",
        "METHOD_LINEAR_TREND": "الاتجاه الخطي",
        "ACTUAL_SO_FAR": "الفعلي حتى الآن",
        # Categories page
        "NAV_CATEGORIES": "التصنيفات",
        "CATEGORIES_TITLE": "التصنيفات",
        "CATEGORY_ADD": "إضافة تصنيف",
        "CATEGORY_RENAME_TITLE": "إعادة تسمية التصنيف",
        "FIELD_CATEGORY_NAME": "اسم التصنيف",
        "CATEGORY_DEFAULT": "افتراضي",
        "RENAME": "إعادة تسمية",
        "CATEGORY_HINT": "التصنيفات التي تضيفها تظهر كما كتبتها في اللغتين.",
        "CATEGORY_RENAME_DEFAULT_HINT": "بعد إعادة التسمية سيظهر الاسم كما كتبته في اللغتين.",
        # Category messages
        "CATEGORY_SAVED": "تم حفظ التصنيف.",
        "CATEGORY_NAME_REQUIRED": "اسم التصنيف مطلوب.",
        "CATEGORY_NAME_TOO_LONG": "اسم التصنيف طويل جداً (50 حرفاً كحد أقصى).",
        "CATEGORY_NAME_TAKEN": "يوجد تصنيف بهذا الاسم مسبقاً.",
        # Notifications page
        "NAV_NOTIFICATIONS": "التنبيهات",
        "NOTIFICATIONS_TITLE": "التنبيهات",
        "NOTIFICATIONS_NONE": "لا توجد تنبيهات.",
        "MARK_READ": "تمت القراءة",
        "MARK_ALL_READ": "تحديد الكل كمقروء",
        "READ": "مقروء",
        "NOTIFICATIONS_ALL_READ": "تم تحديد جميع التنبيهات كمقروءة.",
        # Reports page
        "NAV_REPORTS": "التقارير",
        "REPORTS_TITLE": "التقارير",
        "REPORT_BY_CATEGORY": "المجاميع حسب التصنيف",
        "REPORT_INCOME_VS_EXPENSES": "الدخل مقابل المصروفات (آخر 12 شهراً)",
        "REPORT_HINT": "المبالغ بالدينار الأردني. اضغط على شهر لعرض تفاصيله.",
        "AMOUNT_JOD": "المبلغ (د.أ)",
        "SHARE": "النسبة",
        "TOTAL": "المجموع",
        # KPIs, yearly report, download
        "KPI_MARGIN": "هامش صافي الربح",
        "KPI_EXPENSE_RATIO": "نسبة المصروفات من الدخل",
        "KPI_ADHERENCE": "الالتزام بالميزانية",
        "KPI_VARIANCE": "الانحراف عن الميزانية (د.أ)",
        "NOT_AVAILABLE": "غير متاح",
        "ALERT_FORECAST_RISK": "تنبيه: المصروفات المتوقعة لشهر {month} أعلى من الميزانية المخططة.",
        "REPORT_MONTHLY": "التقرير الشهري",
        "REPORT_YEARLY": "التقرير السنوي",
        "YEAR": "السنة",
        "DOWNLOAD_CSV": "تنزيل CSV",
        "PRINT": "طباعة",
        "BUDGET_VS_ACTUAL": "الميزانية مقابل الفعلي",
        "BUDGET_ITEM": "الميزانية",
        "VARIANCE": "الانحراف (د.أ)",
        "VARIANCE_PCT": "الانحراف %",
        "PERFORMANCE": "الأداء المالي",
        "FORECAST_FOR": "التوقع لشهر {month}",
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
        "NAV_ACCOUNT": "My account",
        "FIELD_NEW_PASSWORD": "New password (leave empty to keep the current one)",
        "FIELD_CURRENT_PASSWORD": "Current password",
        "CURRENT_PASSWORD_WRONG": "The current password is wrong.",
        "ACCOUNT_SAVED": "Account details saved.",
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
        # Transactions page
        "NAV_TRANSACTIONS": "Transactions",
        "TXN_PAGE_TITLE": "Transactions",
        "TXN_ADD": "Add transaction",
        "TXN_ADD_TITLE": "Add a new transaction",
        "TXN_EDIT_TITLE": "Edit transaction",
        "FIELD_TYPE": "Type",
        "TYPE_INCOME": "Income",
        "TYPE_EXPENSE": "Expense",
        "FIELD_CATEGORY": "Category",
        "FIELD_AMOUNT": "Amount (JOD)",
        "AMOUNT_HINT": "Example: 12.500 — up to 3 decimals",
        "FIELD_DATE": "Date",
        "FIELD_DESCRIPTION": "Description (optional)",
        "MONTH": "Month",
        "SHOW": "Show",
        "TOTAL_INCOME": "Total income",
        "TOTAL_EXPENSE": "Total expenses",
        "NET": "Net",
        "CURRENCY": "JOD",
        "TXN_NONE": "No transactions this month.",
        "ACTIONS": "Actions",
        "EDIT": "Edit",
        "DELETE": "Delete",
        "DELETE_CONFIRM": "Are you sure you want to delete this transaction?",
        "CANCEL": "Cancel",
        # Transaction messages
        "TXN_SAVED": "Transaction saved.",
        "TXN_DELETED": "Transaction deleted.",
        "TXN_TYPE_REQUIRED": "Please choose a type (income or expense).",
        "TXN_CATEGORY_INVALID": "Please choose a category that matches the type.",
        "TXN_AMOUNT_INVALID": "Invalid amount. Enter a number above zero with at most 3 decimals.",
        "TXN_DATE_INVALID": "Please enter a valid date.",
        "TXN_DESCRIPTION_TOO_LONG": "The description is too long (200 characters max).",
        # Budgets page
        "NAV_BUDGETS": "Budgets",
        "BUDGET_PAGE_TITLE": "Budgets",
        "BUDGET_ADD": "Add budget",
        "BUDGET_ADD_TITLE": "Add a new budget",
        "BUDGET_EDIT_TITLE": "Edit budget",
        "BUDGET_OVERALL": "Overall budget (all expenses)",
        "BUDGET_FOR": "Budget for",
        "FIELD_PLANNED": "Planned amount (JOD)",
        "PLANNED": "Planned",
        "SPENT": "Spent",
        "REMAINING": "Remaining",
        "USED": "Used",
        "BUDGET_NONE": "No budgets for this month.",
        "BUDGET_HINT": "Alerts appear at 75%, 90% and 100% of the budget.",
        "STATUS_OK": "On track",
        "STATUS_WARNING": "Getting close",
        "STATUS_CRITICAL": "Almost at the limit",
        "STATUS_EXCEEDED": "Over budget",
        "DELETE_BUDGET_CONFIRM": "Are you sure you want to delete this budget?",
        # Budget messages
        "BUDGET_SAVED": "Budget saved.",
        "BUDGET_DELETED": "Budget deleted.",
        "BUDGET_DUPLICATE": "There is already a budget for this category this month. You can edit it instead.",
        "BUDGET_CATEGORY_INVALID": "Please choose a valid expense category.",
        "BUDGET_MONTH_INVALID": "Please choose a valid month.",
        # Alerts (name = budget name, month = YYYY-MM, pct = 75 / 90)
        "ALERT_REACHED": "Alert: “{name}” for {month} has reached {pct}% of the budget.",
        "ALERT_EXCEEDED": "Alert: “{name}” for {month} is over budget (100%).",
        # Dashboard
        "NAV_DASHBOARD": "Dashboard",
        "DASHBOARD_TITLE": "Dashboard",
        "PROFIT": "Net profit",
        "BUDGETS_THIS_MONTH": "This month's budgets",
        "LATEST_ALERTS": "Latest alerts",
        "NO_ALERTS": "No new alerts.",
        "CHART_TREND": "Income and expenses (last 6 months)",
        "CHART_BY_CATEGORY": "Expenses by category",
        "NO_DATA": "No data for this month.",
        "FORECAST_TITLE": "Forecast for this month",
        "FORECAST_INCOME": "Expected income",
        "FORECAST_EXPENSE": "Expected expenses",
        "FORECAST_RANGE": "Most likely between {low} and {high} JOD",
        "FORECAST_BASED_ON": "Method: {method} — based on {months} months",
        "FORECAST_NOT_ENOUGH": "Needs at least 3 months of data before this month.",
        "METHOD_MOVING_AVERAGE": "3-month average",
        "METHOD_LINEAR_TREND": "Linear trend",
        "ACTUAL_SO_FAR": "Actual so far",
        # Categories page
        "NAV_CATEGORIES": "Categories",
        "CATEGORIES_TITLE": "Categories",
        "CATEGORY_ADD": "Add category",
        "CATEGORY_RENAME_TITLE": "Rename category",
        "FIELD_CATEGORY_NAME": "Category name",
        "CATEGORY_DEFAULT": "default",
        "RENAME": "Rename",
        "CATEGORY_HINT": "Categories you add are shown exactly as you type them, in both languages.",
        "CATEGORY_RENAME_DEFAULT_HINT": "After renaming, the name is shown exactly as you type it, in both languages.",
        # Category messages
        "CATEGORY_SAVED": "Category saved.",
        "CATEGORY_NAME_REQUIRED": "Category name is required.",
        "CATEGORY_NAME_TOO_LONG": "The category name is too long (50 characters max).",
        "CATEGORY_NAME_TAKEN": "A category with this name already exists.",
        # Notifications page
        "NAV_NOTIFICATIONS": "Alerts",
        "NOTIFICATIONS_TITLE": "Alerts",
        "NOTIFICATIONS_NONE": "No alerts.",
        "MARK_READ": "Mark as read",
        "MARK_ALL_READ": "Mark all as read",
        "READ": "read",
        "NOTIFICATIONS_ALL_READ": "All alerts marked as read.",
        # Reports page
        "NAV_REPORTS": "Reports",
        "REPORTS_TITLE": "Reports",
        "REPORT_BY_CATEGORY": "Totals by category",
        "REPORT_INCOME_VS_EXPENSES": "Income vs expenses (last 12 months)",
        "REPORT_HINT": "Amounts in JOD. Click a month to see its details.",
        "AMOUNT_JOD": "Amount (JOD)",
        "SHARE": "Share",
        "TOTAL": "Total",
        # KPIs, yearly report, download
        "KPI_MARGIN": "Net profit margin",
        "KPI_EXPENSE_RATIO": "Expense ratio",
        "KPI_ADHERENCE": "Budget adherence rate",
        "KPI_VARIANCE": "Budget variance (JOD)",
        "NOT_AVAILABLE": "Not available",
        "ALERT_FORECAST_RISK": "Alert: forecast expenses for {month} are above the planned budget.",
        "REPORT_MONTHLY": "Monthly report",
        "REPORT_YEARLY": "Yearly report",
        "YEAR": "Year",
        "DOWNLOAD_CSV": "Download CSV",
        "PRINT": "Print",
        "BUDGET_VS_ACTUAL": "Budget vs actual",
        "BUDGET_ITEM": "Budget",
        "VARIANCE": "Variance (JOD)",
        "VARIANCE_PCT": "Variance %",
        "PERFORMANCE": "Financial performance",
        "FORECAST_FOR": "Forecast for {month}",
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


def budget_name(budget, language=None):
    """Name to show for a budget row: the overall label, or its category's name."""
    if budget["category_id"] is None:
        return t("BUDGET_OVERALL", language)
    return category_name(budget, language)


def alert_text(budget, level, language=None):
    """Alert sentence for a budget row and a level ('warning', 'critical',
    'exceeded'). The row needs: category_id, category_key, category_name,
    budget_month, warning_pct, critical_pct.

    Notifications page (Mira): join notifications -> budgets -> categories,
    then show alert_text(row, row["notif_type"]) so it follows the language.
    """
    month = budget["budget_month"]
    if level == "forecast_risk":
        return t("ALERT_FORECAST_RISK", language, month=month)
    name = budget_name(budget, language)
    if level == "exceeded":
        return t("ALERT_EXCEEDED", language, name=name, month=month)
    pct = budget["warning_pct"] if level == "warning" else budget["critical_pct"]
    return t("ALERT_REACHED", language, name=name, month=month, pct=pct)
