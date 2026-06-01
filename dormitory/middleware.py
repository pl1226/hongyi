from django.shortcuts import redirect
from django.urls import reverse

class LoginRequiredMiddleware:
    """登录验证中间件"""
    def __init__(self, get_response):
        self.get_response = get_response
        # 不需要登录就能访问的URL
        self.exempt_urls = [
            reverse('login'),
            reverse('register'),
            '/admin/',
        ]
    
    def __call__(self, request):
        # 检查用户是否已登录
        if not request.user.is_authenticated:
            # 获取当前路径
            path = request.path_info
            
            # 如果不是豁免URL，则重定向到登录页面
            if path not in self.exempt_urls and not path.startswith('/admin/') and not path.startswith('/static/') and not path.startswith('/media/') and not path.startswith('/api/'):
                return redirect('login')
        
        response = self.get_response(request)
        return response