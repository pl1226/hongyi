from django.core.management.base import BaseCommand
from dormitory.models import User, Building, Dormitory, Bed

class Command(BaseCommand):
    help = '初始化宿舍管理系统数据'
    
    def handle(self, *args, **kwargs):
        # 创建楼栋
        building, created = Building.objects.get_or_create(
            name='静7',
            defaults={'floors': 6}
        )
        
        # 创建宿舍
        dormitory_638, created = Dormitory.objects.get_or_create(
            building=building,
            room_number='638',
            defaults={'floor': 6, 'capacity': 6}
        )
        
        dormitory_637, created = Dormitory.objects.get_or_create(
            building=building,
            room_number='637',
            defaults={'floor': 6, 'capacity': 6}
        )
        
        # 创建638寝室学生（6人）
        students_638 = [
            {
                'username': 'panglin',
                'password': '123456',
                'first_name': '庞琳',
                'role': 'student',
                'student_id': '5017230328',
                'major': '数据科学与大数据技术',
                'class_name': '23级T3班',
                'phone': '15565882802',
                'counselor': '吴老师',
                'email': 'panglin@example.com',
                'dormitory': dormitory_638,
                'bed_number': 1
            },
            {
                'username': 'lixiaoming',
                'password': '123456',
                'first_name': '李小明',
                'role': 'student',
                'student_id': '5017230329',
                'major': '数据科学与大数据技术',
                'class_name': '23级T3班',
                'phone': '15565882803',
                'counselor': '吴老师',
                'email': 'lixiaoming@example.com',
                'dormitory': dormitory_638,
                'bed_number': 2
            },
            {
                'username': 'wangfang',
                'password': '123456',
                'first_name': '王芳',
                'role': 'student',
                'student_id': '5017230330',
                'major': '数据科学与大数据技术',
                'class_name': '23级T3班',
                'phone': '15565882804',
                'counselor': '吴老师',
                'email': 'wangfang@example.com',
                'dormitory': dormitory_638,
                'bed_number': 3
            },
            {
                'username': 'zhangwei',
                'password': '123456',
                'first_name': '张伟',
                'role': 'student',
                'student_id': '5017230331',
                'major': '数据科学与大数据技术',
                'class_name': '23级T3班',
                'phone': '15565882805',
                'counselor': '吴老师',
                'email': 'zhangwei@example.com',
                'dormitory': dormitory_638,
                'bed_number': 4
            },
            {
                'username': 'zhaoling',
                'password': '123456',
                'first_name': '赵玲',
                'role': 'student',
                'student_id': '5017230332',
                'major': '数据科学与大数据技术',
                'class_name': '23级T3班',
                'phone': '15565882806',
                'counselor': '吴老师',
                'email': 'zhaoling@example.com',
                'dormitory': dormitory_638,
                'bed_number': 5
            },
            {
                'username': 'chenqiang',
                'password': '123456',
                'first_name': '陈强',
                'role': 'student',
                'student_id': '5017230333',
                'major': '数据科学与大数据技术',
                'class_name': '23级T3班',
                'phone': '15565882807',
                'counselor': '吴老师',
                'email': 'chenqiang@example.com',
                'dormitory': dormitory_638,
                'bed_number': 6
            },
        ]
        
        # 创建637寝室学生（4人）
        students_637 = [
            {
                'username': 'liuqiang',
                'password': '123456',
                'first_name': '刘强',
                'role': 'student',
                'student_id': '5017230334',
                'major': '计算机科学与技术',
                'class_name': '23级T4班',
                'phone': '15565882808',
                'counselor': '吴老师',
                'email': 'liuqiang@example.com',
                'dormitory': dormitory_637,
                'bed_number': 1
            },
            {
                'username': 'sunmei',
                'password': '123456',
                'first_name': '孙美',
                'role': 'student',
                'student_id': '5017230335',
                'major': '计算机科学与技术',
                'class_name': '23级T4班',
                'phone': '15565882809',
                'counselor': '吴老师',
                'email': 'sunmei@example.com',
                'dormitory': dormitory_637,
                'bed_number': 2
            },
            {
                'username': 'zhoujie',
                'password': '123456',
                'first_name': '周杰',
                'role': 'student',
                'student_id': '5017230336',
                'major': '计算机科学与技术',
                'class_name': '23级T4班',
                'phone': '15565882810',
                'counselor': '吴老师',
                'email': 'zhoujie@example.com',
                'dormitory': dormitory_637,
                'bed_number': 3
            },
            {
                'username': 'wujuan',
                'password': '123456',
                'first_name': '吴娟',
                'role': 'student',
                'student_id': '5017230337',
                'major': '计算机科学与技术',
                'class_name': '23级T4班',
                'phone': '15565882811',
                'counselor': '吴老师',
                'email': 'wujuan@example.com',
                'dormitory': dormitory_637,
                'bed_number': 4
            },
        ]
        
        # 合并所有学生数据
        all_students = students_638 + students_637
        
        # 创建学生用户并分配床位
        for data in all_students:
            user, created = User.objects.get_or_create(
                username=data['username'],
                defaults={
                    'first_name': data['first_name'],
                    'role': data['role'],
                    'student_id': data['student_id'],
                    'major': data['major'],
                    'class_name': data['class_name'],
                    'phone': data['phone'],
                    'counselor': data['counselor'],
                    'email': data['email'],
                    'is_active': True
                }
            )
            
            if created:
                user.set_password(data['password'])
                user.save()
                self.stdout.write(self.style.SUCCESS(f'✓ 创建学生: {data["first_name"]} ({data["student_id"]})'))
            else:
                # 如果用户已存在，更新信息
                user.first_name = data['first_name']
                user.student_id = data['student_id']
                user.major = data['major']
                user.class_name = data['class_name']
                user.phone = data['phone']
                user.counselor = data['counselor']
                user.email = data['email']
                user.save()
                self.stdout.write(self.style.WARNING(f'⚠ 更新学生: {data["first_name"]} (已存在)'))
            
            # 分配床位
            bed, bed_created = Bed.objects.get_or_create(
                dormitory=data['dormitory'],
                bed_number=data['bed_number'],
                defaults={
                    'student': user,
                    'is_occupied': True
                }
            )
            
            if not bed_created:
                # 如果床位已存在，更新学生信息
                bed.student = user
                bed.is_occupied = True
                bed.save()
            
            dorm_name = data['dormitory'].room_number
            self.stdout.write(f'  → 分配床位: {dorm_name}寝室 {data["bed_number"]}号床')
        
        # 创建所有床位（确保每个寝室都有6个床位）
        for dorm in [dormitory_638, dormitory_637]:
            for i in range(1, 7):
                bed, created = Bed.objects.get_or_create(
                    dormitory=dorm,
                    bed_number=i
                )
                if created:
                    self.stdout.write(f'  • 创建空床位: {dorm.room_number}寝室 {i}号床')
        
        # 创建教师账号
        teacher, created = User.objects.get_or_create(
            username='teacher',
            defaults={
                'first_name': '吴老师',
                'role': 'teacher',
                'phone': '13800138000',
                'email': 'teacher@example.com',
                'is_active': True
            }
        )
        if created:
            teacher.set_password('123456')
            teacher.save()
            self.stdout.write(self.style.SUCCESS('✓ 创建教师账号: teacher'))
        else:
            self.stdout.write(self.style.WARNING('⚠ 教师账号已存在: teacher'))
        
        # 创建学生会成员账号
        council, created = User.objects.get_or_create(
            username='council',
            defaults={
                'first_name': '学生会成员',
                'role': 'student_council',
                'phone': '13900139000',
                'email': 'council@example.com',
                'is_active': True
            }
        )
        if created:
            council.set_password('123456')
            council.save()
            self.stdout.write(self.style.SUCCESS('✓ 创建学生会账号: council'))
        else:
            self.stdout.write(self.style.WARNING('⚠ 学生会账号已存在: council'))
        
        # 输出统计信息
        self.stdout.write('\n' + '='*50)
        self.stdout.write(self.style.SUCCESS('数据初始化完成！'))
        self.stdout.write(f'638寝室: {dormitory_638.get_residents_count()}/6 人')
        self.stdout.write(f'637寝室: {dormitory_637.get_residents_count()}/6 人')
        self.stdout.write(f'总学生数: {User.objects.filter(role="student").count()}')
        self.stdout.write('='*50)
        
        # 输出学生列表
        self.stdout.write('\n📋 638寝室学生:')
        for bed in Bed.objects.filter(dormitory=dormitory_638, is_occupied=True).order_by('bed_number'):
            self.stdout.write(f'  床位{bed.bed_number}: {bed.student.first_name} ({bed.student.student_id})')
        
        self.stdout.write('\n📋 637寝室学生:')
        for bed in Bed.objects.filter(dormitory=dormitory_637, is_occupied=True).order_by('bed_number'):
            self.stdout.write(f'  床位{bed.bed_number}: {bed.student.first_name} ({bed.student.student_id})')