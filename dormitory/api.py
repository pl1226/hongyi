from rest_framework import status, generics, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from rest_framework.authentication import TokenAuthentication
from drf_spectacular.utils import extend_schema, extend_schema_view, OpenApiExample
from django.contrib.auth import login, logout, update_session_auth_hash
from django.db.models import Q
from .models import User, Building, Dormitory, Bed, Feedback, Inspection, OperationLog
from .serializers import (
    LoginSerializer, RegisterSerializer, ChangePasswordSerializer,
    UserSerializer, BuildingSerializer, DormitorySerializer, BedSerializer,
    FeedbackSerializer, FeedbackReplySerializer,
    InspectionSerializer, InspectionCommentSerializer,
    OperationLogSerializer,
)


# ============================================================
# 1. 用户登录接口  POST /api/login/
# ============================================================
@extend_schema(
    tags=['认证'],
    request=LoginSerializer,
    responses={200: OpenApiExample('登录成功', value={'token': 'string', 'user': {}, 'message': '登录成功'})},
    summary='用户登录',
    description='用户登录并获取Token，无需认证'
)
class LoginView(APIView):
    """用户登录 - 获取Token"""
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']

        # 登录并生成Token
        login(request, user)
        token, created = Token.objects.get_or_create(user=user)

        # 记录登录日志
        OperationLog.objects.create(
            user=user,
            action='登录',
            ip_address=request.META.get('REMOTE_ADDR'),
            details=f"用户 {user.username} 以 {user.get_role_display()} 身份登录(API)"
        )

        return Response({
            'token': token.key,
            'user': UserSerializer(user).data,
            'message': '登录成功'
        })


# ============================================================
# 2. 用户注册接口  POST /api/register/
# ============================================================
@extend_schema(
    tags=['认证'],
    request=RegisterSerializer,
    responses={201: OpenApiExample('注册成功', value={'token': 'string', 'user': {}, 'message': '注册成功'})},
    summary='用户注册',
    description='用户注册并获取Token，无需认证'
)
class RegisterView(APIView):
    """用户注册"""
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        # 自动生成Token
        token, created = Token.objects.get_or_create(user=user)

        return Response({
            'token': token.key,
            'user': UserSerializer(user).data,
            'message': '注册成功'
        }, status=status.HTTP_201_CREATED)


# ============================================================
# 3. 用户登出接口  POST /api/logout/
# ============================================================
@extend_schema(
    tags=['认证'],
    request=None,
    responses={200: OpenApiExample('登出成功', value={'message': '已成功退出'})},
    summary='用户登出',
    description='销毁Token，需要认证'
)
class LogoutView(APIView):
    """用户登出 - 销毁Token"""

    def post(self, request):
        try:
            # 删除Token
            request.user.auth_token.delete()
        except Exception:
            pass

        # 记录退出日志
        OperationLog.objects.create(
            user=request.user,
            action='退出',
            ip_address=request.META.get('REMOTE_ADDR'),
            details=f"用户 {request.user.username} 退出系统(API)"
        )

        logout(request)
        return Response({'message': '已成功退出'})


# ============================================================
# 4. 修改密码接口  POST /api/change-password/
# ============================================================
@extend_schema(
    tags=['认证'],
    request=ChangePasswordSerializer,
    responses={200: OpenApiExample('修改成功', value={'token': 'string', 'message': '密码修改成功'})},
    summary='修改密码',
    description='修改当前用户密码，返回新Token'
)
class ChangePasswordView(APIView):
    """修改密码"""

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)

        request.user.set_password(serializer.validated_data['new_password'])
        request.user.save()
        update_session_auth_hash(request, request.user)

        # 删除旧Token，生成新Token
        try:
            request.user.auth_token.delete()
        except Exception:
            pass
        token = Token.objects.create(user=request.user)

        return Response({
            'token': token.key,
            'message': '密码修改成功'
        })


# ============================================================
# 5. 楼栋列表接口  GET /api/buildings/
# ============================================================
@extend_schema_view(
    list=extend_schema(tags=['楼栋'], summary='楼栋列表', description='获取所有楼栋信息'),
)
class BuildingListView(generics.ListAPIView):
    """楼栋列表"""
    queryset = Building.objects.all()
    serializer_class = BuildingSerializer


