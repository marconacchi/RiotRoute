from django import forms
from .models import Event, EventRequest


class EventForm(forms.ModelForm):
    """
    Form per creare un evento privato.
    """
    date = forms.DateTimeField(
        widget=forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        label="Data e orario"
    )

    class Meta:
        model = Event
        fields = [
            'title', 'description', 'date', 'city',
            'address', 'max_participants', 'requirements', 'contribution'
        ]
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Di cosa si tratta. Genere musicale, atmosfera, vibe.'}),
            'requirements': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Età minima, contributo spese, dress code... o niente.'}),
            'contribution': forms.TextInput(attrs={'placeholder': 'Es: 5€, offerta libera, gratis'}),
            'address': forms.TextInput(attrs={'placeholder': 'Indirizzo completo — visibile solo agli accettati'}),
        }
        labels = {
            'title': 'Titolo',
            'description': 'Descrizione',
            'city': 'Città',
            'address': 'Indirizzo (segreto)',
            'max_participants': 'Max partecipanti (opzionale)',
            'requirements': 'Requisiti (opzionale)',
            'contribution': 'Contributo (opzionale)',
        }


class EventRequestForm(forms.ModelForm):
    """
    Form per richiedere di partecipare a un evento.
    """
    class Meta:
        model = EventRequest
        fields = ['message']
        widgets = {
            'message': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Presentati all\'organizzatore. Facoltativo ma consigliato.',
            }),
        }
        labels = {
            'message': 'Messaggio (opzionale)',
        }