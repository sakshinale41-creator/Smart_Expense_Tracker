import csv
import json
import xlwt
from collections import defaultdict
from datetime import datetime

from django.contrib import messages
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.models import User
from django.db.models import Q, Sum
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ExpenseForm, IncomeForm, ProfileUpdateForm, UserUpdateForm
from .models import Expense, Income, Profile, Transaction
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet


# ---------------- DASHBOARD ----------------
@login_required
def dashboard(request):
    total_income = (
            Income.objects.filter(user=request.user).aggregate(Sum('amount'))[
                'amount__sum'
            ]
            or 0
    )
    total_expense = (
            Expense.objects.filter(user=request.user).aggregate(Sum('amount'))[
                'amount__sum'
            ]
            or 0
    )

    remaining_balance = total_income - total_expense
    recent_expenses = Expense.objects.filter(user=request.user).order_by(
        '-expense_date'
    )[:5]

    context = {
        'total_income': total_income,
        'total_expense': total_expense,
        'remaining_balance': remaining_balance,
        'recent_expenses': recent_expenses,
    }
    return render(request, 'users/dashboard.html', context)


# ---------------- INCOME VIEWS ----------------
@login_required
def income_index(request):
    incomes = Income.objects.filter(user=request.user).order_by('-date')
    return render(request, 'users/income_list.html', {'incomes': incomes})


@login_required
def add_income(request):
    next_page = request.GET.get('next') or request.POST.get('next', 'income_index')

    if request.method == 'POST':
        form = IncomeForm(request.POST)
        if form.is_valid():
            income = form.save(commit=False)
            income.user = request.user
            income.save()
            return redirect(next_page)
    else:
        form = IncomeForm()
    return render(
        request, 'users/add-income.html',
        {'form': form, 'edit_mode': False, 'next_page': next_page}
    )


@login_required
def edit_income(request, pk):
    income = get_object_or_404(Income, pk=pk, user=request.user)

    if request.method == 'POST':
        form = IncomeForm(request.POST, instance=income)
        if form.is_valid():
            form.save()
            # एडिट झाल्यावर थेट income_index वर रीडायरेक्ट करा
            return redirect('income_index')
    else:
        form = IncomeForm(instance=income)

    context = {
        'form': form,
        'edit_mode': True,
    }
    # इथे income_form.html ऐवजी add-income.html वापरले आहे
    return render(request, 'users/add-income.html', context)


@login_required
def delete_income(request, pk):
    income = get_object_or_404(Income, pk=pk, user=request.user)
    if request.method == 'POST':
        income.delete()
        return redirect('income_index')
    return render(request, 'users/delete_confirm.html', {'income': income})


@login_required
def view_income(request, pk):
    income = get_object_or_404(Income, pk=pk, user=request.user)
    form = IncomeForm(instance=income)
    return render(
        request,
        'users/add-income.html',
        {'form': form, 'edit_mode': False, 'view_mode': True},
    )


# ---------------- EXPENSE VIEWS ----------------
@login_required
def expense_index(request):
    expenses = Expense.objects.filter(user=request.user).order_by(
        '-expense_date'
    )
    return render(request, 'users/expense_list.html', {'expenses': expenses})


@login_required
def add_expense(request):
    if request.method == 'POST':
        expense_period = request.POST.get('monthly_expense')
        expense_date = request.POST.get('expense_date')
        payment_method = request.POST.get('payment_method')
        description = request.POST.get('description')
        expense_data = request.POST.get('expense_data')

        if expense_data:
            items = json.loads(expense_data)
            for item in items:
                Expense.objects.create(
                    user=request.user,
                    category=item['category'],
                    amount=item['amount'],
                    expense_date=expense_date,
                    payment_method=payment_method,
                    description=description,
                )

            messages.success(request, 'Expenses saved successfully!')
            return redirect('expense_index')

    return render(request, 'users/expense.html')


@login_required
def view_expense(request, pk):
    expense = get_object_or_404(Expense, pk=pk, user=request.user)
    form = ExpenseForm(instance=expense)
    return render(
        request,
        'users/expense.html',
        {'form': form, 'edit_mode': False, 'view_mode': True},
    )


@login_required
def edit_expense(request, pk):
    expense = get_object_or_404(Expense, pk=pk, user=request.user)
    if request.method == 'POST':
        form = ExpenseForm(request.POST, instance=expense)
        if form.is_valid():
            form.save()
            return redirect('expense_index')
    else:
        form = ExpenseForm(instance=expense)
    return render(request, 'users/expense.html', {'form': form, 'edit_mode': True})


