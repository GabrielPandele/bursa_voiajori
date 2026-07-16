from django.contrib import admin
from .models import Licitatie, Oferta, Watchlist
from notifications.services import notifica, notifica_bulk
from notifications.models import Notificare
from accounts.models import User


class OfertaInline(admin.TabularInline):
    model = Oferta
    extra = 0
    readonly_fields = ('bidder', 'suma', 'created_at')


@admin.register(Licitatie)
class LicitatieAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'porumbel', 'vanzator', 'pret_start',
        'pret_curent', 'status', 'rezultate_aprobate', 'start_time', 'end_time',
    )
    list_filter = ('status', 'rezultate_aprobate')
    list_editable = ('status', 'rezultate_aprobate')
    search_fields = ('porumbel__serie_inel', 'vanzator__username')
    inlines = [OfertaInline]
    actions = ['aproba_licitatii', 'anuleaza_licitatii', 'aproba_rezultate']

    @admin.action(description='Aprobă licitațiile selectate (Activează)')
    def aproba_licitatii(self, request, queryset):
        from django.utils import timezone
        now = timezone.now()
        pending = list(queryset.filter(status=Licitatie.Status.PENDING))
        count = 0
        for lic in pending:
            lic.status = Licitatie.Status.ACTIVA
            # Dacă start_time e în viitor, îl setăm pe acum
            if lic.start_time > now:
                lic.start_time = now
            lic.save(update_fields=['status', 'start_time', 'updated_at'])
            count += 1

        # Notificări in-site pentru fiecare licitație aprobată
        for lic in pending:
            # Notifică vânzătorul
            notifica(
                lic.vanzator,
                Notificare.Tip.LICITATIE_APROBATA,
                f'Licitația ta a fost aprobată!',
                mesaj=f'{lic.porumbel.serie_inel} – Preț pornire: {lic.pret_start} RON',
                url=f'/licitatii/{lic.pk}/',
            )
            # Notifică toți ceilalți useri
            notifica_bulk(
                User.objects.filter(is_active=True),
                Notificare.Tip.LICITATIE_APROBATA,
                f'Licitație nouă activă: {lic.porumbel.serie_inel}',
                mesaj=f'Preț pornire: {lic.pret_start} RON. Licitează acum!',
                url=f'/licitatii/{lic.pk}/',
                exclude_user=lic.vanzator,
            )
        self.message_user(request, f'{count} licitații aprobate și activate.')

    @admin.action(description='Anulează licitațiile selectate')
    def anuleaza_licitatii(self, request, queryset):
        to_cancel = list(queryset.exclude(status=Licitatie.Status.FINALIZATA))
        count = queryset.exclude(status=Licitatie.Status.FINALIZATA).update(
            status=Licitatie.Status.ANULATA
        )
        # Notificări: watchlist + bidderi
        for lic in to_cancel:
            # Notify bidders + watchlist users
            bidder_ids = lic.oferte.values_list('bidder_id', flat=True).distinct()
            watcher_ids = lic.urmaritori.values_list('user_id', flat=True)
            user_ids = set(bidder_ids) | set(watcher_ids)
            if user_ids:
                notifica_bulk(
                    User.objects.filter(pk__in=user_ids),
                    Notificare.Tip.LICITATIE_ANULATA,
                    f'Licitație anulată: {lic.porumbel.serie_inel}',
                    mesaj='Licitația a fost anulată de administrator.',
                    url=f'/licitatii/{lic.pk}/',
                )
        self.message_user(request, f'{count} licitații anulate.')

    @admin.action(description='Aprobă rezultatele (deblochează identitatea ofertanților)')
    def aproba_rezultate(self, request, queryset):
        finalizate = list(queryset.filter(
            status=Licitatie.Status.FINALIZATA,
            rezultate_aprobate=False,
        ))
        count = 0
        for lic in finalizate:
            lic.rezultate_aprobate = True
            lic.save(update_fields=['rezultate_aprobate', 'updated_at'])
            # Notifică vânzătorul
            notifica(
                lic.vanzator,
                Notificare.Tip.GENERAL,
                f'Rezultate aprobate: {lic.porumbel.serie_inel}',
                mesaj='Poți vedea acum cine a licitat. Contactează câștigătorul!',
                url=f'/licitatii/{lic.pk}/',
            )
            count += 1
        self.message_user(request, f'{count} licitații cu rezultate aprobate.')


@admin.register(Oferta)
class OfertaAdmin(admin.ModelAdmin):
    list_display = ('id', 'licitatie', 'bidder', 'suma', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('bidder__username',)


@admin.register(Watchlist)
class WatchlistAdmin(admin.ModelAdmin):
    list_display = ('user', 'licitatie', 'added_at')
