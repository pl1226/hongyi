"""
CoreAPI 文档专用 URL 配置
临时覆盖 schema 配置以兼容 coreapi
"""
from django.urls import path, include
from django.conf import settings

# 临时修改 DRF schema 配置以支持 coreapi
import rest_framework.settings
rest_framework.settings.api_settings.DEFAULT_SCHEMA_CLASS = 'rest_framework.schemas.coreapi.AutoSchema'

urlpatterns = [
    path('', include('dormitory.api_urls')),
]
