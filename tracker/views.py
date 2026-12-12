import csv
import json
from datetime import date, timedelta

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone

from .forms import ExpenseForm, SignUpForm
from .models import Expense
from .utils import predict_category, CATEGORY_COLORS


def signup_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome, {user.username}! Your account is ready.')
            return redirect('dashboard')
    else:
        form = SignUpForm()
    return render(request, 'registration/signup.html', {'form': form})


def _filtered_queryset(user, period):
    """Return the user's expenses queryset filtered by the requested period."""
    qs = Expense.objects.filter(user=user)
    today = timezone.localdate()

    if period == 'today':
        qs = qs.filter(date=today)
    elif period == 'week':
        start_of_week = today - timedelta(days=today.weekday())
        qs = qs.filter(date__gte=start_of_week, date__lte=today)
    elif period == 'month':
        qs = qs.filter(date__year=today.year, date__month=today.month)
    # 'all' (or anything else) => no extra filtering
    return qs


@login_required
def dashboard(request):
    period = request.GET.get('period', 'all')
    if period not in ('today', 'week', 'month', 'all'):
        period = 'all'

    expenses = _filtered_queryset(request.user, period)
    total = expenses.aggregate(total=Sum('amount'))['total'] or 0

    # Category-wise breakdown (for the pie/doughnut chart)
    category_totals = (
        expenses.values('category')
        .annotate(total=Sum('amount'))
        .order_by('-total')
    )
    chart_labels = [row['category'] for row in category_totals]
    chart_values = [float(row['total']) for row in category_totals]
    chart_colors = [CATEGORY_COLORS.get(label, '#6B6B6B') for label in chart_labels]

    # Last 6 months trend (always computed across ALL of the user's
    # expenses, independent of the period filter, so the trend chart
    # keeps its shape regardless of which filter tab is active).
    today = timezone.localdate()
    month_labels = []
    month_values = []
    for i in range(5, -1, -1):
        # Walk back i months from the current month.
        year = today.year
        month = today.month - i
        while month <= 0:
            month += 12
            year -= 1
        month_total = (
            Expense.objects.filter(user=request.user, date__year=year, date__month=month)
            .aggregate(total=Sum('amount'))['total'] or 0
        )
        month_labels.append(date(year, month, 1).strftime('%b %Y'))
        month_values.append(float(month_total))

    context = {
        'expenses': expenses,
        'total': total,
        'count': expenses.count(),
        'period': period,
        'chart_labels_list': chart_labels,
        'chart_labels': json.dumps(chart_labels),
        'chart_values': json.dumps(chart_values),
        'chart_colors': json.dumps(chart_colors),
        'month_labels': json.dumps(month_labels),
        'month_values': json.dumps(month_values),
        'has_expenses': expenses.exists(),
    }
    return render(request, 'tracker/dashboard.html', context)


@login_required
def add_expense(request):
    if request.method == 'POST':
        form = ExpenseForm(request.POST)
        if form.is_valid():
            expense = form.save(commit=False)
            expense.user = request.user
            if not form.cleaned_data.get('category'):
                expense.category = predict_category(expense.description)
            expense.save()
            messages.success(
                request,
                f'"{expense.description}" logged under {expense.category}.'
            )
            return redirect('dashboard')
    else:
        form = ExpenseForm(initial={'date': timezone.localdate()})
    return render(request, 'tracker/expense_form.html', {
        'form': form,
        'title': 'Add Expense',
        'submit_label': 'Save entry',
    })


@login_required
def edit_expense(request, pk):
    expense = get_object_or_404(Expense, pk=pk, user=request.user)
    if request.method == 'POST':
        form = ExpenseForm(request.POST, instance=expense)
        if form.is_valid():
            updated = form.save(commit=False)
            if not form.cleaned_data.get('category'):
                updated.category = predict_category(updated.description)
            updated.save()
            messages.success(request, f'"{updated.description}" updated.')
            return redirect('dashboard')
    else:
        # Pre-fill the form with the existing data, per the spec.
        form = ExpenseForm(instance=expense, initial={'category': expense.category})
    return render(request, 'tracker/expense_form.html', {
        'form': form,
        'title': 'Edit Expense',
        'submit_label': 'Update entry',
        'expense': expense,
    })


@login_required
def delete_expense(request, pk):
    expense = get_object_or_404(Expense, pk=pk, user=request.user)
    if request.method == 'POST':
        description = expense.description
        expense.delete()
        messages.success(request, f'"{description}" was deleted.')
        return redirect('dashboard')
    return render(request, 'tracker/expense_confirm_delete.html', {'expense': expense})


@login_required
def download_csv(request):
    period = request.GET.get('period', 'all')
    expenses = _filtered_queryset(request.user, period)

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="expense_report.csv"'

    writer = csv.writer(response)
    writer.writerow(['Date', 'Description', 'Category', 'Amount', 'Notes'])
    for e in expenses:
        writer.writerow([e.date, e.description, e.category, e.amount, e.notes])
    total = expenses.aggregate(total=Sum('amount'))['total'] or 0
    writer.writerow([])
    writer.writerow(['', '', 'TOTAL', total, ''])
    return response


@login_required
def download_pdf(request):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet

    period = request.GET.get('period', 'all')
    expenses = _filtered_queryset(request.user, period)
    total = expenses.aggregate(total=Sum('amount'))['total'] or 0

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="expense_report.pdf"'

    doc = SimpleDocTemplate(response, pagesize=A4, topMargin=20 * mm, bottomMargin=20 * mm)
    styles = getSampleStyleSheet()
    elements = [
        Paragraph(f'Expense Report — {request.user.username}', styles['Title']),
        Paragraph(f'Period: {period.capitalize()}', styles['Normal']),
        Spacer(1, 10),
    ]

    data = [['Date', 'Description', 'Category', 'Amount (₹)']]
    for e in expenses:
        data.append([str(e.date), e.description, e.category, f'{e.amount:.2f}'])
    data.append(['', '', 'Total', f'{total:.2f}'])

    table = Table(data, colWidths=[70, 190, 110, 90])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1B4332')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ('LINEBELOW', (0, 0), (-1, 0), 0.75, colors.HexColor('#1B4332')),
        ('LINEABOVE', (0, -1), (-1, -1), 0.75, colors.HexColor('#1B4332')),
        ('ALIGN', (3, 0), (3, -1), 'RIGHT'),
        ('ROWBACKGROUNDS', (0, 1), (-1, -2), [colors.white, colors.HexColor('#F2F4EF')]),
        ('GRID', (0, 0), (-1, -1), 0.25, colors.HexColor('#CFCABF')),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]))
    elements.append(table)
    doc.build(elements)
    return response
