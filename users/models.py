from django.contrib.auth.models import User
from django.db import models


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)

    # 1. Profile Information
    middle_name = models.CharField(max_length=50, blank=True, null=True)
    gender = models.CharField(max_length=10, blank=True, null=True)
    mobile_number = models.CharField(max_length=15, blank=True, null=True)

    # 2. Financial Preferences
    default_account = models.CharField(max_length=50, default='Cash')
    monthly_income = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    monthly_budget = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    salary_date = models.DateField(blank=True, null=True)

    # 3. Budget Alerts
    expense_limit = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    budget_alert = models.BooleanField(default=False)
    budget_80_alert = models.BooleanField(default=False)
    low_balance_alert = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.user.username}'s Profile"


# 4. Transaction History Model
class Transaction(models.Model):
    TRANSACTION_TYPES = [
        ('Income', 'Income'),
        ('Expense', 'Expense'),
    ]

    ACCOUNT_CHOICES = [
        ('Cash', 'Cash'),
        ('Bank', 'Bank'),
        ('UPI', 'UPI'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    date = models.DateField()
    trans_type = models.CharField(max_length=10, choices=TRANSACTION_TYPES)
    category = models.CharField(max_length=50)
    account = models.CharField(max_length=20, choices=ACCOUNT_CHOICES)
    amount = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.user.username} - {self.trans_type} - ₹{self.amount}"

# Income Model
class Income(models.Model):
  FINANCIAL_YEAR_CHOICES = [
      ('', 'Select Financial Year'),
      ('2024-2025', '2024-2025'),
      ('2025-2026', '2025-2026'),
      ('2026-2027', '2026-2027'),
      ('2027-2028', '2027-2028'),
  ]

  MONTH_CHOICES = [
      ('', 'Select Month'),
      ('January', 'January'),
      ('February', 'February'),
      ('March', 'March'),
      ('April', 'April'),
      ('May', 'May'),
      ('June', 'June'),
      ('July', 'July'),
      ('August', 'August'),
      ('September', 'September'),
      ('October', 'October'),
      ('November', 'November'),
      ('December', 'December'),
  ]

  SOURCE_CHOICES = [
      ('', 'Select Income Source'),
      ('Salary', 'Salary'),
      ('Freelance', 'Freelance'),
      ('Business', 'Business'),
      ('Investment', 'Investment'),
      ('Other', 'Other'),
  ]

  PAYMENT_CHOICES = [
      ('', 'Select Payment Method'),
      ('UPI', 'UPI'),
      ('Cash', 'Cash'),
      ('Bank Transfer', 'Bank Transfer'),
      ('Cheque', 'Cheque'),
      ('Other', 'Other'),
  ]

  user = models.ForeignKey(User, on_delete=models.CASCADE)
  financial_year = models.CharField(
      max_length=20, choices=FINANCIAL_YEAR_CHOICES, default=''
  )
  monthly_income = models.CharField(
      max_length=20, choices=MONTH_CHOICES, default=''
  )
  amount = models.DecimalField(max_digits=10, decimal_places=2)
  income_source = models.CharField(
      max_length=50, choices=SOURCE_CHOICES, default=''
  )
  payment_method = models.CharField(
      max_length=50, choices=PAYMENT_CHOICES, default=''
  )
  date = models.DateField()
  description = models.TextField(blank=True, null=True)

  def __str__(self):
    return f'{self.financial_year} - {self.monthly_income} - ₹{self.amount}'


# Expense Model
class Expense(models.Model):
  user = models.ForeignKey(User, on_delete=models.CASCADE)
  monthly_expense = models.CharField(max_length=7, default='')
  category = models.CharField(max_length=50, default='Other')
  amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
  expense_date = models.DateField(null=True, blank=True)
  payment_method = models.CharField(max_length=50, default='Cash')
  description = models.TextField(blank=True, null=True)

  def __str__(self):
    return f'{self.category} - ₹{self.amount}'


# Saving Goal Model
class SavingGoal(models.Model):
  user = models.ForeignKey(User, on_delete=models.CASCADE)
  goal_name = models.CharField(max_length=100)
  target_amount = models.DecimalField(max_digits=10, decimal_places=2)
  current_amount = models.DecimalField(
      max_digits=10, decimal_places=2, default=0.00
  )
  target_date = models.DateField()
  description = models.TextField(blank=True, null=True)

  def __str__(self):
    return self.goal_name


# Savings Contribution Model
class SavingsContribution(models.Model):
  user = models.ForeignKey(User, on_delete=models.CASCADE)
  saving_goal = models.ForeignKey(SavingGoal, on_delete=models.CASCADE)
  amount = models.DecimalField(max_digits=10, decimal_places=2)
  account = models.CharField(max_length=50)  # e.g., Savings Account
  date = models.DateField(auto_now_add=True)
  description = models.TextField(blank=True, null=True)

  def __str__(self):
    return f'{self.saving_goal.goal_name} +{self.amount}'


# Recurring Transaction Model
class RecurringTransaction(models.Model):
  STATUS_CHOICES = (
      ('Active', 'Active'),
      ('Paused', 'Paused'),
      ('Completed', 'Completed'),
  )
  user = models.ForeignKey(User, on_delete=models.CASCADE)
  title = models.CharField(max_length=100)
  amount = models.DecimalField(max_digits=10, decimal_places=2)
  category = models.CharField(max_length=100)
  account = models.CharField(max_length=50)
  frequency = models.CharField(max_length=50)
  start_date = models.DateField()
  end_date = models.DateField(blank=True, null=True)
  description = models.TextField(blank=True, null=True)
  status = models.CharField(
      max_length=20, choices=STATUS_CHOICES, default='Active'
  )

  def __str__(self):
    return f'{self.title} ({self.frequency})'