# ============================================================
# 6. 宿舍列表接口  GET /api/dormitories/
# ============================================================
@extend_schema_view(
    list=extend_schema(tags=['宿舍'], summary='宿舍列表', description='获取宿舍列表，支持按楼栋筛选'),
)
class DormitoryListView(generics.ListAPIView):
    """宿舍列表（支持按楼栋筛选）"""
    serializer_class = DormitorySerializer

    def get_queryset(self):
        queryset = Dormitory.objects.all().order_by('building__name', 'floor', 'room_number')
        building_id = self.request.query_params.get('building')
        if building_id:
            queryset = queryset.filter(building_id=building_id)
        return queryset


# ============================================================
# 7. 宿舍详情接口  GET /api/dormitories/{id}/
# ============================================================
@extend_schema_view(
    retrieve=extend_schema(tags=['宿舍'], summary='宿舍详情', description='获取宿舍详情含床位信息'),
)
class DormitoryDetailView(generics.RetrieveAPIView):
    """宿舍详情（含床位信息）"""
    queryset = Dormitory.objects.all()
    serializer_class = DormitorySerializer

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        dormitory_data = self.get_serializer(instance).data
        beds = Bed.objects.filter(dormitory=instance).order_by('bed_number')
        dormitory_data['beds'] = BedSerializer(beds, many=True).data
        return Response(dormitory_data)


# ============================================================
# 8. 学生详情/搜索接口  GET /api/students/  GET /api/students/{id}/
# ============================================================
@extend_schema_view(
    list=extend_schema(tags=['学生'], summary='学生列表/搜索', description='获取学生列表，支持关键词搜索'),
)
class StudentListView(generics.ListAPIView):
    """学生列表/搜索"""
    serializer_class = UserSerializer

    def get_queryset(self):
        queryset = User.objects.filter(role='student')
        query = self.request.query_params.get('q', '')

        if query:
            # 学生只能搜索自己
            if self.request.user.role == 'student':
                queryset = queryset.filter(
                    Q(username__icontains=query) | Q(first_name__icontains=query),
                    id=self.request.user.id
                )
            else:
                # 教师和学生会可以搜索所有学生
                queryset = queryset.filter(
                    Q(username__icontains=query) |
                    Q(first_name__icontains=query) |
                    Q(student_id__icontains=query) |
                    Q(major__icontains=query) |
                    Q(class_name__icontains=query)
                )
        else:
            # 学生只能看自己
            if self.request.user.role == 'student':
                queryset = queryset.filter(id=self.request.user.id)

        return queryset


@extend_schema_view(
    retrieve=extend_schema(tags=['学生'], summary='学生详情', description='获取学生详情含宿舍信息'),
)
class StudentDetailView(generics.RetrieveAPIView):
    """学生详情"""
    queryset = User.objects.filter(role='student')
    serializer_class = UserSerializer

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        # 学生只能查看自己的信息
        if request.user.role == 'student' and request.user.id != instance.id:
            return Response({'detail': '您只能查看自己的信息'}, status=status.HTTP_403_FORBIDDEN)

        student_data = self.get_serializer(instance).data
        # 附加宿舍信息
        try:
            bed = Bed.objects.get(student=instance)
            student_data['dormitory'] = DormitorySerializer(bed.dormitory).data
            student_data['bed_number'] = bed.bed_number
        except Bed.DoesNotExist:
            student_data['dormitory'] = None
            student_data['bed_number'] = None

        return Response(student_data)


# ============================================================
# 9. 反馈列表接口  GET /api/feedbacks/
# ============================================================
@extend_schema_view(
    list=extend_schema(tags=['反馈'], summary='反馈列表', description='获取反馈列表，学生只能看自己的'),
    create=extend_schema(tags=['反馈'], summary='创建反馈', description='学生提交反馈'),
)
class FeedbackListView(generics.ListCreateAPIView):
    """反馈列表 & 创建反馈"""
    queryset = Feedback.objects.all().order_by('-created_at')
    serializer_class = FeedbackSerializer

    def get_queryset(self):
        queryset = Feedback.objects.all().order_by('-created_at')
        # 学生只能看自己的反馈
        if self.request.user.role == 'student':
            queryset = queryset.filter(student=self.request.user)
        return queryset

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return FeedbackSerializer
        return FeedbackSerializer

    def perform_create(self, serializer):
        # 只有学生可以创建反馈
        if self.request.user.role != 'student':
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied('只有学生可以提交反馈')
        serializer.save()


