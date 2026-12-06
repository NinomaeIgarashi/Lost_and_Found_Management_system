from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User
from django.utils import timezone

from .models import ClaimRequest, LostFoundItem


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        label='Username',
        widget=forms.TextInput(
            attrs={
                'id': 'id_username',
                'class': 'form-control',
                'placeholder': 'Enter your username',
                'autocomplete': 'username',
                'autofocus': True,
            }
        ),
    )
    password = forms.CharField(
        label='Password',
        strip=False,
        widget=forms.PasswordInput(
            attrs={
                'id': 'id_password',
                'class': 'form-control',
                'placeholder': 'Enter your password',
                'autocomplete': 'current-password',
            }
        ),
    )


class RegisterForm(UserCreationForm):
    username = forms.CharField(
        label='Username',
        max_length=150,
        widget=forms.TextInput(
            attrs={
                'id': 'id_username',
                'class': 'form-control',
                'placeholder': 'Choose a username',
                'autocomplete': 'username',
                'autofocus': True,
            }
        ),
    )
    first_name = forms.CharField(
        label='First Name',
        max_length=150,
        required=False,
        widget=forms.TextInput(
            attrs={
                'id': 'id_first_name',
                'class': 'form-control',
                'placeholder': 'First name (optional)',
            }
        ),
    )
    last_name = forms.CharField(
        label='Last Name',
        max_length=150,
        required=False,
        widget=forms.TextInput(
            attrs={
                'id': 'id_last_name',
                'class': 'form-control',
                'placeholder': 'Last name (optional)',
            }
        ),
    )
    email = forms.EmailField(
        label='UA Email Address',
        required=False,
        widget=forms.EmailInput(
            attrs={
                'id': 'id_email',
                'class': 'form-control',
                'placeholder': 'name@ua.edu.ph (optional)',
                'autocomplete': 'email',
            }
        ),
    )
    password1 = forms.CharField(
        label='Password',
        strip=False,
        widget=forms.PasswordInput(
            attrs={
                'id': 'id_password1',
                'class': 'form-control',
                'placeholder': 'Create a password',
                'autocomplete': 'new-password',
            }
        ),
    )
    password2 = forms.CharField(
        label='Confirm Password',
        strip=False,
        widget=forms.PasswordInput(
            attrs={
                'id': 'id_password2',
                'class': 'form-control',
                'placeholder': 'Re-enter your password',
                'autocomplete': 'new-password',
            }
        ),
    )

    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'password1', 'password2')


class LostFoundItemForm(forms.ModelForm):
    class Meta:
        model = LostFoundItem
        fields = [
            'title',
            'category',
            'report_type',
            'status',
            'location',
            'date_reported',
            'description',
            'verification_hint',
            'image',
        ]
        widgets = {
            'title': forms.TextInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'e.g. Black Leather Wallet, UA Student ID',
                }
            ),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'report_type': forms.Select(attrs={'class': 'form-select'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'location': forms.TextInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'e.g. UA Library, Main Canteen, Building A',
                }
            ),
            'date_reported': forms.DateInput(
                attrs={
                    'class': 'form-control',
                    'type': 'date',
                }
            ),
            'description': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'rows': 4,
                    'placeholder': 'Provide key details such as color, brand, and where the item was found or lost.',
                }
            ),
            'verification_hint': forms.TextInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'Question or detail only the real owner would know',
                }
            ),
            'image': forms.ClearableFileInput(
                attrs={
                    'class': 'form-control',
                    'accept': 'image/*',
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['category'].empty_label = 'Select a category'
        if not self.instance.pk:
            self.fields['date_reported'].initial = timezone.localdate()
            self.fields['status'].initial = LostFoundItem.STATUS_UNCLAIMED

    def clean_title(self):
        title = (self.cleaned_data.get('title') or '').strip()
        if len(title) < 3:
            raise forms.ValidationError('Item title must be at least 3 characters long.')
        return title

    def clean_location(self):
        location = (self.cleaned_data.get('location') or '').strip()
        if len(location) < 2:
            raise forms.ValidationError('Please enter a valid campus location.')
        return location

    def clean_date_reported(self):
        date_reported = self.cleaned_data.get('date_reported')
        if date_reported and date_reported > timezone.localdate():
            raise forms.ValidationError('Date reported cannot be in the future.')
        return date_reported

    def clean_description(self):
        description = (self.cleaned_data.get('description') or '').strip()
        if len(description) < 10:
            raise forms.ValidationError('Please provide at least 10 characters describing the item.')
        return description

    def clean_verification_hint(self):
        hint = (self.cleaned_data.get('verification_hint') or '').strip()
        if len(hint) < 5:
            raise forms.ValidationError('Verification hint must be at least 5 characters long.')
        return hint

    def clean_image(self):
        image = self.cleaned_data.get('image')
        if image and hasattr(image, 'size') and image.size > 5 * 1024 * 1024:
            raise forms.ValidationError('Image file size must not exceed 5 MB.')
        return image


class ClaimRequestForm(forms.ModelForm):
    class Meta:
        model = ClaimRequest
        fields = ['proof_description']
        labels = {
            'proof_description': 'Proof of Ownership',
        }
        widgets = {
            'proof_description': forms.Textarea(
                attrs={
                    'id': 'id_proof_description',
                    'class': 'form-control',
                    'rows': 3,
                    'placeholder': 'Answer the verification hint and describe distinguishing details to prove ownership...',
                }
            ),
        }

    def clean_proof_description(self):
        proof = (self.cleaned_data.get('proof_description') or '').strip()
        if len(proof) < 10:
            raise forms.ValidationError(
                'Please provide at least 10 characters explaining your proof of ownership.'
            )
        return proof
