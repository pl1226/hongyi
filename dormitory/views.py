from functools import wraps
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import JsonResponse
from .models import User, Building, Dormitory, Bed, Feedback, Inspection, OperationLog
from .decorators import role_required, log_operation, session_timeout_check
from django.utils import timezone
from datetime import datetime

# 自定义登录装饰器
def custom_login_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        return view_func(request, *args, **kwargs)
    return wrapper

@session_timeout_check
def user_login(request):
    """用户登录视图"""
    if request.user.is_authenticated:
        # 检查会话是否超时
        last_activity_str = request.session.get('last_activity')
        if last_activity_str:
            try:
                last_activity_time = datetime.fromisoformat(last_activity_str)
                
                # 确保last_activity_time是offset-aware的
                if timezone.is_naive(last_activity_time):
                    last_activity_time = timezone.make_aware(
                        last_activity_time, 
                        timezone.get_current_timezone()
                    )
                
                current_time = timezone.now()
                time_diff = (current_time - last_activity_time).total_seconds()
                
                if time_diff <= 120:
                    # 会话未过期，直接跳转到主页
                    return redirect('dormitory_list')
            except (ValueError, TypeError):
                # 时间格式错误，清除会话重新登录
                request.session['last_activity'] = timezone.now().isoformat()
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        role = request.POST.get('role')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            # 检查用户角色是否匹配
            if user.role == role:
                if user.is_active:
                    login(request, user)
                    # 设置最后活动时间
                    request.session['last_activity'] = timezone.now().isoformat()
                    
                    # 记录登录日志
                    OperationLog.objects.create(
                        user=user,
                        action='登录',
                        ip_address=request.META.get('REMOTE_ADDR'),
                        details=f"用户 {username} 以 {user.get_role_display()} 身份登录"
                    )
                    
                    messages.success(request, f'欢迎回来，{user.get_full_name() or username}！')
                    return redirect('dormitory_list')
                else:
                    messages.error(request, '账户未激活，请联系管理员')
            else:
                messages.error(request, '身份选择错误')
        else:
            messages.error(request, '用户名或密码错误')
    
    return render(request, 'login.html')




@session_timeout_check
def user_register(request):
    """用户注册视图"""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        password2 = request.POST.get('password2')
        email = request.POST.get('email')
        role = request.POST.get('role')
        phone = request.POST.get('phone')
        full_name = request.POST.get('full_name')
        
        # 验证密码
        if password != password2:
            messages.error(request, '两次密码不一致')
            return render(request, 'register.html')
        
        # 检查用户名是否重复
        if User.objects.filter(username=username).exists():
            messages.error(request, '用户名已存在')
            return render(request, 'register.html')
        
        # 创建用户
        user = User.objects.create_user(
            username=username,
            password=password,
            email=email,
            role=role,
            phone=phone,
            first_name=full_name
        )
        
        # 如果是学生，设置学号
        if role == 'student':
            student_id = request.POST.get('student_id')
            major = request.POST.get('major')
            class_name = request.POST.get('class_name')
            user.student_id = student_id
            user.major = major
            user.class_name = class_name
            user.save()
        
        messages.success(request, '注册成功，请登录')
        return redirect('login')
    
    return render(request, 'register.html')


@session_timeout_check
def user_logout(request):
    """用户退出视图"""
    if request.user.is_authenticated:
        # 记录退出日志
        OperationLog.objects.create(
            user=request.user,
            action='退出',
            ip_address=request.META.get('REMOTE_ADDR'),
            details=f"用户 {request.user.username} 退出系统"
        )
        logout(request)
        messages.success(request, '已成功退出')
    
    return redirect('login')


@session_timeout_check
@custom_login_required
def dormitory_list(request):
    """宿舍列表视图"""
    buildings = Building.objects.all()
    dormitories = Dormitory.objects.all().order_by('building__name', 'floor', 'room_number')
    
    # 根据角色过滤信息
    context = {
        'dormitories': dormitories,
        'user': request.user,
    }
    
    return render(request, 'dormitory_list.html', context)


