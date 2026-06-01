from django.urls import path
from . import api

urlpatterns = [
    # 1. 用户登录
    path('login/', api.LoginView.as_view(), name='api_login'),

    # 2. 用户注册
    path('register/', api.RegisterView.as_view(), name='api_register'),

    # 3. 用户登出
    path('logout/', api.LogoutView.as_view(), name='api_logout'),

    # 4. 修改密码
    path('change-password/', api.ChangePasswordView.as_view(), name='api_change_password'),

    # 5. 楼栋列表
    path('buildings/', api.BuildingListView.as_view(), name='api_building_list'),

    # 6. 宿舍列表
    path('dormitories/', api.DormitoryListView.as_view(), name='api_dormitory_list'),

    # 7. 宿舍详情
    path('dormitories/<int:pk>/', api.DormitoryDetailView.as_view(), name='api_dormitory_detail'),

    # 8. 学生列表/搜索
    path('students/', api.StudentListView.as_view(), name='api_student_list'),

    # 9. 学生详情
    path('students/<int:pk>/', api.StudentDetailView.as_view(), name='api_student_detail'),

    # 10. 反馈列表 & 创建反馈
    path('feedbacks/', api.FeedbackListView.as_view(), name='api_feedback_list'),

    # 11. 反馈详情 & 教师回复
    path('feedbacks/<int:pk>/', api.FeedbackDetailView.as_view(), name='api_feedback_detail'),

    # 12. 查寝记录列表 & 创建查寝记录
    path('inspections/', api.InspectionListView.as_view(), name='api_inspection_list'),

    # 13. 查寝详情 & 教师评语
    path('inspections/<int:pk>/', api.InspectionDetailView.as_view(), name='api_inspection_detail'),

    # 14. 查寝汇总
    path('inspections/summary/', api.InspectionSummaryView.as_view(), name='api_inspection_summary'),
]
