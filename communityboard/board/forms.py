from django import forms
from .models import Board, Comment, Community, BoardMember
from django.contrib.auth.models import User

class CommunityForm(forms.ModelForm):
    class Meta:
        model = Community
        fields = ['name', 'description']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'w-full border border-gray-300 rounded px-4 py-2', 'placeholder': 'Community Name'}),
            'description': forms.Textarea(attrs={'class': 'w-full border border-gray-300 rounded px-4 py-2', 'placeholder': 'Community Description', 'rows': 4}),
        }


class BoardForm(forms.ModelForm):
    class Meta:
        model = Board
        fields = ['name', 'description', 'is_private']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'w-full border border-gray-300 rounded px-4 py-2', 'placeholder': 'Board Name'}),
            'description': forms.Textarea(attrs={'class': 'w-full border border-gray-300 rounded px-4 py-2', 'placeholder': 'Board Description', 'rows': 4}),
            'is_private': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class AddMemberForm(forms.Form):
    user = forms.ModelChoiceField(
        queryset=User.objects.all(),
        widget=forms.Select(attrs={
            'class': 'w-full border border-gray-300 rounded px-4 py-2'
        }),
        label='Select User'
    )
    role = forms.ChoiceField(
        choices=[
            ('member', 'Member'),
            ('moderator', 'Moderator'),
        ],
        widget=forms.Select(attrs={'class': 'w-full border border-gray-300 rounded px-4 py-2'})
    )
    restriction = forms.ChoiceField(
        choices=[
            ('read_only', 'Read Only'),
            ('comment_only', 'View & Comment'),
            ('full_access', 'Full Access (Like & Comment)'),
        ],
        widget=forms.Select(attrs={'class': 'w-full border border-gray-300 rounded px-4 py-2'})
    )


ROLE_CHOICES = [
    ('admin', 'Publisher/Admin'),
    ('member', 'User/Viewer'),
]

class BoardRegisterForm(forms.Form):
    username = forms.CharField(max_length=150, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Username'}))
    email = forms.EmailField(widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Password'}))
    role = forms.ChoiceField(choices=ROLE_CHOICES, widget=forms.Select(attrs={'class': 'form-control'}))
    admin_code = forms.CharField(required=False, widget=forms.PasswordInput(attrs={ 'class': 'form-control', 'placeholder': 'Admin Code (if registering as Publisher)'}))

    def clean(self):
        cleaned_data = super().clean()
        role = cleaned_data.get('role')
        admin_code = cleaned_data.get('admin_code')
        from .models import BoardMember
        if role == 'admin':
            # If any admin exist, require code (set here, can hardcode or from settings)
            if BoardMember.objects.filter(role='admin').exists():
                if admin_code != 'ADMINSECRET2024':
                    raise forms.ValidationError("Admin code invalid or required for additional admin registration.")
        return cleaned_data

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['content']