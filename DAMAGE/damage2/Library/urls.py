from django.urls import path
from . import views

urlpatterns = [
    path('', views.homepage_view, name='homepage'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard_view, name='dashboard'),

    path('submit/', views.submit_complaint, name='submit_complaint'),
    path('view/', views.view_complaints, name='view_complaints'),
    path('delete/<int:complaint_id>/', views.delete_complaint, name='delete_complaint'),

    # Custom admin dashboard and tools
    path('admin_dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('update_complaints/', views.update_complaints, name='update_complaints'),
    path('search_complaints/', views.search_complaints_by_date, name='search_complaints_by_date'),
    path('admin_dashboard/results/', views.search_complaints_results, name='search_complaints_results'),
    path('generate_report/', views.generate_report, name='generate_report'),
    path('report_options/', views.report_options, name='report_options'),

    #manage users
    path('admin_dashboard/manage_users/', views.manage_users, name='manage_users'),
    path('admin_dashboard/manage_users/add/', views.add_user, name='add_user'),
    path('admin_dashboard/manage_users/edit/<int:user_id>/', views.edit_user, name='edit_user'),
    path('admin_dashboard/manage_users/delete/<int:user_id>/', views.delete_user, name='delete_user'),
    path('download_pdf_report/', views.download_pdf_report, name='download_pdf_report'),
]
