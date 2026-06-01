

from django.urls import path
from . import views

urlpatterns = [
    path('', views.dormitory_list, name='dormitory_list'),
    path('login/', views.user_login, name='login'),
    path('register/', views.user_register, name='register'),
    path('logout/', views.user_logout, name='logout'),
    path('dormitory/<int:dormitory_id>/', views.dormitory_detail, name='dormitory_detail'),
    path('student/<int:student_id>/', views.student_detail, name='student_detail'),
    path('feedbacks/', views.feedback_list, name='feedback_list'),
    path('feedbacks/<int:feedback_id>/', views.feedback_detail, name='feedback_detail'),
    path('feedbacks/create/', views.create_feedback, name='create_feedback'),
    path('inspections/', views.inspection_list, name='inspection_list'),
    path('inspections/<int:dormitory_id>/', views.inspection_dormitory, name='inspection_dormitory'),
    path('search/', views.search_students, name='search_students'),
    path('change-password/', views.change_password, name='change_password'),
    
    # 新增：教师查看查寝结果的路由
    path('teacher/inspections/', views.teacher_inspection_list, name='teacher_inspection_list'),
    path('teacher/inspections/<int:inspection_id>/', views.teacher_inspection_detail, name='teacher_inspection_detail'),
    path('teacher/inspections/summary/', views.dormitory_inspection_summary, name='inspection_summary'),
    path('teacher/inspections/summary/<int:dormitory_id>/', views.dormitory_inspection_summary, name='dormitory_inspection_summary'),
]