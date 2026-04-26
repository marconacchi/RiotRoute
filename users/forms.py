from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Profile


class RegisterForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        label="Email",
        help_text="Inserisci una email valida — ti servirà per recuperare l'account."
    )

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

    def clean_email(self):
        email = self.cleaned_data.get('email')

        # Controlla che l'email non sia già usata
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("Questa email è già registrata.")

        # Controlla che il dominio abbia almeno un punto dopo la @
        domain = email.split('@')[-1]
        if '.' not in domain:
            raise forms.ValidationError("Inserisci un'email valida.")

        # Blocca domini usa e getta comuni
        banned_domains = [
            'mailinator.com', 'tempmail.com', 'guerrillamail.com',
            'throwam.com', 'yopmail.com', 'sharklasers.com',
            'trashmail.com', 'fakeinbox.com', 'maildrop.cc',
        ]
        if domain.lower() in banned_domains:
            raise forms.ValidationError("Email temporanee non accettate.")

        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['bio', 'city', 'link_1', 'link_2', 'link_3']
        widgets = {
            'bio': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Band, città, vibe. Dicci chi sei.',
            }),
        }
        labels = {
            'bio': 'Bio',
            'city': 'Città',
            'link_1': 'Link 1 (SoundCloud, Bandcamp...)',
            'link_2': 'Link 2',
            'link_3': 'Link 3',
        }