from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    middle_name = models.CharField("Отчество", max_length=150, blank=True, null=True)


# Оставляем как есть — одна учетная запись для всех ролей сотрудника

class Organization(models.Model):
    name = models.CharField("Название организации", max_length=255)
    address = models.TextField("Адрес", blank=True, null=True)
    inn = models.CharField("ИНН", max_length=12, blank=True, null=True, unique=True)
    is_external = models.BooleanField("Внешняя организация", default=False)
    contact_info = models.TextField("Контактная информация", blank=True, null=True)  # Телефон, email и т.п.

    def __str__(self):
        return self.name


class Department(models.Model):
    organization = models.ForeignKey(Organization, related_name="departments", on_delete=models.CASCADE)
    name = models.CharField("Название подразделения", max_length=255)
    parent = models.ForeignKey('self', blank=True, null=True, related_name="subdepartments", on_delete=models.SET_NULL)

    def __str__(self):
        return f"{self.name} ({self.organization.name})"


class Position(models.Model):
    name = models.CharField("Название должности", max_length=255)

    def __str__(self):
        return self.name


class Employee(models.Model):
    objects = None
    user = models.ForeignKey(User, related_name="employee_profiles", on_delete=models.CASCADE)
    organization = models.ForeignKey(Organization, related_name="employees", on_delete=models.CASCADE)
    department = models.ForeignKey(Department, related_name="employees", on_delete=models.SET_NULL, blank=True,
                                   null=True)
    position = models.ForeignKey(Position, related_name="employees", on_delete=models.SET_NULL, blank=True, null=True)
    date_hired = models.DateField("Дата приема", blank=True, null=True)

    def __str__(self):
        full_name = f"{self.user.last_name} {self.user.first_name}"
        if self.user.middle_name:
            full_name += f" {self.user.middle_name}"
        return f"{full_name} ({self.organization.name})"


class MaterialType(models.Model):
    name = models.CharField("Вид ТМЦ", max_length=255)
    description = models.TextField("Описание", blank=True, null=True)

    def __str__(self):
        return self.name


class Checkpoint(models.Model):
    organization = models.ForeignKey(Organization, related_name="checkpoints", on_delete=models.CASCADE)
    name = models.CharField("Название КПП", max_length=255)
    location = models.CharField("Местоположение", max_length=255, blank=True, null=True)

    def __str__(self):
        return f"{self.name} ({self.organization.name})"


class Approver(models.Model):
    employee = models.OneToOneField(Employee, related_name="approver_profile", on_delete=models.CASCADE)
    level = models.PositiveIntegerField("Уровень согласования", default=1)

    def __str__(self):
        return str(self.employee)


class MaterialPass(models.Model):
    PASS_STATUS_CHOICES = [
        ('pending', "В ожидании"),
        ('approved', "Согласован"),
        ('rejected', "Отклонен"),
        ('used', "Использован"),
    ]

    pass_number = models.CharField("Номер пропуска", max_length=50, unique=True)
    organization = models.ForeignKey(Organization, related_name="material_passes", on_delete=models.CASCADE)
    created_by = models.ForeignKey(Employee, related_name="created_passes", on_delete=models.SET_NULL, null=True)
    approver = models.ForeignKey(Approver, related_name="approved_passes", on_delete=models.SET_NULL, null=True)
    checkpoint = models.ForeignKey(Checkpoint, related_name="passes", on_delete=models.SET_NULL, null=True)
    material_type = models.ForeignKey(MaterialType, related_name="passes", on_delete=models.CASCADE)
    quantity = models.DecimalField("Количество", max_digits=10, decimal_places=2)
    reason = models.TextField("Основание/причина", blank=True, null=True)
    date_created = models.DateTimeField(auto_now_add=True)
    valid_from = models.DateTimeField("Действителен с")
    valid_until = models.DateTimeField("Действителен до")
    status = models.CharField("Статус пропуска", max_length=20, choices=PASS_STATUS_CHOICES, default='pending')

    def __str__(self):
        return f'Пропуск {self.pass_number} - {self.status}'
