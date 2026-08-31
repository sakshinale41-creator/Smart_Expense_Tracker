from django import forms
from django.contrib.auth.models import User
from .models import (
    Expense,
    Income,
    Profile,
    RecurringTransaction,
    SavingGoal,
    SavingsContribution,
)

class UserUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name']

class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['middle_name', 'mobile_number', 'gender']


# Income Form
class IncomeForm(forms.ModelForm):

  class Meta:
    model = Income
    fields = [
        'financial_year',
        'monthly_income',
        'amount',
        'income_source',
        'payment_method',
        'date',
        'description',
    ]
    widgets = {
        'financial_year': forms.Select(attrs={'class': 'form-control'}),
        'monthly_income': forms.Select(attrs={'class': 'form-control'}),
        'amount': forms.NumberInput(
            attrs={
                'class': 'form-control',
                'step': '0.01',
                'placeholder': 'Enter amount',
            }
        ),
        'income_source': forms.Select(attrs={'class': 'form-control'}),
        'payment_method': forms.Select(attrs={'class': 'form-control'}),
        'date': forms.DateInput(
            attrs={'class': 'form-control', 'type': 'date'}
        ),
        'description': forms.Textarea(
            attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Optional description...',
            }
        ),
    }


# Expense Form
class ExpenseForm(forms.ModelForm):

  class Meta:
    model = Expense
    fields = [
        'monthly_expense',
        'category',
        'amount',
        'expense_date',
        'payment_method',
        'description',
    ]
    widgets = {
        'monthly_expense': forms.TextInput(attrs={'class': 'form-control'}),
        'category': forms.TextInput(attrs={'class': 'form-control'}),
        'amount': forms.NumberInput(
            attrs={'class': 'form-control', 'step': '0.01'}
        ),
        'expense_date': forms.DateInput(
            attrs={'class': 'form-control', 'type': 'date'}
        ),
        'payment_method': forms.TextInput(attrs={'class': 'form-control'}),
        'description': forms.Textarea(
            attrs={'class': 'form-control', 'rows': 3}
        ),
    }


# Saving Goal Form
class SavingGoalForm(forms.ModelForm):

  class Meta:
    model = SavingGoal
    fields = ['goal_name', 'target_amount', 'target_date', 'description']
    widgets = {
        'goal_name': forms.TextInput(attrs={'class': 'form-control'}),
        'target_amount': forms.NumberInput(
            attrs={'class': 'form-control', 'step': '0.01'}
        ),
        'target_date': forms.DateInput(
            attrs={'class': 'form-control', 'type': 'date'}
        ),
        'description': forms.Textarea(
            attrs={'class': 'form-control', 'rows': 3}
        ),
    }


# Savings Contribution Form
class SavingsContributionForm(forms.ModelForm):

  class Meta:
    model = SavingsContribution
    fields = ['saving_goal', 'amount', 'account', 'description']
    widgets = {
        'saving_goal': forms.Select(attrs={'class': 'form-control'}),
        'amount': forms.NumberInput(
            attrs={'class': 'form-control', 'step': '0.01'}
        ),
        'account': forms.TextInput(attrs={'class': 'form-control'}),
        'description': forms.Textarea(
            attrs={'class': 'form-control', 'rows': 2}
        ),
    }


# Recurring Transaction Form
class RecurringTransactionForm(forms.ModelForm):

  class Meta:
    model = RecurringTransaction
    fields = [
        'title',
        'amount',
        'category',
        'account',
        'frequency',
        'start_date',
        'end_date',
        'description',
        'status',
    ]
    widgets = {
        'title': forms.TextInput(attrs={'class': 'form-control'}),
        'amount': forms.NumberInput(
            attrs={'class': 'form-control', 'step': '0.01'}
        ),
        'category': forms.TextInput(attrs={'class': 'form-control'}),
        'account': forms.TextInput(attrs={'class': 'form-control'}),
        'frequency': forms.TextInput(attrs={'class': 'form-control'}),
        'start_date': forms.DateInput(
            attrs={'class': 'form-control', 'type': 'date'}
        ),
        'end_date': forms.DateInput(
            attrs={'class': 'form-control', 'type': 'date'}
        ),
        'description': forms.Textarea(
            attrs={'class': 'form-control', 'rows': 2}
        ),
        'status': forms.Select(attrs={'class': 'form-control'}),
    }