from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Count
from django.core.paginator import Paginator
from django.http import JsonResponse
from .forms import CustomUserCreationForm, CustomAuthenticationForm, UserUpdateForm, UserProfileUpdateForm, ItemForm, CategoryForm
from .models import Item, Category, UserProfile, Match
from django.contrib.auth.models import User

def home(request):
    """Página inicial com estatísticas e itens recentes"""
    recent_items = Item.objects.all().order_by('-created_at')[:6]
    categories = Category.objects.all()
    
    # Estatísticas
    total_items = Item.objects.count()
    lost_items = Item.objects.filter(status='LOST').count()
    found_items = Item.objects.filter(status='FOUND').count()
    matches = Match.objects.filter(status='CONFIRMED').count()
    
    context = {
        'recent_items': recent_items,
        'categories': categories,
        'total_items': total_items,
        'lost_items': lost_items,
        'found_items': found_items,
        'matches': matches,
    }
    return render(request, 'core/home.html', context)

def register_view(request):
    """Registro de usuário"""
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            username = form.cleaned_data.get('username')
            messages.success(request, f'Conta criada para {username}! Você pode fazer login agora.')
            return redirect('login')
    else:
        form = CustomUserCreationForm()
    return render(request, 'registration/register.html', {'form': form})

def login_view(request):
    """Login de usuário"""
    if request.method == 'POST':
        form = CustomAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.info(request, f'Você está logado como {username}.')
                return redirect('home')
            else:
                messages.error(request, 'Nome de usuário ou senha inválidos.')
        else:
            messages.error(request, 'Nome de usuário ou senha inválidos.')
    else:
        form = CustomAuthenticationForm()
    return render(request, 'registration/login.html', {'form': form})

def logout_view(request):
    """Logout de usuário"""
    logout(request)
    messages.info(request, 'Você foi desconectado com sucesso.')
    return redirect('home')

@login_required
def profile_view(request):
    """Visualizar perfil do usuário"""
    try:
        profile = request.user.userprofile
    except UserProfile.DoesNotExist:
        profile = UserProfile.objects.create(user=request.user)
    
    user_items = Item.objects.filter(user=request.user).order_by('-created_at')
    
    context = {
        'profile': profile,
        'user_items': user_items,
    }
    return render(request, 'core/profile.html', context)

@login_required
def profile_edit(request):
    """Editar perfil do usuário"""
    try:
        profile = request.user.userprofile
    except UserProfile.DoesNotExist:
        profile = UserProfile.objects.create(user=request.user)
    
    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = UserProfileUpdateForm(request.POST, instance=profile)
        
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Seu perfil foi atualizado com sucesso!')
            return redirect('profile')
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = UserProfileUpdateForm(instance=profile)
    
    context = {
        'user_form': user_form,
        'profile_form': profile_form,
    }
    return render(request, 'core/profile_edit.html', context)

def items_list(request):
    """Lista de itens com filtros"""
    items = Item.objects.all().order_by('-created_at')
    categories = Category.objects.all()
    
    # Filtros
    status_filter = request.GET.get('status')
    category_filter = request.GET.get('category')
    search_query = request.GET.get('search')
    
    if status_filter:
        items = items.filter(status=status_filter)
    
    if category_filter:
        items = items.filter(category_id=category_filter)
    
    if search_query:
        items = items.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(location_lost_found__icontains=search_query)
        )
    
    # Paginação
    paginator = Paginator(items, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'categories': categories,
        'current_status': status_filter,
        'current_category': int(category_filter) if category_filter else None,
        'search_query': search_query,
    }
    return render(request, 'core/items_list.html', context)

def item_detail(request, pk):
    """Detalhes do item"""
    item = get_object_or_404(Item, pk=pk)
    
    # Sugestões de itens relacionados
    related_items = Item.objects.filter(
        category=item.category
    ).exclude(pk=item.pk).exclude(status=item.status)[:4]
    
    context = {
        'item': item,
        'related_items': related_items,
    }
    return render(request, 'core/item_detail.html', context)

@login_required
def item_create(request):
    """Criar novo item"""
    if request.method == 'POST':
        form = ItemForm(request.POST, request.FILES)
        if form.is_valid():
            item = form.save(commit=False)
            item.user = request.user
            item.save()
            messages.success(request, 'Item cadastrado com sucesso!')
            return redirect('item_detail', pk=item.pk)
    else:
        form = ItemForm()
    
    return render(request, 'core/item_form.html', {'form': form, 'title': 'Cadastrar Item'})

@login_required
def item_edit(request, pk):
    """Editar item"""
    item = get_object_or_404(Item, pk=pk, user=request.user)
    
    if request.method == 'POST':
        form = ItemForm(request.POST, request.FILES, instance=item)
        if form.is_valid():
            form.save()
            messages.success(request, 'Item atualizado com sucesso!')
            return redirect('item_detail', pk=item.pk)
    else:
        form = ItemForm(instance=item)
    
    return render(request, 'core/item_form.html', {'form': form, 'title': 'Editar Item', 'item': item})

@login_required
def item_delete(request, pk):
    """Excluir item"""
    item = get_object_or_404(Item, pk=pk, user=request.user)
    
    if request.method == 'POST':
        item.delete()
        messages.success(request, 'Item excluído com sucesso!')
        return redirect('items_list')
    
    return render(request, 'core/item_confirm_delete.html', {'item': item})

@login_required
def dashboard(request):
    """Dashboard do usuário"""
    user_items = Item.objects.filter(user=request.user)
    user_lost_items = user_items.filter(status='LOST')
    user_found_items = user_items.filter(status='FOUND')
    
    # Estatísticas do usuário
    total_user_items = user_items.count()
    total_lost = user_lost_items.count()
    total_found = user_found_items.count()
    
    context = {
        'total_user_items': total_user_items,
        'total_lost': total_lost,
        'total_found': total_found,
        'recent_items': user_items.order_by('-created_at')[:5],
    }
    return render(request, 'core/dashboard.html', context)