@session_timeout_check
@custom_login_required
def dormitory_detail(request, dormitory_id):
    """宿舍详情视图 - 显示宿舍成员"""
    dormitory = get_object_or_404(Dormitory, id=dormitory_id)
    beds = Bed.objects.filter(dormitory=dormitory).order_by('bed_number')
    
    # 获取宿舍成员信息
    residents = []
    for bed in beds:
        if bed.student:
            residents.append({
                'bed': bed,
                'student': bed.student
            })
    
    context = {
        'dormitory': dormitory,
        'beds': beds,
        'residents': residents,
    }
    
    return render(request, 'dormitory_detail.html', context)


@session_timeout_check
@custom_login_required
def student_detail(request, student_id):
    """学生详细信息视图"""
    student = get_object_or_404(User, id=student_id, role='student')
    
    # 检查权限：学生只能查看自己的信息
    if request.user.role == 'student' and request.user.id != student.id:
        messages.error(request, '您只能查看自己的信息')
        return redirect('dormitory_list')
    
    # 获取学生的宿舍信息
    try:
        bed = Bed.objects.get(student=student)
        dormitory = bed.dormitory
        bed_number = bed.bed_number
    except Bed.DoesNotExist:
        bed = None
        dormitory = None
        bed_number = None
    
    context = {
        'student': student,
        'bed': bed,
        'dormitory': dormitory,
        'bed_number': bed_number,
    }
    
    return render(request, 'student_detail.html', context)


@session_timeout_check
@custom_login_required
@role_required(['teacher'])
def feedback_list(request):
    """反馈列表视图（仅教师可见）"""
    feedbacks = Feedback.objects.all().order_by('-created_at')
    
    # 分页
    paginator = Paginator(feedbacks, 10)  # 每页10条
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'feedbacks': page_obj,
        'page_obj': page_obj,
    }
    
    return render(request, 'feedback_list.html', context)


@session_timeout_check
@custom_login_required
@role_required(['teacher'])
def feedback_detail(request, feedback_id):
    """反馈详情视图"""
    feedback = get_object_or_404(Feedback, id=feedback_id)
    
    if request.method == 'POST':
        response = request.POST.get('response')
        status = request.POST.get('status')
        
        feedback.teacher_response = response
        feedback.status = status
        feedback.save()
        
        messages.success(request, '处理成功')
        return redirect('feedback_list')
    
    context = {
        'feedback': feedback,
    }
    
    return render(request, 'feedback_detail.html', context)


@session_timeout_check
@custom_login_required
@role_required(['student'])
@log_operation('创建反馈')
def create_feedback(request):
    """创建反馈视图"""
    if request.method == 'POST':
        title = request.POST.get('title')
        content = request.POST.get('content')
        image = request.FILES.get('image')
        
        feedback = Feedback.objects.create(
            student=request.user,
            title=title,
            content=content,
            image=image
        )
        
        messages.success(request, '反馈提交成功')
        return redirect('dormitory_list')
    
    return render(request, 'create_feedback.html')


@session_timeout_check
@custom_login_required
@role_required(['student_council'])
def inspection_list(request):
    """查寝列表视图"""
    # 学生会成员可以看到所有宿舍
    dormitories = Dormitory.objects.all()
    
    context = {
        'dormitories': dormitories,
    }
    
    return render(request, 'inspection_list.html', context)


@session_timeout_check
@custom_login_required
@role_required(['student_council'])
def inspection_dormitory(request, dormitory_id):
    """查寝操作视图"""
    dormitory = get_object_or_404(Dormitory, id=dormitory_id)
    beds = Bed.objects.filter(dormitory=dormitory).order_by('bed_number')
    
    if request.method == 'POST':
        for bed in beds:
            if bed.student:
                result = request.POST.get(f'result_{bed.id}')
                remark = request.POST.get(f'remark_{bed.id}')
                
                Inspection.objects.create(
                    inspector=request.user,
                    student=bed.student,
                    dormitory=dormitory,
                    result=result,
                    remark=remark
                )
        
        messages.success(request, '查寝结果已提交')
        return redirect('inspection_list')
    
    context = {
        'dormitory': dormitory,
        'beds': beds,
    }
    
    return render(request, 'inspection_dormitory.html', context)


@session_timeout_check
@custom_login_required
def search_students(request):
    """搜索学生"""
    query = request.GET.get('q', '')
    students = []
    
    if query:
        # 教师和学生会可以搜索所有学生
        if request.user.role in ['teacher', 'student_council']:
            students = User.objects.filter(
                Q(username__icontains=query) |
                Q(first_name__icontains=query) |
                Q(student_id__icontains=query) |
                Q(major__icontains=query) |
                Q(class_name__icontains=query),
                role='student'
            )
        # 学生只能搜索自己
        elif request.user.role == 'student':
            students = User.objects.filter(
                Q(username__icontains=query) |
                Q(first_name__icontains=query),
                id=request.user.id,
                role='student'
            )
    
    context = {
        'students': students,
        'query': query,
    }
    
    return render(request, 'search_results.html', context)


