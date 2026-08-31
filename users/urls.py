from django.contrib.auth import views as auth_views
from django.urls import path
from . import views

urlpatterns = [
    path('', views.register, name='register'),
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='users/login.html'), name='login'),

    # Dashboard
    path('dashboard/', views.dashboard_view, name='dashboard'),

    # Income URLs
    path('income/', views.income_index, name='income_index'),
    path('income/add/', views.add_income, name='add_income'),
    path('income/edit/<int:pk>/', views.edit_income, name='edit_income'),
    path('income/delete/<int:pk>/', views.delete_income, name='delete_income'),
    path('income/view/<int:pk>/', views.view_income, name='view_income'),

    # Expense URLs
    path('expense/', views.expense_index, name='expense_index'),
    path('expense/add/', views.add_expense, name='add_expense'),
    path('expense/view/<int:pk>/', views.view_expense, name='view_expense'),
    path('expense/edit/<int:pk>/', views.edit_expense, name='edit_expense'),
    path('expense/delete/<int:pk>/', views.delete_expense, name='delete_expense'),

    # API & History
    path('api/get-monthly-summary/', views.get_monthly_summary, name='get_monthly_summary'),
    path('history/', views.history_view, name='history'),

    # Profile & Settings Routes
    path('profile/', views.profile_view, name='profile'),
    path('profile/change-password/', views.change_password, name='change_password'),
    path('profile/reset-data/', views.reset_data, name='reset_data'),
    path('profile/delete-account/', views.delete_account, name='delete_account'),

    # New Export / Download Routes
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('history/monthly/', views.monthly_report, name='monthly_report'),
    path('history/bulk-delete/', views.bulk_delete_transactions, name='bulk_delete_transactions'),
    path('history/export/pdf/', views.export_transactions_pdf, name='export_transactions_pdf'),
    path('history/export/excel/', views.export_transactions_excel, name='export_transactions_excel'),
]