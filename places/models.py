from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator


class Tag(models.Model):
    """
    Tag che descrive l'atmosfera di un posto.
    Es: "DIY", "Fonico top", "Bagni infernali"
    """
    name = models.CharField(max_length=50, unique=True)
    approved = models.BooleanField(default=False)  # l'admin deve approvare
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['name']


class Place(models.Model):
    """
    Un luogo underground: sala prove, locale, centro sociale, ecc.
    """

    # Tipi di luogo (come da PDF)
    PLACE_TYPES = [
        ('sala_prove', 'Sala prove'),
        ('locale', 'Locale / Bar con live'),
        ('centro_sociale', 'Centro sociale'),
        ('diy', 'Spazio DIY (garage, scantinato, rooftop)'),
        ('altro', 'Altro'),
    ]

    name = models.CharField(max_length=100)
    place_type = models.CharField(max_length=20, choices=PLACE_TYPES)
    city = models.CharField(max_length=100)
    address = models.CharField(max_length=200, blank=True)
    description = models.TextField(blank=True)
    contact = models.CharField(max_length=200, blank=True)  # mail o social
    # Coordinate per la mappa — opzionali, si aggiungono dopo
    latitude = models.DecimalField(
    max_digits=9, decimal_places=6,
    null=True, blank=True,
    verbose_name="Latitudine"
    )
    longitude = models.DecimalField(
    max_digits=9, decimal_places=6,
    null=True, blank=True,
    verbose_name="Longitudine"
    )
    tags = models.ManyToManyField(Tag, blank=True)


    # Moderazione: un posto deve essere approvato dall'admin prima di apparire
    approved = models.BooleanField(default=False)

    # Chi ha aggiunto il posto
    added_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='places_added'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    # Media voti — aggiornata automaticamente ad ogni nuova recensione
    average_rating = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        default=0
    )

    def __str__(self):
        return f"{self.name} ({self.city})"

    @property
    def is_chain_breaker(self):
        """
        Badge speciale: il posto è iconico se la media è >= 5.5
        """
        return self.average_rating >= 5.5

    def update_average_rating(self):
        """
        Ricalcola la media dei voti e salva.
        Chiamato ogni volta che viene aggiunta una recensione.
        """
        reviews = self.reviews.all()
        if reviews.exists():
            total = sum(r.rating for r in reviews)
            self.average_rating = total / reviews.count()
        else:
            self.average_rating = 0
        self.save()

    class Meta:
        ordering = ['-average_rating', 'name']


class Review(models.Model):
    """
    Recensione in stile fanzine: voto a catene spezzate (1-6) + testo libero.
    """
    place = models.ForeignKey(
        Place,
        on_delete=models.CASCADE,
        related_name='reviews'
    )
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='reviews'
    )

    # Voto da 1 a 6 catene spezzate
    rating = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(6)]
    )

    # Testo libero, stile fanzine
    text = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.author.username} → {self.place.name} ({self.rating}/6)"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        self.place.update_average_rating()
    # Controlla se l'autore ha sbloccato nuovi badge
        self.author.profile.check_and_assign_badges()

    class Meta:
        # Un utente può recensire un posto una sola volta
        unique_together = ['place', 'author']
        ordering = ['-created_at']