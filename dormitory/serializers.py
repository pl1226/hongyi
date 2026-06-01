from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User, Building, Dormitory, Bed, Feedback, Inspection, OperationLog


class LoginSerializer(serializers.Serializer):
    """登录序列化器"""
    username = serializers.CharField(label='用户名')
    password = serializers.CharField(label='密码', write_only=True)
    role = serializers.ChoiceField(choices=User.ROLE_CHOICES, label='角色')

    def validate(self, attrs):
        username = attrs.get('username')
        password = attrs.get('password')
        role = attrs.get('role')

        user = authenticate(username=username, password=password)
        if user is None:
            raise serializers.ValidationError('用户名或密码错误')
        if not user.is_active:
            raise serializers.ValidationError('账户未激活')
        if user.role != role:
            raise serializers.ValidationError('身份选择错误')

        attrs['user'] = user
        return attrs


class RegisterSerializer(serializers.ModelSerializer):
    """注册序列化器"""
    password = serializers.CharField(write_only=True, min_length=6, label='密码')
    password2 = serializers.CharField(write_only=True, min_length=6, label='确认密码')

    class Meta:
        model = User
        fields = ['username', 'password', 'password2', 'email', 'role',
                  'phone', 'first_name', 'student_id', 'major', 'class_name']

    def validate(self, attrs):
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({'password2': '两次密码不一致'})
        return attrs

    def validate_username(self, value):
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError('用户名已存在')
        return value

    def create(self, validated_data):
        validated_data.pop('password2')
        password = validated_data.pop('password')
        user = User.objects.create_user(password=password, **validated_data)
        return user


class ChangePasswordSerializer(serializers.Serializer):
    """修改密码序列化器"""
    old_password = serializers.CharField(label='旧密码')
    new_password = serializers.CharField(min_length=6, label='新密码')
    new_password2 = serializers.CharField(min_length=6, label='确认新密码')

    def validate(self, attrs):
        if attrs['new_password'] != attrs['new_password2']:
            raise serializers.ValidationError({'new_password2': '新密码不一致'})
        return attrs

    def validate_old_password(self, value):
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError('原密码错误')
        return value


class UserSerializer(serializers.ModelSerializer):
    """用户序列化器"""
    role_display = serializers.CharField(source='get_role_display', read_only=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'email', 'role', 'role_display',
                  'phone', 'student_id', 'major', 'class_name', 'counselor']
        read_only_fields = ['id', 'username', 'role']


class BuildingSerializer(serializers.ModelSerializer):
    """楼栋序列化器"""

    class Meta:
        model = Building
        fields = '__all__'


class DormitorySerializer(serializers.ModelSerializer):
    """宿舍序列化器"""
    building_name = serializers.CharField(source='building.name', read_only=True)
    residents_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Dormitory
        fields = ['id', 'building', 'building_name', 'floor', 'room_number',
                  'capacity', 'residents_count']

    def to_representation(self, instance):
        ret = super().to_representation(instance)
        ret['residents_count'] = instance.get_residents_count()
        return ret


class BedSerializer(serializers.ModelSerializer):
    """床位序列化器"""
    student_name = serializers.CharField(source='student.get_full_name', read_only=True, default=None)

    class Meta:
        model = Bed
        fields = ['id', 'dormitory', 'bed_number', 'student', 'student_name', 'is_occupied']


class FeedbackSerializer(serializers.ModelSerializer):
    """反馈序列化器"""
    student_name = serializers.CharField(source='student.get_full_name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = Feedback
        fields = ['id', 'student', 'student_name', 'title', 'content', 'image',
                  'status', 'status_display', 'teacher_response',
                  'created_at', 'updated_at']
        read_only_fields = ['id', 'student', 'created_at', 'updated_at']

    def create(self, validated_data):
        validated_data['student'] = self.context['request'].user
        return super().create(validated_data)


class FeedbackReplySerializer(serializers.ModelSerializer):
    """反馈回复序列化器（教师使用）"""

    class Meta:
        model = Feedback
        fields = ['teacher_response', 'status']


class InspectionSerializer(serializers.ModelSerializer):
    """查寝记录序列化器"""
    inspector_name = serializers.CharField(source='inspector.get_full_name', read_only=True)
    student_name = serializers.CharField(source='student.get_full_name', read_only=True)
    dormitory_room = serializers.CharField(source='dormitory.__str__', read_only=True)
    result_display = serializers.CharField(source='get_result_display', read_only=True)

    class Meta:
        model = Inspection
        fields = ['id', 'inspector', 'inspector_name', 'student', 'student_name',
                  'dormitory', 'dormitory_room', 'result', 'result_display',
                  'remark', 'teacher_reviewed', 'teacher_comment', 'created_at']
        read_only_fields = ['id', 'inspector', 'created_at', 'teacher_reviewed', 'teacher_comment']

    def create(self, validated_data):
        validated_data['inspector'] = self.context['request'].user
        return super().create(validated_data)


class InspectionCommentSerializer(serializers.ModelSerializer):
    """查寝评语序列化器（教师使用）"""

    class Meta:
        model = Inspection
        fields = ['teacher_comment', 'teacher_reviewed']

    def update(self, instance, validated_data):
        validated_data['teacher_reviewed'] = True
        return super().update(instance, validated_data)


class OperationLogSerializer(serializers.ModelSerializer):
    """操作日志序列化器"""
    username = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = OperationLog
        fields = ['id', 'user', 'username', 'action', 'ip_address', 'created_at', 'details']
