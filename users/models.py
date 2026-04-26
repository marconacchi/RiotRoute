from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver


class Badge(models.Model):
    """
    Badge disponibili nel sistema.
    Alcuni vengono assegnati automaticamente, altri dall'admin.
    """
    BADGE_TYPES = [
        ('pillar_of_the_pit', 'PILLAR OF THE PIT'),
        ('chain_scout', 'CHAIN SCOUT'),
        ('chain_breaker_voter', 'CHAIN BREAKER'),
        ('no_show', 'NO-SHOW'),
    ]

    name = models.CharField(max_length=50, choices=BADGE_TYPES, unique=True)
    description = models.TextField()
    # True = assegnato automaticamente dal sistema
    # False = assegnato manualmente dall'admin
    is_automatic = models.BooleanField(default=True)

    def __str__(self):
        return self.get_name_display()


class UserBadge(models.Model):
    """
    Relazione tra utente e badge — tiene traccia di quando è stato assegnato.
    """
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='badges'
    )
    badge = models.ForeignKey(
        Badge,
        on_delete=models.CASCADE,
        related_name='users'
    )
    assigned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['user', 'badge']
        ordering = ['-assigned_at']

    def __str__(self):
        return f"{self.user.username} — {self.badge.get_name_display()}"


class Profile(models.Model):
    """
    Estende il modello User di Django con info extra.
    """
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile'
    )
    bio = models.TextField(blank=True)
    link_1 = models.URLField(blank=True, verbose_name="Link 1")
    link_2 = models.URLField(blank=True, verbose_name="Link 2")
    link_3 = models.URLField(blank=True, verbose_name="Link 3")
    city = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Profilo di {self.user.username}"

    def check_and_assign_badges(self):
        """
        Controlla se l'utente ha raggiunto le soglie per i badge automatici
        e li assegna se non li ha già.
        """
        review_count = self.user.reviews.count()
        places_added = self.user.places_added.filter(approved=True).count()

        # PILLAR OF THE PIT — 5 recensioni
        if review_count >= 5:
            self._assign_badge('pillar_of_the_pit')

        # CHAIN SCOUT — 3 luoghi approvati aggiunti
        if places_added >= 3:
            self._assign_badge('chain_scout')

        # CHAIN BREAKER VOTER — ha recensito almeno 10 luoghi
        if review_count >= 10:
            self._assign_badge('chain_breaker_voter')

    def _assign_badge(self, badge_name):
        """
        Assegna un badge se esiste e l'utente non lo ha già.
        """
        try:
            badge = Badge.objects.get(name=badge_name)
            UserBadge.objects.get_or_create(user=self.user, badge=badge)
        except Badge.DoesNotExist:
            pass


@receiver(post_save, sender=User)
def create_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)


@receiver(post_save, sender=User)
def save_profile(sender, instance, **kwargs):
    instance.profile.save()