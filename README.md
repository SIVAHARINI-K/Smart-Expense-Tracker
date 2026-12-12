# Smart Expense Tracker (Django)

A lightweight personal expense tracker with user authentication, smart
keyword-based category prediction, date-wise filtering, Chart.js
visualizations, and CSV/PDF export — built with Django 4.2+, SQLite, and
Bootstrap-free custom CSS (a ledger/receipt themed design).

## Features
- Signup / login / logout with per-user data isolation (Django's built-in auth)
- Add / edit / delete expenses (edit form is pre-filled)
- Smart category auto-detection from the description (editable — leave the
  category dropdown on "Auto-detect" to use it, or pick one manually)
- Filter expenses by Today / This Week / This Month / All time
- Dashboard with a category-wise doughnut chart and a 6-month trend chart
  (Chart.js)
- Export the currently filtered expenses to CSV or PDF

## 1. Setup

```bash
# 1. Unzip and enter the project
cd smart_expense_tracker

# 2. Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Apply database migrations
python manage.py migrate

# 5. (Optional) create an admin account
python manage.py createsuperuser

# 6. Run the development server
python manage.py runserver
```

Open **http://127.0.0.1:8000/** in your browser, click **Sign up**, create
an account, and start logging expenses.

## 2. Project layout

```
smart_expense_tracker/
├── manage.py
├── requirements.txt
├── expense_tracker/        # Django project settings/urls
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
└── tracker/                 # The app
    ├── models.py            # Expense model
    ├── forms.py              # ExpenseForm, SignUpForm
    ├── views.py              # dashboard, CRUD, CSV/PDF export
    ├── urls.py
    ├── admin.py
    ├── utils.py              # keyword -> category prediction engine
    ├── migrations/
    ├── templatetags/
    │   └── tracker_extras.py # {{ category|category_color }} filter
    ├── templates/
    │   ├── base.html
    │   ├── registration/{login,signup}.html
    │   └── tracker/{dashboard,expense_form,expense_confirm_delete}.html
    └── static/tracker/css/style.css
```

## 3. How category prediction works

`tracker/utils.py` holds a dictionary mapping keywords (e.g. `uber`,
`pizza`, `netflix`) to categories (Travel, Food, Entertainment, ...).
When you save an expense with the category left on **"Auto-detect from
description"**, `predict_category()` scans the description for a keyword
match and assigns the category automatically; otherwise it falls back to
**Other**. You can always override the category manually in the dropdown.
To extend it, just add more keywords/categories to `CATEGORY_KEYWORDS` in
`utils.py` (and to `CATEGORY_COLORS` if you want a distinct chart colour).

## 4. Troubleshooting

- **`ModuleNotFoundError: No module named 'django'`** — activate your
  virtualenv and re-run `pip install -r requirements.txt`.
- **PDF export errors** — make sure `reportlab` installed correctly
  (`pip install reportlab`).
- **Static files (CSS) not loading** — make sure `DEBUG = True` in
  `expense_tracker/settings.py` for local development (already set), or run
  `python manage.py collectstatic` before deploying with `DEBUG = False`.