# ============================================================
# 10. 反馈详情/回复接口  GET/PATCH /api/feedbacks/{id}/
# ============================================================
@extend_schema_view(
    retrieve=extend_schema(tags=['反馈'], summary='反馈详情', description='获取反馈详情'),
    update=extend_schema(tags=['反馈'], summary='回复反馈', description='教师回复反馈', request=FeedbackReplySerializer),
    partial_update=extend_schema(tags=['反馈'], summary='回复反馈', description='教师回复反馈', request=FeedbackReplySerializer),
)
class FeedbackDetailView(generics.RetrieveUpdateAPIView):
    """反馈详情 & 教师回复"""
    queryset = Feedback.objects.all()
    serializer_class = FeedbackSerializer

    def get_serializer_class(self):
        if self.request.method in ['PUT', 'PATCH']:
            # 教师回复使用专用序列化器
            if self.request.user.is_authenticated and self.request.user.role == 'teacher':
                return FeedbackReplySerializer
        return FeedbackSerializer

    def update(self, request, *args, **kwargs):
        if request.user.role != 'teacher':
            return Response({'detail': '只有教师可以回复反馈'}, status=status.HTTP_403_FORBIDDEN)
        return super().update(request, *args, **kwargs)


# ============================================================
# 11. 查寝记录列表接口  GET /api/inspections/
# ============================================================
@extend_schema_view(
    list=extend_schema(tags=['查寝'], summary='查寝记录列表', description='获取查寝记录，支持按宿舍筛选'),
    create=extend_schema(tags=['查寝'], summary='创建查寝记录', description='学生会成员创建查寝记录'),
)
class InspectionListView(generics.ListCreateAPIView):
    """查寝记录列表 & 创建查寝记录"""
    serializer_class = InspectionSerializer

    def get_queryset(self):
        queryset = Inspection.objects.all().select_related(
            'student', 'dormitory', 'inspector'
        ).order_by('-created_at')

        # 按宿舍筛选
        dormitory_id = self.request.query_params.get('dormitory')
        if dormitory_id:
            queryset = queryset.filter(dormitory_id=dormitory_id)

        # 学生只能看自己的查寝记录
        if self.request.user.role == 'student':
            queryset = queryset.filter(student=self.request.user)

        return queryset

    def perform_create(self, serializer):
        # 只有学生会成员可以创建查寝记录
        if self.request.user.role != 'student_council':
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied('只有学生会成员可以进行查寝')
        serializer.save()


# ============================================================
# 12. 查寝详情/教师评语接口  GET/PATCH /api/inspections/{id}/
# ============================================================
@extend_schema_view(
    retrieve=extend_schema(tags=['查寝'], summary='查寝详情', description='获取查寝详情'),
    update=extend_schema(tags=['查寝'], summary='教师评语', description='教师添加查寝评语', request=InspectionCommentSerializer),
    partial_update=extend_schema(tags=['查寝'], summary='教师评语', description='教师添加查寝评语', request=InspectionCommentSerializer),
)
class InspectionDetailView(generics.RetrieveUpdateAPIView):
    """查寝详情 & 教师评语"""
    queryset = Inspection.objects.all()
    serializer_class = InspectionSerializer

    def get_serializer_class(self):
        if self.request.method in ['PUT', 'PATCH']:
            if self.request.user.is_authenticated and self.request.user.role == 'teacher':
                return InspectionCommentSerializer
        return InspectionSerializer

    def update(self, request, *args, **kwargs):
        if request.user.role != 'teacher':
            return Response({'detail': '只有教师可以添加评语'}, status=status.HTTP_403_FORBIDDEN)
        return super().update(request, *args, **kwargs)


# ============================================================
# 13. 查寝汇总接口  GET /api/inspections/summary/
# ============================================================
@extend_schema(
    tags=['查寝'],
    summary='查寝汇总',
    description='按宿舍查看查寝汇总统计，仅教师可用',
    responses={200: OpenApiExample('汇总', value=[{'dormitory': {}, 'present_count': 5, 'absent_count': 1}])},
)
class InspectionSummaryView(APIView):
    """按宿舍查看查寝汇总（教师）"""

    def get(self, request):
        if request.user.role != 'teacher':
            return Response({'detail': '只有教师可以查看汇总'}, status=status.HTTP_403_FORBIDDEN)

        dormitories = Dormitory.objects.all()
        summaries = []

        for dorm in dormitories:
            all_inspections = Inspection.objects.filter(
                dormitory=dorm
            ).order_by('-created_at')

            if all_inspections.exists():
                recent = all_inspections[:6]
                present_count = sum(1 for i in recent if i.result == 'present')
                absent_count = sum(1 for i in recent if i.result == 'absent')

                summaries.append({
                    'dormitory': DormitorySerializer(dorm).data,
                    'latest_date': recent[0].created_at,
                    'present_count': present_count,
                    'absent_count': absent_count,
                    'total_count': len(recent),
                })

        return Response(summaries)