@session_timeout_check
@custom_login_required
@log_operation('修改密码')
def change_password(request):
    """修改密码"""
    if request.method == 'POST':
        old_password = request.POST.get('old_password')
        new_password = request.POST.get('new_password')
        new_password2 = request.POST.get('new_password2')
        
        if new_password != new_password2:
            messages.error(request, '新密码不一致')
            return render(request, 'change_password.html')
        
        if not request.user.check_password(old_password):
            messages.error(request, '原密码错误')
            return render(request, 'change_password.html')
        
        request.user.set_password(new_password)
        request.user.save()
        
        # 更新会话，避免用户被登出
        update_session_auth_hash(request, request.user)
        
        messages.success(request, '密码修改成功')
        return redirect('dormitory_list')
    
    return render(request, 'change_password.html')



@session_timeout_check
@custom_login_required
@role_required(['teacher'])
def teacher_inspection_list(request):
    """教师查看查寝结果列表"""
    # 获取所有查寝记录，按时间倒序
    inspections = Inspection.objects.all().select_related('student', 'dormitory', 'inspector').order_by('-created_at')
    
    # 分页
    paginator = Paginator(inspections, 10)  # 每页10条
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'inspections': page_obj,
        'page_obj': page_obj,
    }
    
    return render(request, 'teacher_inspection_list.html', context)


@session_timeout_check
@custom_login_required
@role_required(['teacher'])
def teacher_inspection_detail(request, inspection_id):
    """教师查看查寝详情"""
    inspection = get_object_or_404(Inspection, id=inspection_id)
    
    if request.method == 'POST':
        comment = request.POST.get('comment')
        inspection.teacher_comment = comment
        inspection.teacher_reviewed = True
        inspection.save()
        
        messages.success(request, '评语已保存')
        return redirect('teacher_inspection_list')
    
    # 标记为已查看
    if not inspection.teacher_reviewed:
        inspection.teacher_reviewed = True
        inspection.save()
    
    context = {
        'inspection': inspection,
    }
    
    return render(request, 'teacher_inspection_detail.html', context)

@session_timeout_check
@custom_login_required
@role_required(['teacher'])
def dormitory_inspection_summary(request, dormitory_id=None):
    """按宿舍查看查寝汇总"""
    if dormitory_id:
        # 查看特定宿舍的查寝记录
        dormitory = get_object_or_404(Dormitory, id=dormitory_id)
        inspections = Inspection.objects.filter(
            dormitory=dormitory
        ).select_related('student', 'inspector').order_by('-created_at')
        
        title = f'{dormitory.building.name} {dormitory.room_number} 查寝记录'
        
        # 分页
        paginator = Paginator(inspections, 10)
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)
        
        context = {
            'dormitory': dormitory,
            'inspections': page_obj,
            'page_obj': page_obj,
            'title': title,
        }
        return render(request, 'dormitory_inspections.html', context)
    else:
        # 查看所有宿舍的查寝汇总
        dormitories = Dormitory.objects.all()
        dormitory_summaries = []
        
        for dorm in dormitories:
            # 获取该宿舍所有查寝记录，按时间倒序
            all_inspections = Inspection.objects.filter(
                dormitory=dorm
            ).order_by('-created_at')
            
            if all_inspections.exists():
                # 获取最近的6条记录
                recent_inspections = all_inspections[:6]
                
                # 在Python中统计（不能在切片后的queryset上使用filter）
                present_count = 0
                absent_count = 0
                for inspection in recent_inspections:
                    if inspection.result == 'present':
                        present_count += 1
                    else:
                        absent_count += 1
                
                dormitory_summaries.append({
                    'dormitory': dorm,
                    'latest_date': recent_inspections[0].created_at,
                    'present_count': present_count,
                    'absent_count': absent_count,
                    'total_count': len(recent_inspections),
                })
        
        context = {
            'dormitory_summaries': dormitory_summaries,
        }
        return render(request, 'inspection_summary.html', context)