@login_required
def delete_expense(request, pk):
    expense = get_object_or_404(Expense, pk=pk, user=request.user)
    expense.delete()
    return redirect('expense_index')


# ---------------- AUTHENTICATION ----------------
def register(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already taken!')
            return render(request, 'users/register.html')

        user = User.objects.create_user(
            username=username, email=email, password=password
        )
        user.save()

        return redirect('login')

    return render(request, 'users/register.html')


# ---------------- API FOR MONTHLY SUMMARY ----------------
@login_required
def get_monthly_summary(request):
    month_str = request.GET.get('month')
    if not month_str:
        return JsonResponse({'error': 'No month selected'}, status=400)

    try:
        year, month = month_str.split('-')
    except ValueError:
        return JsonResponse({'error': 'Invalid month format'}, status=400)

    incomes = Income.objects.filter(
        user=request.user, date__year=year, date__month=month
    )
    expenses = Expense.objects.filter(
        user=request.user, expense_date__year=year, expense_date__month=month
    )

    salary = (
            incomes.filter(income_source__iexact='Salary').aggregate(Sum('amount'))[
                'amount__sum'
            ]
            or 0
    )
    freelance = (
            incomes.filter(income_source__iexact='Freelance').aggregate(Sum('amount'))[
                'amount__sum'
            ]
            or 0
    )
    business = (
            incomes.filter(income_source__iexact='Business').aggregate(Sum('amount'))[
                'amount__sum'
            ]
            or 0
    )
    investment = (
            incomes.filter(income_source__iexact='Investment').aggregate(
                Sum('amount')
            )['amount__sum']
            or 0
    )
    other = (
            incomes.filter(income_source__iexact='Other').aggregate(Sum('amount'))[
                'amount__sum'
            ]
            or 0
    )

    total_income = incomes.aggregate(Sum('amount'))['amount__sum'] or 0
    total_spent = expenses.aggregate(Sum('amount'))['amount__sum'] or 0
    balance = total_income - total_spent

    return JsonResponse({
        'salary': salary,
        'freelance': freelance,
        'business': business,
        'investment': investment,
        'other': other,
        'total_income': total_income,
        'total_spent': total_spent,
        'balance': balance,
    })


# ---------------- PROFILE & SETTINGS VIEWS (UPDATED) ----------------
@login_required
def profile_view(request):
    profile, created = Profile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        # 1. Profile Information Update
        request.user.first_name = request.POST.get('first_name', request.user.first_name)
        request.user.last_name = request.POST.get('last_name', request.user.last_name)
        request.user.email = request.POST.get('email', request.user.email)
        request.user.save()

        profile.middle_name = request.POST.get('middle_name', profile.middle_name)
        profile.gender = request.POST.get('gender', profile.gender)
        profile.mobile_number = request.POST.get('mobile_number', profile.mobile_number)

        # 2. Financial Preferences Update
        profile.default_account = request.POST.get('default_account', profile.default_account)
        profile.monthly_income = request.POST.get('monthly_income', profile.monthly_income)
        profile.monthly_budget = request.POST.get('monthly_budget', profile.monthly_budget)
        profile.salary_date = request.POST.get('salary_date', profile.salary_date)

        # 3. Budget Alerts Update
        profile.expense_limit = request.POST.get('expense_limit', profile.expense_limit)
        profile.budget_alert = request.POST.get('budget_alert') == 'on'
        profile.budget_80_alert = request.POST.get('budget_80_alert') == 'on'
        profile.low_balance_alert = request.POST.get('low_balance_alert') == 'on'

        profile.save()

        messages.success(request, 'Profile updated successfully!')
        return redirect('profile')

    # 4. Transaction History Data & Filters
    transactions = Transaction.objects.filter(user=request.user)

    search_query = request.GET.get('search', '')
    if search_query:
        transactions = transactions.filter(
            Q(category__icontains=search_query) | Q(account__icontains=search_query)
        )

    trans_type = request.GET.get('trans_type')
    if trans_type:
        transactions = transactions.filter(trans_type=trans_type)

    category = request.GET.get('category')
    if category:
        transactions = transactions.filter(category__iexact=category)

    account = request.GET.get('account')
    if account:
        transactions = transactions.filter(account=account)

    sort_by = request.GET.get('sort_by', '-date')
    if sort_by:
        transactions = transactions.order_by(sort_by)

    categories = Transaction.objects.filter(user=request.user).values_list('category', flat=True).distinct()

    context = {
        'profile': profile,
        'transactions': transactions,
        'categories': categories,
    }
    return render(request, 'users/profile.html', context)


# ---------------- TRANSACTION HISTORY PAGE ----------------
@login_required
def history_view(request):
    search_query = request.GET.get('search', '').strip()
    category_filter = request.GET.get('category', '').strip()
    account_filter = request.GET.get('account', '').strip()
    sort_by = request.GET.get('sort', 'date_desc')

    transactions = []

    # 1. Income Queryset & Filters
    if search_query.lower() != 'expense':
        incomes = Income.objects.filter(user=request.user)

        if search_query and search_query.lower() not in ['income', 'expense']:
            incomes = incomes.filter(
                Q(income_source__icontains=search_query) |
                Q(payment_method__icontains=search_query) |
                Q(description__icontains=search_query)
            )

        if category_filter:
            incomes = incomes.filter(income_source__iexact=category_filter)

        if account_filter:
            incomes = incomes.filter(payment_method__iexact=account_filter)

        for inc in incomes:
            transactions.append({
                'id': inc.pk,
                'date': inc.date,
                'type': 'Income',
                'category': inc.income_source,
                'account': inc.payment_method or 'Bank',
                'amount': float(inc.amount),
                'color': '#10b981',
            })

    # 2. Expense Queryset & Filters
    if search_query.lower() != 'income':
        expenses = Expense.objects.filter(user=request.user)

        if search_query and search_query.lower() not in ['income', 'expense']:
            expenses = expenses.filter(
                Q(category__icontains=search_query) |
                Q(payment_method__icontains=search_query) |
                Q(description__icontains=search_query)
            )

        if category_filter:
            expenses = expenses.filter(category__iexact=category_filter)

        if account_filter:
            expenses = expenses.filter(payment_method__iexact=account_filter)

        for exp in expenses:
            transactions.append({
                'id': exp.pk,
                'date': exp.expense_date,
                'type': 'Expense',
                'category': exp.category,
                'account': exp.payment_method or 'Cash',
                'amount': float(exp.amount),
                'color': '#ef4444',
            })

    # Sorting Logic
    if sort_by == 'amount_high':
        transactions.sort(key=lambda x: x['amount'], reverse=True)
    elif sort_by == 'amount_low':
        transactions.sort(key=lambda x: x['amount'])
    elif sort_by == 'date_asc':
        transactions.sort(key=lambda x: x['date'] if x['date'] else '')
    else:
        transactions.sort(key=lambda x: x['date'] if x['date'] else '', reverse=True)

    # Dynamic categories for dropdown (Income + Expense donhi, excluding specific ones)
    income_categories = Income.objects.filter(user=request.user).values_list('income_source', flat=True).distinct()

    excluded_categories = ['Bills', 'Food', 'Grocery', 'Shopping', 'Social']
    expense_categories = Expense.objects.filter(user=request.user).exclude(
        category__in=excluded_categories).values_list('category', flat=True).distinct()

    all_categories = sorted(set(list(income_categories) + list(expense_categories)))

    # Dynamic accounts for dropdown
    income_accounts = Income.objects.filter(user=request.user).values_list('payment_method', flat=True).distinct()
    expense_accounts = Expense.objects.filter(user=request.user).values_list('payment_method', flat=True).distinct()
    all_accounts = sorted(set(filter(None, list(income_accounts) + list(expense_accounts))))

    context = {
        'transactions': transactions,
        'search_query': search_query,
        'category_filter': category_filter,
        'account_filter': account_filter,
        'sort_by': sort_by,
        'all_sources': all_categories,
        'all_accounts': all_accounts,
    }
    return render(request, 'users/history.html', context)


# ---------------- BULK DELETE (Remove icon) ----------------
@login_required
def bulk_delete_transactions(request):
    if request.method == 'POST':
        selected = request.POST.getlist('selected_transactions')
        # each value looks like "Income-3" or "Expense-7"

        income_ids = []
        expense_ids = []

        for item in selected:
            try:
                tx_type, tx_id = item.split('-')
                if tx_type == 'Income':
                    income_ids.append(int(tx_id))
                elif tx_type == 'Expense':
                    expense_ids.append(int(tx_id))
            except (ValueError, IndexError):
                continue

        if income_ids:
            Income.objects.filter(user=request.user, pk__in=income_ids).delete()
        if expense_ids:
            Expense.objects.filter(user=request.user, pk__in=expense_ids).delete()

        deleted_count = len(income_ids) + len(expense_ids)
        if deleted_count:
            messages.success(request, f'{deleted_count} transaction(s) deleted successfully!')
        else:
            messages.warning(request, 'No transactions were selected.')

    return redirect('history')


# ---------------- MONTHLY LIST PAGE (Monthly List icon) ----------------
@login_required
def monthly_report(request):
    incomes = Income.objects.filter(user=request.user)
    expenses = Expense.objects.filter(user=request.user)

    monthly_data = defaultdict(lambda: {'income': 0, 'expense': 0, 'transactions': []})

    for inc in incomes:
        if not inc.date:
            continue
        key = inc.date.strftime('%Y-%m')
        monthly_data[key]['income'] += float(inc.amount)
        monthly_data[key]['transactions'].append({
            'date': inc.date,
            'type': 'Income',
            'category': inc.income_source,
            'account': inc.payment_method or 'Bank',
            'amount': float(inc.amount),
            'color': '#10b981',
        })

    for exp in expenses:
        if not exp.expense_date:
            continue
        key = exp.expense_date.strftime('%Y-%m')
        monthly_data[key]['expense'] += float(exp.amount)
        monthly_data[key]['transactions'].append({
            'date': exp.expense_date,
            'type': 'Expense',
            'category': exp.category,
            'account': exp.payment_method or 'Cash',
            'amount': float(exp.amount),
            'color': '#ef4444',
        })

    # Build a sorted list of months (latest first), each with totals & transactions
    months = []
    for key in sorted(monthly_data.keys(), reverse=True):
        data = monthly_data[key]
        month_label = datetime.strptime(key, '%Y-%m').strftime('%B %Y')
        data['transactions'].sort(key=lambda x: x['date'], reverse=True)
        months.append({
            'key': key,
            'label': month_label,
            'income': data['income'],
            'expense': data['expense'],
            'balance': data['income'] - data['expense'],
            'transactions': data['transactions'],
        })

    context = {
        'months': months,
    }
    return render(request, 'users/monthly_report.html', context)


@login_required
def change_password(request):
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, 'Your password was successfully updated!')
            return redirect('profile')
        else:
            messages.error(request, 'Please correct the error below.')
    return redirect('profile')


