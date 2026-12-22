
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS businesses (
    business_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL UNIQUE,  -- one business per user
    business_name TEXT NOT NULL,
    business_type TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);

CREATE TABLE IF NOT EXISTS categories (
    category_id INTEGER PRIMARY KEY AUTOINCREMENT,
    business_id INTEGER NOT NULL,
    category_name TEXT NOT NULL,
    -- Key of a default category (e.g. 'rent') so its name can be shown in
    -- Arabic or English. NULL for categories the user creates.
    category_key TEXT,
    category_type TEXT NOT NULL CHECK (category_type IN ('income', 'expense')),
    FOREIGN KEY (business_id) REFERENCES businesses(business_id)
);

CREATE TABLE IF NOT EXISTS transactions (
    transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
    business_id INTEGER NOT NULL,
    category_id INTEGER NOT NULL,
    txn_type TEXT NOT NULL CHECK (txn_type IN ('income', 'expense')),
    amount_fils INTEGER NOT NULL CHECK (amount_fils > 0),
    txn_date DATE NOT NULL,
    description TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (business_id) REFERENCES businesses(business_id),
    FOREIGN KEY (category_id) REFERENCES categories(category_id)
);

CREATE TABLE IF NOT EXISTS budgets (
    budget_id INTEGER PRIMARY KEY AUTOINCREMENT,
    business_id INTEGER NOT NULL,
    category_id INTEGER,
    budget_month TEXT NOT NULL,
    planned_amount_fils INTEGER NOT NULL,
    warning_pct INTEGER DEFAULT 75 CHECK (warning_pct BETWEEN 1 AND 100),
    critical_pct INTEGER DEFAULT 90 CHECK (critical_pct BETWEEN 1 AND 100),
    CHECK (warning_pct < critical_pct),
    FOREIGN KEY (business_id) REFERENCES businesses(business_id),
    FOREIGN KEY (category_id) REFERENCES categories(category_id)
);

CREATE TABLE IF NOT EXISTS notifications (
    notification_id INTEGER PRIMARY KEY AUTOINCREMENT,
    business_id INTEGER NOT NULL,
    budget_id INTEGER,
    notif_type TEXT NOT NULL,
    message TEXT NOT NULL,
    is_read BOOLEAN DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (business_id) REFERENCES businesses(business_id),
    FOREIGN KEY (budget_id) REFERENCES budgets(budget_id)
);

CREATE TABLE IF NOT EXISTS forecasts (
    forecast_id INTEGER PRIMARY KEY AUTOINCREMENT,
    business_id INTEGER NOT NULL,
    target_month TEXT NOT NULL,
    kind TEXT NOT NULL,
    method TEXT NOT NULL,
    predicted_fils INTEGER NOT NULL,
    lower_fils INTEGER,
    upper_fils INTEGER,
    FOREIGN KEY (business_id) REFERENCES businesses(business_id)
);

-- No duplicate budget for the same business, category and month.
-- IFNULL turns the overall budget (category_id NULL) into 0, because
-- SQLite treats every NULL as different and would allow duplicates.
CREATE UNIQUE INDEX IF NOT EXISTS idx_budgets_unique_month
    ON budgets (business_id, IFNULL(category_id, 0), budget_month);
