from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Place, Tag
from .forms import ReviewForm

def home(request):
    """
    Homepage con mappa, luogo del giorno e playlist Spotify.
    """
    # Luogo del giorno — quello con rating più alto
    place_of_the_day = Place.objects.filter(
        approved=True,
        average_rating__gt=0
    ).order_by('-average_rating').first()

    # Tutti i luoghi con coordinate per la mappa
    places_with_coords = Place.objects.filter(
        approved=True,
        latitude__isnull=False,
        longitude__isnull=False
    )

    # Prepara i dati per la mappa in formato JSON
    import json
    map_places = json.dumps([
        {
            'name': p.name,
            'city': p.city,
            'type': p.get_place_type_display(),
            'rating': float(p.average_rating),
            'lat': float(p.latitude),
            'lng': float(p.longitude),
            'url': f'/places/{p.pk}/',
            'chain_breaker': p.is_chain_breaker,
        }
        for p in places_with_coords
    ])

    return render(request, 'home.html', {
        'place_of_the_day': place_of_the_day,
        'map_places': map_places,
        'total_places': Place.objects.filter(approved=True).count(),
        'total_cities': Place.objects.filter(approved=True).values('city').distinct().count(),
    })

def place_list(request):
    """
    Lista di tutti i luoghi approvati.
    Permette di filtrare per città e tipo.
    """
    places = Place.objects.filter(approved=True)

    # Filtro per città
    city = request.GET.get('city')
    if city:
        places = places.filter(city__icontains=city)

    # Filtro per tipo
    place_type = request.GET.get('type')
    if place_type:
        places = places.filter(place_type=place_type)

    # Passa i tipi disponibili al template per il menu filtro
    place_types = Place.PLACE_TYPES

    return render(request, 'places/place_list.html', {
        'places': places,
        'place_types': place_types,
        'selected_city': city or '',
        'selected_type': place_type or '',
    })


def place_detail(request, pk):
    """
    Dettaglio di un singolo luogo con le sue recensioni.
    """
    place = get_object_or_404(Place, pk=pk, approved=True)
    reviews = place.reviews.all()
    form = ReviewForm()

    # Controlla se l'utente ha già recensito questo posto
    user_has_reviewed = False
    if request.user.is_authenticated:
        user_has_reviewed = place.reviews.filter(author=request.user).exists()

    return render(request, 'places/place_detail.html', {
        'place': place,
        'reviews': reviews,
        'form': form,
        'user_has_reviewed': user_has_reviewed,
    })


@login_required
def add_review(request, pk):
    """
    Aggiunge una recensione a un posto.
    Solo utenti loggati. Solo POST.
    """
    place = get_object_or_404(Place, pk=pk, approved=True)

    # Controlla che non abbia già recensito
    if place.reviews.filter(author=request.user).exists():
        messages.error(request, "Hai già lasciato una recensione per questo posto.")
        return redirect('places:place_detail', pk=pk)

    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.place = place
            review.author = request.user
            review.save()  # questo aggiorna automaticamente la media
            messages.success(request, "Recensione aggiunta.")
            return redirect('places:place_detail', pk=pk)

    # Se il form non è valido torna al dettaglio
    return redirect('places:place_detail', pk=pk)
# Create your views here.
@login_required
def suggest_place(request):
    """
    Form pubblico per segnalare un nuovo luogo.
    Viene salvato con approved=False — l'admin lo approva.
    """
    from .forms import PlaceSuggestForm

    if request.method == 'POST':
        form = PlaceSuggestForm(request.POST)
        if form.is_valid():
            place = form.save(commit=False)
            place.approved = False  # deve essere approvato dall'admin
            place.added_by = request.user
            place.save()
            messages.success(request, "Posto segnalato. L'admin lo esaminerà a breve.")
            return redirect('places:place_list')
    else:
        form = PlaceSuggestForm()

    return render(request, 'places/suggest_place.html', {'form': form})