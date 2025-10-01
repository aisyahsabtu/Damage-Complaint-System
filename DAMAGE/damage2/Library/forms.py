from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser, Complaint


class ComplaintForm(forms.ModelForm):
    class Meta:
        model = Complaint
        fields = ['title', 'description', 'location', 'category']


class CustomUserForm(UserCreationForm):
    class Meta:
        model = CustomUser
        fields = ['username', 'password1', 'password2', 'user_type']
        help_texts = {
            'username': '',
            'password1': '',
            'password2': '',
            'user_type': '',
        }

    def __init__(self, *args, **kwargs):
        super(CustomUserForm, self).__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            field.help_text = ''  # remove Django's default help texts
            field.widget.attrs.update({
                'class': 'form-input',
                'placeholder': f'Enter {field.label}'
            })
