from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from .models import Porumbel, ImaginePorumbel, DocumentPorumbel


@login_required
def lista_porumbei(request):
    """Lista porumbeilor utilizatorului autentificat."""
    if not request.user.can_sell:
        messages.error(request, 'Nu ai permisiunea de a vedea această pagină.')
        return redirect('accounts:dashboard')

    porumbei = Porumbel.objects.filter(proprietar=request.user).prefetch_related('imagini', 'licitatii').order_by('-created_at')
    
    # Paginare
    paginator = Paginator(porumbei, 12)
    page = paginator.get_page(request.GET.get('pagina', 1))
    
    return render(request, 'porumbei/lista.html', {
        'porumbei': page,
        'total_porumbei': porumbei.count(),
    })


def detalii_porumbel(request, pk):
    porumbel = get_object_or_404(
        Porumbel.objects.select_related('proprietar').prefetch_related(
            'imagini', 'videouri', 'documente'
        ),
        pk=pk,
    )
    return render(request, 'porumbei/detalii.html', {'porumbel': porumbel})


@login_required
def adauga_porumbel(request):
    if not request.user.can_sell:
        messages.error(request, 'Nu ai permisiunea de a adăuga porumbei.')
        return redirect('accounts:dashboard')

    if request.method == 'POST':
        from .forms import PorumbelForm
        form = PorumbelForm(request.POST, request.FILES)
        if form.is_valid():
            porumbel = form.save(commit=False)
            porumbel.proprietar = request.user
            porumbel.save()

            # Procesare imagini multiple (din cleaned_data)
            fisiere = form.cleaned_data.get('imagini') or []
            for i, fisier in enumerate(fisiere):
                ImaginePorumbel.objects.create(
                    porumbel=porumbel,
                    imagine=fisier,
                    este_principala=(i == 0),
                )

            messages.success(request, 'Porumbel adăugat cu succes!')
            return redirect('porumbei:detalii', pk=porumbel.pk)
    else:
        from .forms import PorumbelForm
        form = PorumbelForm()

    return render(request, 'porumbei/adauga.html', {'form': form})


@login_required
def adauga_document(request, pk):
    """Adaugă un document la un porumbel existent."""
    porumbel = get_object_or_404(Porumbel, pk=pk, proprietar=request.user)

    if request.method == 'POST':
        from .forms import DocumentPorumbelForm
        form = DocumentPorumbelForm(request.POST, request.FILES)
        if form.is_valid():
            doc = form.save(commit=False)
            doc.porumbel = porumbel
            doc.save()
            messages.success(request, f'Document „{doc.titlu}" adăugat cu succes!')
            return redirect('porumbei:detalii', pk=porumbel.pk)
    else:
        from .forms import DocumentPorumbelForm
        form = DocumentPorumbelForm()

    return render(request, 'porumbei/adauga_document.html', {
        'form': form,
        'porumbel': porumbel,
    })


@login_required
def editeaza_porumbel(request, pk):
    porumbel = get_object_or_404(Porumbel, pk=pk, proprietar=request.user)

    if request.method == 'POST':
        from .forms import PorumbelForm
        form = PorumbelForm(request.POST, request.FILES, instance=porumbel)
        if form.is_valid():
            form.save()
            messages.success(request, 'Porumbel actualizat cu succes!')
            return redirect('porumbei:detalii', pk=porumbel.pk)
    else:
        from .forms import PorumbelForm
        form = PorumbelForm(instance=porumbel)

    return render(request, 'porumbei/adauga.html', {
        'form': form,
        'porumbel': porumbel,
        'edit_mode': True,
    })


@login_required
def sterge_porumbel(request, pk):
    porumbel = get_object_or_404(Porumbel, pk=pk, proprietar=request.user)

    if request.method == 'POST':
        porumbel.delete()
        messages.success(request, 'Porumbel șters cu succes.')
        return redirect('porumbei:lista')

    return render(request, 'porumbei/sterge.html', {
        'porumbel': porumbel,
    })


@login_required
def sterge_document(request, pk, doc_pk):
    """Șterge un document al porumbelului."""
    porumbel = get_object_or_404(Porumbel, pk=pk, proprietar=request.user)
    doc = get_object_or_404(DocumentPorumbel, pk=doc_pk, porumbel=porumbel)

    if request.method == 'POST':
        doc.fisier.delete(save=False)
        doc.delete()
        messages.success(request, 'Document șters.')

    return redirect('porumbei:detalii', pk=porumbel.pk)