@login_required
def reset_data(request):
    if request.method == 'POST':
        Income.objects.filter(user=request.user).delete()
        Expense.objects.filter(user=request.user).delete()
        messages.warning(
            request, 'All your income and expense records have been deleted!'
        )
        return redirect('profile')


@login_required
def delete_account(request):
    if request.method == 'POST':
        user = request.user
        logout(request)
        user.delete()
        messages.error(request, 'Your account has been permanently deleted.')
        return redirect('login')


# ---------------- EXPORT / DOWNLOAD VIEWS (CSV, EXCEL, PDF) ----------------
@login_required
def export_transactions_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="transaction_history.csv"'

    writer = csv.writer(response)
    writer.writerow(['Date', 'Type', 'Category / Source', 'Account / Method', 'Amount'])

    incomes = Income.objects.filter(user=request.user)
    for inc in incomes:
        writer.writerow([
            inc.date,
            'Income',
            inc.income_source,
            inc.payment_method or 'Bank',
            inc.amount
        ])

    expenses = Expense.objects.filter(user=request.user)
    for exp in expenses:
        writer.writerow([
            exp.expense_date,
            'Expense',
            exp.category,
            exp.payment_method or 'Cash',
            exp.amount
        ])

    return response


@login_required
def export_transactions_excel(request):
    response = HttpResponse(content_type='application/ms-excel')
    response['Content-Disposition'] = 'attachment; filename="transaction_history.xls"'

    wb = xlwt.Workbook(encoding='utf-8')
    ws = wb.add_sheet('Transactions')

    row_num = 0
    font_style = xlwt.XFStyle()
    font_style.font.bold = True

    columns = ['Date', 'Type', 'Category / Source', 'Account / Method', 'Amount']
    for col_num, column_title in enumerate(columns):
        ws.write(row_num, col_num, column_title, font_style)

    font_style = xlwt.XFStyle()
    incomes = Income.objects.filter(user=request.user)
    for inc in incomes:
        row_num += 1
        ws.write(row_num, 0, str(inc.date), font_style)
        ws.write(row_num, 1, 'Income', font_style)
        ws.write(row_num, 2, inc.income_source, font_style)
        ws.write(row_num, 3, inc.payment_method or 'Bank', font_style)
        ws.write(row_num, 4, float(inc.amount), font_style)

    expenses = Expense.objects.filter(user=request.user)
    for exp in expenses:
        row_num += 1
        ws.write(row_num, 0, str(exp.expense_date), font_style)
        ws.write(row_num, 1, 'Expense', font_style)
        ws.write(row_num, 2, exp.category, font_style)
        ws.write(row_num, 3, exp.payment_method or 'Cash', font_style)
        ws.write(row_num, 4, float(exp.amount), font_style)

    wb.save(response)
    return response


