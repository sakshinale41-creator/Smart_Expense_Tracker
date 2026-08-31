from django.contrib import admin
from .models import Income


@admin.register(Income)
class IncomeAdmin(admin.ModelAdmin):
  list_display = (
      'user',
      'monthly_income',
      'income_source',
      'amount',
      'payment_method',
      'date',
  )
  list_filter = ('monthly_income', 'income_source', 'payment_method')
  search_fields = ('income_source', 'description')