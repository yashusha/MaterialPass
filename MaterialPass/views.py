from django.shortcuts import render, redirect
from .forms import MaterialPassForm
from .models import Organization, Checkpoint, MaterialType, Employee
from django.contrib.auth.decorators import login_required
from django.utils import timezone

@login_required
def create_material_pass(request):
    if request.method == 'POST':
        form = MaterialPassForm(request.POST)
        if form.is_valid():
            material_pass = form.save(commit=False)
            # Предполагается, что у пользователя один профиль Employee
            material_pass.created_by = Employee.objects.filter(user=request.user).first()
            material_pass.status = 'pending'
            material_pass.save()
            return redirect('material_pass_success')  # редирект после успешного создания
    else:
        form = MaterialPassForm()

    context = {
        'form': form,
        'organizations': Organization.objects.all(),
        'checkpoints': Checkpoint.objects.all(),
        'material_types': MaterialType.objects.all(),
    }
    return render(request, 'material_pass_form.html', context)