from django.contrib import admin
from django.utils.html import format_html
from .models import Place, Tag, Review


class ReviewInline(admin.TabularInline):
    model = Review
    extra = 0
    readonly_fields = ('author', 'rating', 'text', 'created_at')
    can_delete = True


class TagInline(admin.TabularInline):
    model = Place.tags.through
    extra = 0
    verbose_name = "Tag"
    verbose_name_plural = "Tag"


def approva_luoghi(modeladmin, request, queryset):
    queryset.update(approved=True)
approva_luoghi.short_description = "✓ Approva luoghi selezionati"

def disapprova_luoghi(modeladmin, request, queryset):
    queryset.update(approved=False)
disapprova_luoghi.short_description = "✗ Disapprova luoghi selezionati"


@admin.register(Place)
class PlaceAdmin(admin.ModelAdmin):
    list_display = ('name', 'city', 'place_type', 'rating_display', 'chain_breaker_display', 'approved', 'added_by', 'created_at')
    list_filter = ('approved', 'place_type', 'city')
    search_fields = ('name', 'city', 'description')
    list_editable = ('approved',)
    ordering = ('-created_at',)
    actions = [approva_luoghi, disapprova_luoghi]
    inlines = [ReviewInline, TagInline]
    readonly_fields = ('average_rating', 'created_at')

    fieldsets = (
    ('Info base', {
        'fields': ('name', 'place_type', 'city', 'address', 'contact')
    }),
    ('Descrizione', {
        'fields': ('description',)
    }),
    ('Mappa', {
        'fields': ('latitude', 'longitude'),
        'description': 'Coordinate GPS del posto. Cercale su Google Maps — tasto destro sul posto → copia coordinate.'
    }),
    ('Stato', {
        'fields': ('approved', 'added_by', 'average_rating', 'created_at')
    }),
)

    def rating_display(self, obj):
        if obj.average_rating:
            return format_html(
                '<strong style="color:#ff6a00">{}/6</strong>',
                obj.average_rating
            )
        return '—'
    rating_display.short_description = 'Rating'

    def chain_breaker_display(self, obj):
        if obj.is_chain_breaker:
            return format_html('<span style="color:#ff6a00">⛓ CHAIN BREAKER</span>')
        return ''
    chain_breaker_display.short_description = 'Badge'


def approva_tag(modeladmin, request, queryset):
    queryset.update(approved=True)
approva_tag.short_description = "✓ Approva tag selezionati"

def disapprova_tag(modeladmin, request, queryset):
    queryset.update(approved=False)
disapprova_tag.short_description = "✗ Disapprova tag selezionati"


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ('name', 'approved', 'created_at')
    list_filter = ('approved',)
    list_editable = ('approved',)
    search_fields = ('name',)
    actions = [approva_tag, disapprova_tag]


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('author', 'place', 'rating_display', 'text_preview', 'created_at')
    list_filter = ('rating',)
    search_fields = ('author__username', 'place__name', 'text')
    readonly_fields = ('author', 'place', 'rating', 'text', 'created_at')

    def rating_display(self, obj):
        return format_html(
            '<strong style="color:#ff6a00">{}/6 ⛓</strong>',
            obj.rating
        )
    rating_display.short_description = 'Voto'

    def text_preview(self, obj):
        if obj.text:
            return obj.text[:60] + '...' if len(obj.text) > 60 else obj.text
        return '—'
    text_preview.short_description = 'Testo'