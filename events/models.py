from django.db import models
from django.contrib.auth.models import User


class Event(models.Model):
    """
    Festa privata o evento underground.
    L'indirizzo è nascosto finché l'organizzatore non accetta la richiesta.
    """

    organizer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='organized_events'
    )

    title = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    date = models.DateTimeField()

    # Indirizzo completo — visibile SOLO agli accettati
    address = models.CharField(max_length=200)

    # Info pubbliche (visibili a tutti)
    city = models.CharField(max_length=100)
    max_participants = models.PositiveIntegerField(null=True, blank=True)

    # Requisiti opzionali (età, contributo, genere musicale...)
    requirements = models.TextField(blank=True)

    # Costo eventuale
    contribution = models.CharField(max_length=100, blank=True)

    # Evento attivo o chiuso
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} — {self.city} ({self.date.strftime('%d/%m/%Y')})"

    @property
    def accepted_count(self):
        return self.requests.filter(status='accepted').count()

    @property
    def is_full(self):
        if self.max_participants is None:
            return False
        return self.accepted_count >= self.max_participants

    class Meta:
        ordering = ['date']


class EventRequest(models.Model):
    """
    Richiesta di partecipazione a un evento.
    Solo se accettata, l'utente vede l'indirizzo.
    """

    STATUS_CHOICES = [
        ('pending', 'In attesa'),
        ('accepted', 'Accettata'),
        ('rejected', 'Rifiutata'),
    ]

    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE,
        related_name='requests'
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='event_requests'
    )

    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='pending'
    )

    # Messaggio opzionale dell'utente all'organizzatore
    message = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username} → {self.event.title} ({self.status})"

    class Meta:
        # Un utente può fare una sola richiesta per evento
        unique_together = ['event', 'user']
        ordering = ['-created_at']
