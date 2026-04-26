from django.contrib import admin
from django.utils.html import format_html
from .models import Event, EventRequest


class EventRequestInline(admin.TabularInline):
    model = EventRequest
    extra = 0
    readonly_fields = ('user', 'message', 'created_at')
    fields = ('user', 'status', 'message', 'created_at')


def chiudi_eventi(modeladmin, request, queryset):
    queryset.update(is_active=False)
chiudi_eventi.short_description = "✗ Chiudi eventi selezionati"

def apri_eventi(modeladmin, request, queryset):
    queryset.update(is_active=True)
apri_eventi.short_description = "✓ Riapri eventi selezionati"


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('title', 'organizer', 'city', 'date', 'partecipanti_display', 'is_active')
    list_filter = ('is_active', 'city')
    search_fields = ('title', 'organizer__username', 'city')
    list_editable = ('is_active',)
    ordering = ('date',)
    readonly_fields = ('created_at',)
    actions = [chiudi_eventi, apri_eventi]
    inlines = [EventRequestInline]

    fieldsets = (
        ('Info evento', {
            'fields': ('title', 'description', 'organizer', 'date', 'city')
        }),
        ('Dettagli', {
            'fields': ('address', 'max_participants', 'requirements', 'contribution')
        }),
        ('Stato', {
            'fields': ('is_active', 'created_at')
        }),
    )

    def partecipanti_display(self, obj):
        accepted = obj.accepted_count
        total = obj.max_participants
        if total:
            return format_html('{}/{}', accepted, total)
        return format_html('{}', accepted)
    partecipanti_display.short_description = 'Partecipanti'


@admin.register(EventRequest)
class EventRequestAdmin(admin.ModelAdmin):
    list_display = ('user', 'event', 'status_display', 'created_at')
    list_filter = ('status',)
    search_fields = ('user__username', 'event__title')
    list_editable = ()
    readonly_fields = ('user', 'event', 'message', 'created_at')

    def status_display(self, obj):
        colors = {
            'pending': '#e8870a',
            'accepted': '#00cc66',
            'rejected': '#cc2200',
        }
        color = colors.get(obj.status, '#ffffff')
        return format_html(
            '<strong style="color:{}">{}</strong>',
            color,
            obj.get_status_display()
        )
    status_display.short_description = 'Stato'