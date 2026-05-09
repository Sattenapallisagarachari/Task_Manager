from django import forms
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.models import User
from .models import Project, ProjectMember, Task, TaskComment


def generate_username_from_email(email):
    base_username = email.split('@')[0].strip().lower() or 'user'
    base_username = ''.join(char if char.isalnum() or char in ['_', '-'] else '_' for char in base_username)
    username = base_username[:140]
    suffix = 1

    while User.objects.filter(username=username).exists():
        suffix_text = str(suffix)
        username = f"{base_username[:150 - len(suffix_text) - 1]}_{suffix_text}"
        suffix += 1

    return username


class SignUpForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)
    password_confirm = forms.CharField(widget=forms.PasswordInput, label='Confirm Password')
    user_type = forms.ChoiceField(
        choices=[
            ('creator', 'I want to create a new organization as Admin'),
            ('joiner', 'I want to join an existing organization as Member'),
        ],
        widget=forms.RadioSelect,
        initial='creator',
        label='Account Type'
    )
    
    class Meta:
        model = User
        fields = ['email', 'first_name', 'last_name']

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email

    def clean_password(self):
        password = self.cleaned_data.get('password')
        user = User(
            username=generate_username_from_email(self.cleaned_data.get('email', '')),
            email=self.cleaned_data.get('email', ''),
            first_name=self.cleaned_data.get('first_name', ''),
            last_name=self.cleaned_data.get('last_name', ''),
        )
        validate_password(password, user=user)
        return password
    
    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        password_confirm = cleaned_data.get('password_confirm')
        
        if password and password_confirm:
            if password != password_confirm:
                raise forms.ValidationError("Passwords don't match!")
        return cleaned_data

    def save(self):
        return User.objects.create_user(
            username=generate_username_from_email(self.cleaned_data['email']),
            email=self.cleaned_data['email'],
            first_name=self.cleaned_data['first_name'],
            last_name=self.cleaned_data['last_name'],
            password=self.cleaned_data['password'],
        )


class AddMemberForm(forms.Form):
    email = forms.EmailField(
        widget=forms.TextInput(
            attrs={'class': 'form-control', 'required': True, 'autofocus': True, 'type': 'email'}
        ),
    )
    role = forms.ChoiceField(
        choices=ProjectMember.ROLE_CHOICES,
        initial='member',
        widget=forms.Select(attrs={'class': 'form-select', 'required': True}),
    )

    def __init__(self, *args, project=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.project = project
        self._user = None

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        try:
            user = User.objects.get(email__iexact=email)
        except User.DoesNotExist as exc:
            raise forms.ValidationError('User not found.') from exc

        if self.project and (
            self.project.owner_id == user.id
            or self.project.members.filter(id=user.id).exists()
        ):
            raise forms.ValidationError('User is already a member of this project.')

        self._user = user
        return email

    def get_user(self):
        return self._user


class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ['name', 'description']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Project name'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Project description', 'rows': 4}),
        }


class TaskForm(forms.ModelForm):
    def __init__(self, *args, project=None, current_user=None, can_assign_any=False, **kwargs):
        super().__init__(*args, **kwargs)
        self.project = project
        self.current_user = current_user
        self.can_assign_any = can_assign_any

        if project is not None:
            queryset = project.members.order_by('email')
            if project.owner_id and not queryset.filter(id=project.owner_id).exists():
                queryset = User.objects.filter(id=project.owner_id) | queryset
                queryset = queryset.order_by('email')

            if can_assign_any:
                self.fields['assigned_to'].queryset = queryset.distinct()
            elif current_user is not None:
                self.fields['assigned_to'].queryset = queryset.filter(id=current_user.id)

    class Meta:
        model = Task
        fields = ['title', 'description', 'assigned_to', 'status', 'priority', 'due_date']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'assigned_to': forms.Select(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'priority': forms.Select(attrs={'class': 'form-control'}),
            'due_date': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
        }

    def clean_assigned_to(self):
        assigned_to = self.cleaned_data.get('assigned_to')

        if assigned_to is None or self.project is None:
            return assigned_to

        is_project_member = (
            self.project.owner_id == assigned_to.id
            or self.project.members.filter(id=assigned_to.id).exists()
        )
        if not is_project_member:
            raise forms.ValidationError('Assignee must be a member of this project.')

        if not self.can_assign_any and self.current_user and assigned_to != self.current_user:
            raise forms.ValidationError('Members can only assign tasks to themselves.')

        return assigned_to


class TaskCommentForm(forms.ModelForm):
    class Meta:
        model = TaskComment
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Add a comment...'}),
        }
