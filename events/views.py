from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Event, EventRequest
from .forms import EventForm, EventRequestForm


def event_list(request):
    """
    Lista di tutti gli eventi attivi.
    """
    events = Event.objects.filter(is_active=True)

    city = request.GET.get('city')
    if city:
        events = events.filter(city__icontains=city)

    return render(request, 'events/event_list.html', {
        'events': events,
        'selected_city': city or '',
    })


def event_detail(request, pk):
    """
    Dettaglio evento.
    L'indirizzo è visibile solo se la richiesta è stata accettata.
    """
    event = get_object_or_404(Event, pk=pk, is_active=True)

    user_request = None
    can_request = False
    show_address = False

    if request.user.is_authenticated:
        # Controlla se l'utente ha già fatto una richiesta
        try:
            user_request = EventRequest.objects.get(event=event, user=request.user)
            show_address = user_request.status == 'accepted'
        except EventRequest.DoesNotExist:
            # Può fare richiesta solo se non è l'organizzatore e l'evento non è pieno
            can_request = (
                event.organizer != request.user and
                not event.is_full
            )

    form = EventRequestForm() if can_request else None

    return render(request, 'events/event_detail.html', {
        'event': event,
        'user_request': user_request,
        'can_request': can_request,
        'show_address': show_address,
        'form': form,
        'is_organizer': request.user == event.organizer if request.user.is_authenticated else False,
    })


@login_required
def event_create(request):
    """
    Crea un nuovo evento privato.
    """
    if request.method == 'POST':
        form = EventForm(request.POST)
        if form.is_valid():
            event = form.save(commit=False)
            event.organizer = request.user
            event.save()
            messages.success(request, "Evento creato. Ora aspetta le richieste.")
            return redirect('events:event_detail', pk=event.pk)
    else:
        form = EventForm()

    return render(request, 'events/event_create.html', {'form': form})


@login_required
def request_participation(request, pk):
    """
    Invia una richiesta di partecipazione.
    """
    event = get_object_or_404(Event, pk=pk, is_active=True)

    if event.organizer == request.user:
        messages.error(request, "Non puoi richiedere di partecipare al tuo stesso evento.")
        return redirect('events:event_detail', pk=pk)

    if EventRequest.objects.filter(event=event, user=request.user).exists():
        messages.error(request, "Hai già inviato una richiesta per questo evento.")
        return redirect('events:event_detail', pk=pk)

    if event.is_full:
        messages.error(request, "L'evento è al completo.")
        return redirect('events:event_detail', pk=pk)

    if request.method == 'POST':
        form = EventRequestForm(request.POST)
        if form.is_valid():
            event_request = form.save(commit=False)
            event_request.event = event
            event_request.user = request.user
            event_request.save()
            messages.success(request, "Richiesta inviata. Aspetta che l'organizzatore ti accetti.")
            return redirect('events:event_detail', pk=pk)

    return redirect('events:event_detail', pk=pk)


@login_required
def manage_requests(request, pk):
    """
    Pagina per l'organizzatore per gestire le richieste.
    """
    event = get_object_or_404(Event, pk=pk, organizer=request.user)
    requests = event.requests.all().order_by('status', '-created_at')

    return render(request, 'events/manage_requests.html', {
        'event': event,
        'requests': requests,
    })


@login_required
def accept_request(request, request_pk):
    """
    Accetta una richiesta — sblocca l'indirizzo per quell'utente.
    """
    event_request = get_object_or_404(
        EventRequest,
        pk=request_pk,
        event__organizer=request.user
    )
    event_request.status = 'accepted'
    event_request.save()
    messages.success(request, f"{event_request.user.username} accettato.")
    return redirect('events:manage_requests', pk=event_request.event.pk)


@login_required
def reject_request(request, request_pk):
    """
    Rifiuta una richiesta.
    """
    event_request = get_object_or_404(
        EventRequest,
        pk=request_pk,
        event__organizer=request.user
    )
    event_request.status = 'rejected'
    event_request.save()
    messages.success(request, f"{event_request.user.username} rifiutato.")
    return redirect('events:manage_requests', pk=event_request.event.pk)
# Create your views here.
