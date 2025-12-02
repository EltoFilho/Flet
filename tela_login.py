# tela_login.py - ATUALIZADO
import flet as ft
from sistema_notificacoes import adicionar_notificacao
from database import db  # ✅ Importa o banco de dados

def mostrar_login(page: ft.Page):
    email = ft.TextField(label="E-mail", width=320)
    senha = ft.TextField(label="Senha", password=True, can_reveal_password=True, width=320)
    erro = ft.Text("", color=ft.Colors.RED, size=14)

    def fazer_login(e):
        # ✅ USA O BANCO DE DADOS PARA VERIFICAR LOGIN
        usuario = db.verificar_login(email.value, senha.value)
        
        if usuario:
            # ✅ NOTIFICAÇÃO DE LOGIN BEM-SUCEDIDO
            adicionar_notificacao(
                page,
                tipo="sistema",
                mensagem="Login realizado com sucesso!",
                usuario_destino=usuario["email"]
            )
            
            page.snack_bar = ft.SnackBar(
                ft.Text(f"Bem-vindo, {usuario['nome']}!"),
                open=True,
                bgcolor=ft.Colors.GREEN
            )
            page.update()
            
            # Redireciona conforme o tipo de usuário
            if usuario["tipo"] == "cuidador":
                from dashboard_cuidador import mostrar_dashboard
                mostrar_dashboard(page, usuario)
            else:  # idoso
                from tela_idoso import mostrar_tela_idoso
                mostrar_tela_idoso(page, usuario)
        else:
            erro.value = "E-mail ou senha inválidos."
            page.update()

    def ir_para_cadastro(e):
        from tela_cadastro import mostrar_cadastro
        mostrar_cadastro(page)

    page.clean()
    page.add(
        ft.Column([
            ft.Text("Login", size=26, weight="bold"),
            ft.Divider(height=20),
            email,
            senha,
            erro,
            ft.ElevatedButton("Entrar", width=320, on_click=fazer_login),
            ft.TextButton("Criar conta", on_click=ir_para_cadastro)
        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=15)
    )