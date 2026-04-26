from django import forms
from .models import Review, Place


class ReviewForm(forms.ModelForm):
    rating = forms.ChoiceField(
        choices=[(i, f"{i} {'⛓' * i}") for i in range(1, 7)],
        widget=forms.RadioSelect,
        label="Voto (catene spezzate)"
    )

    class Meta:
        model = Review
        fields = ['rating', 'text']
        widgets = {
            'text': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Dicci com\'è davvero. Niente filtri.',
            }),
        }
        labels = {
            'text': 'La tua recensione',
        }


class PlaceSuggestForm(forms.ModelForm):
    """
    Form pubblico per segnalare un nuovo luogo.
    Va in approvazione — l'admin decide se pubblicarlo.
    """
    class Meta:
        model = Place
        fields = ['name', 'place_type', 'city', 'address', 'description', 'contact']
        widgets = {
            'description': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Descrivi il posto. Atmosfera, cosa succede, perché vale la pena.',
            }),
            'address': forms.TextInput(attrs={
                'placeholder': 'Via, numero civico o zona',
            }),
            'contact': forms.TextInput(attrs={
                'placeholder': 'Email, Instagram, sito...',
            }),
        }
        labels = {
            'name': 'Nome del posto',
            'place_type': 'Tipo',
            'city': 'Città',
            'address': 'Indirizzo (opzionale)',
            'description': 'Descrizione',
            'contact': 'Contatto (opzionale)',
        }