@login_required
def export_transactions_pdf(request):
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="Transaction_Report_{request.user.username}.pdf"'

    doc = SimpleDocTemplate(response, pagesize=letter)
    elements = []
    styles = getSampleStyleSheet()

    title = Paragraph(f"<b>Transaction Report for {request.user.username}</b>", styles['Title'])
    elements.append(title)
    elements.append(Spacer(1, 12))

    data = [['Date', 'Type', 'Category / Source', 'Account / Method', 'Amount (Rs.)']]

    incomes = Income.objects.filter(user=request.user).order_by('-date')
    for inc in incomes:
        data.append([
            str(inc.date),
            'Income',
            str(inc.income_source),
            str(inc.payment_method or 'Bank'),
            f"+ {inc.amount}"
        ])

    expenses = Expense.objects.filter(user=request.user).order_by('-expense_date')
    for exp in expenses:
        data.append([
            str(exp.expense_date),
            'Expense',
            str(exp.category),
            str(exp.payment_method or 'Cash'),
            f"- {exp.amount}"
        ])

    table = Table(data, colWidths=[80, 80, 120, 100, 80])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2563eb')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#eef4fb')),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]))

    elements.append(table)
    doc.build(elements)

    return response


@login_required
def dashboard_view(request):
    user_incomes = Income.objects.filter(user=request.user)
    user_expenses = Expense.objects.filter(user=request.user)

    # महिना-निहाय income बेरीज (year-month key वापरून, जेणेकरून वर्ष वेगळं असलं तरी गोंधळ होणार नाही)
    income_monthly = defaultdict(float)
    for inc in user_incomes:
        if inc.date:
            key = inc.date.strftime('%Y-%m')
            income_monthly[key] += float(inc.amount)

    # महिना-निहाय expense बेरीज
    expense_monthly = defaultdict(float)
    for exp in user_expenses:
        if exp.expense_date:
            key = exp.expense_date.strftime('%Y-%m')
            expense_monthly[key] += float(exp.amount)

    # दोन्हीचे सगळे महिने एकत्र करून sort करा (जुना ते नवीन)
    all_month_keys = sorted(set(income_monthly.keys()) | set(expense_monthly.keys()))

    combined_labels = [datetime.strptime(k, '%Y-%m').strftime('%b') for k in all_month_keys]
    combined_income_data = [income_monthly.get(k, 0) for k in all_month_keys]
    combined_expense_data = [expense_monthly.get(k, 0) for k in all_month_keys]

    # Bar chart साठी (income) आणि Pie chart साठी (expense category) आधीचाच डेटा
    income_dict = defaultdict(float)
    for inc in user_incomes:
        if inc.date:
            key = inc.date.strftime('%Y-%m')  # year-month key, sorting साठी
            income_dict[key] += float(inc.amount)

    sorted_keys = sorted(income_dict.keys())  # chronological order
    income_months = [datetime.strptime(k, '%Y-%m').strftime('%b %Y') for k in sorted_keys]
    income_month_data = [income_dict[k] for k in sorted_keys]

    expense_dict = defaultdict(float)
    for exp in user_expenses:
        if exp.category:
            expense_dict[exp.category] += float(exp.amount)
    expense_categories = list(expense_dict.keys())
    expense_amounts = list(expense_dict.values())

    context = {
        'income_months': income_months,
        'income_month_data': income_month_data,
        'expense_categories': expense_categories,
        'expense_amounts': expense_amounts,
        'combined_labels': combined_labels,
        'combined_income_data': combined_income_data,
        'combined_expense_data': combined_expense_data,
    }
    return render(request, 'users/dashboard.html', context)