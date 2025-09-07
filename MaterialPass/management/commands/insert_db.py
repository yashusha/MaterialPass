from django.core.management.base import BaseCommand
import random
from datetime import datetime, timedelta
from django.contrib.auth import get_user_model
from MaterialPass.models import (  # Замените yourapp на имя вашего приложения
    Organization, Department, Position, Employee,
    MaterialType, Checkpoint, Approver, MaterialPass
)

User = get_user_model()

class Command(BaseCommand):
    help = 'Заполнение базы данными для тестирования с учётом вашей модели'

    def handle(self, *args, **options):
        self.stdout.write("Создаем организации ...")
        orgs = self.create_organizations()
        self.stdout.write("Создаем подразделения ...")
        depts = self.create_departments(orgs)
        self.stdout.write("Создаем должности ...")
        positions = self.create_positions()
        self.stdout.write("Создаем пользователей и сотрудников ...")
        employees = self.create_users_and_employees(orgs, depts, positions)
        self.stdout.write("Создаем виды ТМЦ ...")
        materials = self.create_material_types()
        self.stdout.write("Создаем КПП ...")
        checkpoints = self.create_checkpoints(orgs)
        self.stdout.write("Создаем согласующих ...")
        approvers = self.create_approvers(employees)
        self.stdout.write("Создаем материальные пропуска ...")
        self.create_material_passes(orgs, employees, approvers, checkpoints, materials)
        self.stdout.write(self.style.SUCCESS("Заполнение базы завершено!"))

    def create_organizations(self, n=10):
        orgs = []
        for i in range(n):
            org = Organization.objects.create(
                name=f"Организация {i+1}",
                address=f"Адрес {i+1}",
                inn=f"{random.randint(1000000000,9999999999)}",
                is_external=bool(random.getrandbits(1)),
                contact_info=f"contact{i+1}@example.com"
            )
            orgs.append(org)
        return orgs

    def create_departments(self, orgs, max_per_org=5):
        depts = []
        for org in orgs:
            for i in range(random.randint(1, max_per_org)):
                dept = Department.objects.create(
                    organization=org,
                    name=f"Подразделение {i+1} {org.name}",
                )
                depts.append(dept)
        return depts

    def create_positions(self, n=10):
        positions = []
        for i in range(n):
            pos = Position.objects.create(name=f"Должность {i+1}")
            positions.append(pos)
        return positions

    def create_users_and_employees(self, orgs, depts, positions, n=50):
        employees = []
        for i in range(n):
            username = f"user{i+1}"
            user = User.objects.create_user(
                username=username,
                email=f"{username}@example.com",
                password='password123',
            )
            # Устанавливаем имена отдельно
            user.first_name = f"Имя{i+1}"
            user.last_name = f"Фамилия{i+1}"
            user.middle_name = f"Отчество{i+1}"
            user.save()

            org = random.choice(orgs)
            dept_candidates = [d for d in depts if d.organization == org]
            dept = random.choice(dept_candidates) if dept_candidates else None
            pos = random.choice(positions) if positions else None

            emp = Employee.objects.create(
                user=user,
                organization=org,
                department=dept,
                position=pos,
                date_hired=datetime.now().date() - timedelta(days=random.randint(0, 3650))
            )
            employees.append(emp)
        return employees

    def create_material_types(self, n=10):
        materials = []
        for i in range(n):
            mt = MaterialType.objects.create(
                name=f"Вид ТМЦ {i+1}",
                description=f"Описание товара {i+1}"
            )
            materials.append(mt)
        return materials

    def create_checkpoints(self, orgs, n=10):
        checkpoints = []
        for i in range(n):
            org = random.choice(orgs)
            cp = Checkpoint.objects.create(
                organization=org,
                name=f"КПП {i+1} {org.name}",
                location=f"Местоположение {i+1}"
            )
            checkpoints.append(cp)
        return checkpoints

    def create_approvers(self, employees, n=10):
        approvers = []
        emps_for_approvers = random.sample(employees, k=n if n <= len(employees) else len(employees))
        for emp in emps_for_approvers:
            approver = Approver.objects.create(employee=emp, level=random.randint(1, 3))
            approvers.append(approver)
        return approvers

    def create_material_passes(self, orgs, employees, approvers, checkpoints, materials, n=100):
        status_choices = ['pending', 'approved', 'rejected', 'used']
        for i in range(n):
            org = random.choice(orgs)
            created_by_candidates = [e for e in employees if e.organization == org]
            created_by = random.choice(created_by_candidates) if created_by_candidates else None
            approver = random.choice(approvers) if approvers else None
            checkpoint_candidates = [cp for cp in checkpoints if cp.organization == org]
            checkpoint = random.choice(checkpoint_candidates) if checkpoint_candidates else None
            material_type = random.choice(materials) if materials else None
            valid_from = datetime.now() - timedelta(days=random.randint(0, 30))
            valid_until = valid_from + timedelta(days=random.randint(1, 10))

            MaterialPass.objects.create(
                pass_number=f"MP-{i+1:04d}",
                organization=org,
                created_by=created_by,
                approver=approver,
                checkpoint=checkpoint,
                material_type=material_type,
                quantity=round(random.uniform(1, 100), 2),
                reason=f"Причина для пропуска {i+1}",
                valid_from=valid_from,
                valid_until=valid_until,
                status=random.choice(status_choices)
            )