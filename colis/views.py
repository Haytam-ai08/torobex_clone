from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, Count, Q
from django.core.paginator import Paginator
from django.utils import timezone
from datetime import timedelta

from .models import Colis, Client, BonLivraison, Facture
from .forms import SignUpForm, ColisForm


def signup(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Compte créé avec succès, bienvenue !")
            return redirect('dashboard')
    else:
        form = SignUpForm()
    return render(request, 'colis/signup.html', {'form': form})


@login_required
def dashboard(request):
    qs = Colis.objects.filter(proprietaire=request.user)

    total_colis = qs.count()
    en_attente = qs.filter(statut='en_attente').count()
    livres = qs.filter(statut='livre').count()
    retournes = qs.filter(statut='retour').count()
    en_transit = qs.filter(statut='en_transit').count() + qs.filter(statut='ramasse').count()

    ca_total = qs.filter(statut='livre').aggregate(total=Sum('montant'))['total'] or 0

    derniers_colis = qs.order_by('-date_creation')[:8]

    context = {
        'total_colis': total_colis,
        'en_attente': en_attente,
        'livres': livres,
        'retournes': retournes,
        'en_transit': en_transit,
        'ca_total': ca_total,
        'derniers_colis': derniers_colis,
    }
    return render(request, 'colis/dashboard.html', context)


@login_required
def statistiques(request):
    qs = Colis.objects.filter(proprietaire=request.user)

    # répartition par statut, pour un graphe
    par_statut = qs.values('statut').annotate(total=Count('id')).order_by('-total')

    # répartition par ville (top 8)
    par_ville = qs.values('ville').annotate(total=Count('id')).order_by('-total')[:8]

    # évolution sur les 7 derniers jours
    aujourd_hui = timezone.now().date()
    labels_jours = []
    valeurs_jours = []
    for i in range(6, -1, -1):
        jour = aujourd_hui - timedelta(days=i)
        labels_jours.append(jour.strftime('%d/%m'))
        valeurs_jours.append(qs.filter(date_creation__date=jour).count())

    context = {
        'par_statut': list(par_statut),
        'par_ville': list(par_ville),
        'labels_jours': labels_jours,
        'valeurs_jours': valeurs_jours,
    }
    return render(request, 'colis/statistiques.html', context)


@login_required
def colis_list(request):
    qs = Colis.objects.filter(proprietaire=request.user).select_related('client')

    statut = request.GET.get('statut')
    recherche = request.GET.get('q')

    if statut:
        qs = qs.filter(statut=statut)
    if recherche:
        qs = qs.filter(
            Q(reference__icontains=recherche) |
            Q(client__nom__icontains=recherche) |
            Q(ville__icontains=recherche)
        )

    paginator = Paginator(qs, 15)
    page_obj = paginator.get_page(request.GET.get('page'))

    context = {
        'page_obj': page_obj,
        'statut_choices': Colis.STATUT_CHOICES,
        'statut_actuel': statut or '',
        'recherche': recherche or '',
    }
    return render(request, 'colis/colis_list.html', context)


@login_required
def colis_create(request):
    if request.method == 'POST':
        form = ColisForm(request.POST)
        if form.is_valid():
            client = Client.objects.create(
                nom=form.cleaned_data['client_nom'],
                telephone=form.cleaned_data['client_telephone'],
                ville=form.cleaned_data['ville'],
                adresse=form.cleaned_data['client_adresse'],
            )
            colis = form.save(commit=False)
            colis.client = client
            colis.proprietaire = request.user
            colis.save()
            messages.success(request, f"Colis {colis.reference} créé avec succès.")
            return redirect('colis_detail', pk=colis.pk)
    else:
        form = ColisForm()
    return render(request, 'colis/colis_form.html', {'form': form, 'titre': 'Nouveau Colis'})


@login_required
def colis_detail(request, pk):
    colis = get_object_or_404(Colis, pk=pk, proprietaire=request.user)
    return render(request, 'colis/colis_detail.html', {'colis': colis})


@login_required
def colis_update(request, pk):
    colis = get_object_or_404(Colis, pk=pk, proprietaire=request.user)
    if request.method == 'POST':
        form = ColisForm(request.POST, instance=colis)
        if form.is_valid():
            colis.client.nom = form.cleaned_data['client_nom']
            colis.client.telephone = form.cleaned_data['client_telephone']
            colis.client.adresse = form.cleaned_data['client_adresse']
            colis.client.save()
            form.save()
            messages.success(request, "Colis mis à jour.")
            return redirect('colis_detail', pk=colis.pk)
    else:
        form = ColisForm(instance=colis, initial={
            'client_nom': colis.client.nom,
            'client_telephone': colis.client.telephone,
            'client_adresse': colis.client.adresse,
        })
    return render(request, 'colis/colis_form.html', {'form': form, 'titre': f'Modifier {colis.reference}'})


@login_required
def colis_delete(request, pk):
    colis = get_object_or_404(Colis, pk=pk, proprietaire=request.user)
    if request.method == 'POST':
        colis.delete()
        messages.success(request, "Colis supprimé.")
        return redirect('colis_list')
    return render(request, 'colis/colis_confirm_delete.html', {'colis': colis})


@login_required
def ramassage(request):
    qs = Colis.objects.filter(proprietaire=request.user, statut='en_attente').select_related('client')
    if request.method == 'POST':
        ids = request.POST.getlist('colis_ids')
        Colis.objects.filter(id__in=ids, proprietaire=request.user).update(statut='ramasse')
        messages.success(request, f"{len(ids)} colis marqué(s) comme ramassé(s).")
        return redirect('ramassage')
    return render(request, 'colis/ramassage.html', {'colis_list': qs})


@login_required
def bons_livraison_list(request):
    qs = Colis.objects.filter(
        proprietaire=request.user,
        statut__in=['ramasse', 'en_transit', 'livre']
    ).select_related('client')
    return render(request, 'colis/bons_livraison_list.html', {'colis_list': qs})


@login_required
def bon_livraison_detail(request, pk):
    colis = get_object_or_404(Colis, pk=pk, proprietaire=request.user)
    bon, created = BonLivraison.objects.get_or_create(colis=colis)
    return render(request, 'colis/bon_livraison_detail.html', {'colis': colis, 'bon': bon})


@login_required
def bon_retour_list(request):
    qs = Colis.objects.filter(proprietaire=request.user, statut='retour').select_related('client')
    return render(request, 'colis/bon_retour_list.html', {'colis_list': qs})


@login_required
def factures_list(request):
    qs = Facture.objects.filter(proprietaire=request.user)
    return render(request, 'colis/factures_list.html', {'factures': qs})


@login_required
def facture_detail(request, pk):
    facture = get_object_or_404(Facture, pk=pk, proprietaire=request.user)
    return render(request, 'colis/facture_detail.html', {'facture': facture})
