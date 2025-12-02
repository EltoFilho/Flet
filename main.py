# main.py - ATUALIZADO COM BANCO DE DADOS
import flet as ft
from tela_login import mostrar_login
from sistema_notificacoes import iniciar_sistema_lembretes
from database import db  # ✅ Importa o banco de dados

def main(page: ft.Page):
    page.title = "Cuidador App"
    
    # ✅ Otimizações mobile extras
    page.window_width = 400
    page.window_height = 700
    page.scroll = "adaptive"
    page.padding = 10
    
    # ✅ Para evitar zoom em inputs no iOS
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.vertical_alignment =ft.MainAxisAlignment.CENTER
    
    # Dados compartilhados - AGORA CARREGADOS DO BANCO
    page.usuarios = db.buscar_usuarios()  # ✅ Carrega do banco
    page.tarefas = db.buscar_tarefas()    # ✅ Carrega do banco
    page.notificacoes = db.buscar_notificacoes()  # ✅ Carrega do banco
    
    # ✅ INICIA SISTEMA DE LEMBRETES AUTOMÁTICOS
    iniciar_sistema_lembretes(page)
    
    mostrar_login(page)

# Garante que a conexão será fechada ao sair
import atexit
atexit.register(db.fechar_conexao)

ft.app(target=main)