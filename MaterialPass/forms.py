from django import forms
from .models import MaterialPass, Organization, Checkpoint, MaterialType
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Submit

class MaterialPassForm(forms.ModelForm):
    valid_from = forms.DateTimeField(widget=forms.DateTimeInput(attrs={'type': 'datetime-local'}))
    valid_until = forms.DateTimeField(widget=forms.DateTimeInput(attrs={'type': 'datetime-local'}))
    pass_number = forms.CharField(label="Номер пропуска")

    class Meta:
        model = MaterialPass
        fields = [
            'pass_number',
            'organization',
            'checkpoint',
            'material_type',
            'quantity',
            'reason',
            'valid_from',
            'valid_until',
        ]