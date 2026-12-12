"""
Smart category-prediction helper.

A lightweight, dependency-free keyword-matching engine that guesses an
expense's category from its description. It is intentionally simple so it
can later be swapped out for a real NLP / ML classifier without touching
any other part of the app -- just replace predict_category().
"""

# Keyword -> category map. Keys are lower-cased substrings that are
# searched for inside the expense description.
CATEGORY_KEYWORDS = {
    'Food': [
        'pizza', 'burger', 'restaurant', 'lunch', 'dinner', 'breakfast',
        'cafe', 'coffee', 'swiggy', 'zomato', 'snack', 'food', 'dominos',
        'kfc', 'mcdonald', 'starbucks', 'bakery', 'tea',
    ],
    'Travel': [
        'uber', 'ola', 'taxi', 'cab', 'flight', 'airline', 'train',
        'railway', 'bus', 'fuel', 'petrol', 'diesel', 'metro', 'travel',
        'toll', 'parking', 'rapido',
    ],
    'Shopping': [
        'amazon', 'flipkart', 'myntra', 'mall', 'shopping', 'clothes',
        'shoes', 'ajio', 'store', 'purchase',
    ],
    'Bills & Utilities': [
        'electricity', 'water bill', 'recharge', 'wifi', 'internet',
        'phone bill', 'rent', 'insurance', 'emi', 'broadband', 'gas bill',
    ],
    'Entertainment': [
        'movie', 'netflix', 'spotify', 'prime video', 'hotstar',
        'concert', 'game', 'pvr', 'inox', 'bookmyshow', 'youtube premium',
    ],
    'Health': [
        'medicine', 'doctor', 'hospital', 'pharmacy', 'gym', 'medical',
        'clinic', 'dentist', 'apollo', 'health',
    ],
    'Groceries': [
        'grocery', 'groceries', 'supermarket', 'vegetables', 'milk',
        'bigbasket', 'dmart', 'blinkit', 'zepto', 'kirana',
    ],
    'Education': [
        'book', 'course', 'tuition', 'fees', 'udemy', 'coursera',
        'college', 'school', 'exam', 'stationery',
    ],
}

DEFAULT_CATEGORY = 'Other'

# Colour used for each category's chart segment / badge (kept in one place
# so the Python side and the Chart.js side always agree).
CATEGORY_COLORS = {
    'Food': '#C9A227',
    'Travel': '#52796F',
    'Shopping': '#B3541E',
    'Bills & Utilities': '#3A5A78',
    'Entertainment': '#7A4CA0',
    'Health': '#1B7A5A',
    'Groceries': '#8C9E4A',
    'Education': '#2E5F5A',
    'Other': '#6B6B6B',
}


def predict_category(description: str) -> str:
    """Guess a category for the given expense description.

    Looks for known keywords (case-insensitive, substring match) inside
    the description and returns the first matching category. Falls back
    to DEFAULT_CATEGORY when nothing matches.
    """
    if not description:
        return DEFAULT_CATEGORY

    text = description.lower()
    for category, keywords in CATEGORY_KEYWORDS.items():
        for keyword in keywords:
            if keyword in text:
                return category
    return DEFAULT_CATEGORY


def category_choices():
    """Return Django-style (value, label) choices for the category field."""
    categories = list(CATEGORY_KEYWORDS.keys()) + [DEFAULT_CATEGORY]
    return [(c, c) for c in categories]
