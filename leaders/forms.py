from django import forms
from .models import Leader, ChurchMember

class LeaderForm(forms.ModelForm):
    class Meta:
        model = Leader
        exclude = ['time_in_service', 'leader_id']  # Excluding 'time_in_service' since it is calculated automatically
        widgets = {
            # Select Church Member
            'church_member': forms.Select(attrs={
                'class': 'form-control',
                'style': 'border-radius: 25px; padding: 10px; width: 100%;',
            }),

            # Occupation
            'occupation': forms.Select(attrs={
                'class': 'form-control',
                'style': 'border-radius: 25px; padding: 10px; width: 100%;',
            }),

            # Start Date
            'start_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
                'style': 'border-radius: 25px; padding: 10px; width: 100%;',
            }),

            # Committee
            'committee': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '🏢 Enter committee name',
                'style': 'border-radius: 25px; padding: 10px; width: 100%;',
            }),

            # Responsibilities
            'responsibilities': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': '📋 Enter responsibilities',
                'rows': 3,
                'style': 'border-radius: 25px; padding: 10px; width: 100%;',
            }),

            # Education Level
            'education_level': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '🎓 Enter education level',
                'style': 'border-radius: 25px; padding: 10px; width: 100%;',
            }),

            # Religious Education
            'religious_education': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': '✝️ Enter religious education (e.g., Theology)',
                'rows': 2,
                'style': 'border-radius: 25px; padding: 10px; width: 100%;',
            }),

            # Compensation/Allowance
            'compensation_allowance': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': '💰 Enter compensation/allowance (if applicable)',
                'rows': 2,
                'style': 'border-radius: 25px; padding: 10px; width: 100%;',
            }),

            # Voluntary Checkbox
            'voluntary': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
                'style': 'width: 20px; height: 20px;',
            }),
        }
        labels = {
            'church_member': '👤 Select Church Member *',
            'occupation': '🛠 Occupation *',
            'start_date': '📅 Start Date *',
            'committee': '🏢 Committee *',
            'responsibilities': '📋 Responsibilities *',
            'education_level': '🎓 Education Level *',
            'religious_education': '✝️ Religious Education',
            'compensation_allowance': '💰 Compensation/Allowance',
            'voluntary': '🙌 Voluntary Service',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Set choices for church members dynamically
        self.fields['church_member'].queryset = ChurchMember.objects.all()
        self.fields['church_member'].label_from_instance = lambda obj: f"{obj.full_name} ({obj.phone_number})"

        # Add * to required field labels
        for field_name, field in self.fields.items():
            if field.required:
                field.label_suffix = ' *'  # Appends * to required fields
