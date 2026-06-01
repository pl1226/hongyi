from django.db import models
from django.contrib.auth.models import AbstractUser, Group, Permission
from django.utils import timezone

class User(AbstractUser):
    """扩展用户模型"""
    ROLE_CHOICES = (
        ('student', '学生'),
        ('teacher', '教师'),
        ('student_council', '学生会成员'),
    )
    
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='student', verbose_name='角色')
    phone = models.CharField(max_length=11, blank=True, null=True, verbose_name='电话')
    student_id = models.CharField(max_length=20, blank=True, null=True, verbose_name='学号')
    major = models.CharField(max_length=100, blank=True, null=True, verbose_name='专业')
    class_name = models.CharField(max_length=100, blank=True, null=True, verbose_name='班级')
    counselor = models.CharField(max_length=50, blank=True, null=True, verbose_name='辅导员')
    
    class Meta:
        verbose_name = '用户'
        verbose_name_plural = '用户'
    
    def __str__(self):
        return f"{self.get_full_name() or self.username} - {self.get_role_display()}"


class Building(models.Model):
    """楼栋"""
    name = models.CharField(max_length=100, verbose_name='楼栋名称')
    floors = models.IntegerField(verbose_name='楼层数')
    description = models.TextField(blank=True, null=True, verbose_name='描述')
    
    class Meta:
        verbose_name = '楼栋'
        verbose_name_plural = '楼栋'
    
    def __str__(self):
        return self.name


class Dormitory(models.Model):
    """宿舍"""
    building = models.ForeignKey(Building, on_delete=models.CASCADE, verbose_name='所属楼栋')
    floor = models.IntegerField(verbose_name='楼层')
    room_number = models.CharField(max_length=10, verbose_name='宿舍号')
    capacity = models.IntegerField(default=6, verbose_name='容量')
    
    class Meta:
        verbose_name = '宿舍'
        verbose_name_plural = '宿舍'
        unique_together = ['building', 'room_number']
    
    def __str__(self):
        return f"{self.building.name} {self.room_number}"
    
    def get_residents_count(self):
        """获取实际入住人数"""
        return Bed.objects.filter(dormitory=self, is_occupied=True).count()


class Bed(models.Model):
    """床位"""
    dormitory = models.ForeignKey(Dormitory, on_delete=models.CASCADE, verbose_name='所属宿舍')
    bed_number = models.IntegerField(verbose_name='床位号')
    student = models.OneToOneField(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='bed',
        verbose_name='学生'
    )
    is_occupied = models.BooleanField(default=False, verbose_name='是否占用')
    
    class Meta:
        verbose_name = '床位'
        verbose_name_plural = '床位'
        unique_together = ['dormitory', 'bed_number']
    
    def __str__(self):
        return f"{self.dormitory} - 床位{self.bed_number}"


class Feedback(models.Model):
    """反馈/投诉"""
    STATUS_CHOICES = (
        ('pending', '待处理'),
        ('processing', '处理中'),
        ('resolved', '已解决'),
    )
    
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='feedbacks', verbose_name='学生')
    title = models.CharField(max_length=200, verbose_name='标题')
    content = models.TextField(verbose_name='反馈内容')
    image = models.ImageField(upload_to='feedbacks/', blank=True, null=True, verbose_name='图片')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name='状态')
    teacher_response = models.TextField(blank=True, null=True, verbose_name='教师回复')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    
    class Meta:
        verbose_name = '反馈'
        verbose_name_plural = '反馈'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.student.username} - {self.title}"


class Inspection(models.Model):
    """查寝记录"""
    RESULT_CHOICES = (
        ('present', '在寝室'),
        ('absent', '未在寝室'),
    )
    
    inspector = models.ForeignKey(User, on_delete=models.CASCADE, related_name='inspections', verbose_name='检查人')
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='inspection_records', verbose_name='学生')
    dormitory = models.ForeignKey(Dormitory, on_delete=models.CASCADE, verbose_name='宿舍')
    result = models.CharField(max_length=20, choices=RESULT_CHOICES, verbose_name='查寝结果')
    remark = models.TextField(blank=True, null=True, verbose_name='备注')
    teacher_reviewed = models.BooleanField(default=False, verbose_name='教师已查看')
    teacher_comment = models.TextField(blank=True, null=True, verbose_name='教师评语')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='检查时间')
    
    class Meta:
        verbose_name = '查寝记录'
        verbose_name_plural = '查寝记录'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.inspector.username} - {self.student.username} - {self.get_result_display()}"

class OperationLog(models.Model):
    """操作日志"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='操作人')
    action = models.CharField(max_length=100, verbose_name='操作')
    ip_address = models.GenericIPAddressField(blank=True, null=True, verbose_name='IP地址')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='操作时间')
    details = models.TextField(blank=True, null=True, verbose_name='详细信息')
    
    class Meta:
        verbose_name = '操作日志'
        verbose_name_plural = '操作日志'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.action} - {self.created_at}"