from django.shortcuts import redirect
from django.contrib import messages
from django.utils import timezone
from functools import wraps
from .models import OperationLog
import datetime

def role_required(allowed_roles):
    """角色权限装饰器"""
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('login')
            
            if request.user.role not in allowed_roles:
                messages.error(request, '您没有权限访问此页面')
                return redirect('dormitory_list')
            
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


def log_operation(action):
    """操作日志装饰器"""
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            # 记录日志
            if request.user.is_authenticated:
                OperationLog.objects.create(
                    user=request.user,
                    action=action,
                    ip_address=request.META.get('REMOTE_ADDR'),
                    details=f"用户 {request.user.username} 执行了 {action} 操作"
                )
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


def session_timeout_check(view_func):
    """会话超时检查装饰器"""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if request.user.is_authenticated:
            # 检查会话是否超时（2分钟）
            last_activity_str = request.session.get('last_activity')
            
            if last_activity_str:
                try:
                    # 将ISO格式字符串转换为datetime对象
                    last_activity_time = datetime.datetime.fromisoformat(last_activity_str)
                    
                    # 确保last_activity_time是offset-aware的
                    if timezone.is_naive(last_activity_time):
                        last_activity_time = timezone.make_aware(
                            last_activity_time, 
                            timezone.get_current_timezone()
                        )
                    
                    # 获取当前时间（已经是offset-aware的）
                    current_time = timezone.now()
                    
                    # 计算时间差（秒）
                    time_diff = (current_time - last_activity_time).total_seconds()
                    
                    if time_diff > 120:  # 120秒 = 2分钟
                        # 会话超时，清除会话并重定向
                        from django.contrib.auth import logout
                        logout(request)
                        messages.warning(request, '会话已超时，请重新登录')
                        return redirect('login')
                except (ValueError, TypeError) as e:
                    # 如果时间解析出错，重新设置活动时间
                    request.session['last_activity'] = timezone.now().isoformat()
            else:
                # 如果没有last_activity记录，设置一个
                request.session['last_activity'] = timezone.now().isoformat()
            
            # 更新最后活动时间（使用Django的timezone.now()确保是aware的）
            request.session['last_activity'] = timezone.now().isoformat()
        
        return view_func(request, *args, **kwargs)
    return wrapper