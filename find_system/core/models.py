from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse

class Category(models.Model):
    name = models.CharField(max_length=100, verbose_name="Nome")
    description = models.TextField(blank=True, verbose_name="Descrição")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Criado em")
    
    class Meta:
        verbose_name = "Categoria"
        verbose_name_plural = "Categorias"
        ordering = ['name']
    
    def __str__(self):
        return self.name

class Item(models.Model):
    STATUS_CHOICES = [
        ('LOST', 'Perdido'),
        ('FOUND', 'Encontrado'),
    ]
    
    title = models.CharField(max_length=200, verbose_name="Título")
    description = models.TextField(verbose_name="Descrição")
    category = models.ForeignKey(Category, on_delete=models.CASCADE, verbose_name="Categoria")
    status = models.CharField(max_length=5, choices=STATUS_CHOICES, verbose_name="Status")
    location_lost_found = models.CharField(max_length=300, verbose_name="Local")
    date_lost_found = models.DateField(verbose_name="Data")
    image = models.ImageField(upload_to='items/', blank=True, null=True, verbose_name="Imagem")
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Usuário")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Criado em")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Atualizado em")
    
    class Meta:
        verbose_name = "Item"
        verbose_name_plural = "Itens"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.title} - {self.get_status_display()}"
    
    def get_absolute_url(self):
        return reverse('item_detail', kwargs={'pk': self.pk})

class Match(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pendente'),
        ('CONFIRMED', 'Confirmado'),
        ('REJECTED', 'Rejeitado'),
    ]
    
    lost_item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name='lost_matches', verbose_name="Item Perdido")
    found_item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name='found_matches', verbose_name="Item Encontrado")
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDING', verbose_name="Status")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Criado em")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Atualizado em")
    
    class Meta:
        verbose_name = "Correspondência"
        verbose_name_plural = "Correspondências"
        ordering = ['-created_at']
        unique_together = ['lost_item', 'found_item']
    
    def __str__(self):
        return f"Match: {self.lost_item.title} <-> {self.found_item.title}"

# Estendendo o modelo User com informações adicionais
class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name="Usuário")
    phone = models.CharField(max_length=20, blank=True, verbose_name="Telefone")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Criado em")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Atualizado em")
    
    class Meta:
        verbose_name = "Perfil do Usuário"
        verbose_name_plural = "Perfis dos Usuários"
    
    def __str__(self):
        return f"Perfil de {self.user.username}"

