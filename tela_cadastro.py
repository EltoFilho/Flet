# tela_cadastro.py - VERSÃO SIMPLIFICADA E FUNCIONAL
import flet as ft
from database import db

def mostrar_cadastro(page: ft.Page):
    # Campos do formulário
    nome = ft.TextField(label="Nome", width=320)
    sobrenome = ft.TextField(label="Sobrenome", width=320)
    email = ft.TextField(label="E-mail", width=320)
    senha = ft.TextField(label="Senha", password=True, can_reveal_password=True, width=320)
    confirmar = ft.TextField(label="Confirmar senha", password=True, can_reveal_password=True, width=320)
    
    # Campos opcionais
    telefone = ft.TextField(label="Telefone", width=320, hint_text="(00) 00000-0000")
    endereco = ft.TextField(label="Endereço ", width=320, multiline=True, max_lines=2)
    data_nascimento = ft.TextField(label="Data de nascimento ", width=320, hint_text="DD/MM/AAAA")
    
    # Tipo de usuário
    tipo_usuario = ft.Dropdown(
        label="Tipo de usuário *",
        width=320,
        options=[
            ft.dropdown.Option("cuidador", "Cuidador"),
            ft.dropdown.Option("idoso", "Idoso"),
        ],
        value="cuidador"
    )
    
    erro = ft.Text("", color=ft.Colors.RED, size=14)

    def cadastrar(e):
        # Coleta valores
        n = nome.value.strip()
        s_nome = sobrenome.value.strip()
        em = email.value.strip()
        s = senha.value
        c = confirmar.value
        tipo = tipo_usuario.value
        
        # Limpa erro
        erro.value = ""
        
        # Validação básica
        if not n or not s_nome or not em or not s or not c or not tipo:
            erro.value = "Todos os campos obrigatórios (*) devem ser preenchidos."
            page.update()
            return
        
        if s != c:
            erro.value = "As senhas não coincidem."
            page.update()
            return
        
        if "@" not in em or "." not in em:
            erro.value = "E-mail inválido."
            page.update()
            return
        
        # Verifica se e-mail já existe
        usuario_existente = db.buscar_usuario_por_email(em)
        if usuario_existente:
            erro.value = "E-mail já cadastrado."
            page.update()
            return
        
        # Prepara dados
        novo_usuario = {
            "nome": n,
            "sobrenome": s_nome,
            "email": em,
            "senha": s,
            "tipo": tipo,
            "endereco": endereco.value.strip(),
            "telefone": telefone.value.strip(),
            "data_nascimento": data_nascimento.value.strip()
        }
        
        # Salva no banco
        usuario_id = db.salvar_usuario(novo_usuario)
        
        if usuario_id:
            # Atualiza lista em memória
            nome_completo = f"{n} {s_nome}".strip()
            page.usuarios.append({
                "nome": nome_completo,
                "email": em,
                "senha": s,
                "tipo": tipo
            })
            
            # Mensagem de sucesso
            page.snack_bar = ft.SnackBar(
                ft.Text("✅ Conta criada com sucesso! Faça login."),
                open=True,
                bgcolor=ft.Colors.GREEN
            )
            page.update()
            
            # Redireciona para login
            from tela_login import mostrar_login
            mostrar_login(page)
        else:
            erro.value = "Erro ao criar conta. Tente novamente."
            page.update()

    def voltar_ao_login(e):
        from tela_login import mostrar_login
        mostrar_login(e.page)

    # Layout organizado
    page.clean()
    page.add(
        ft.Column([
            # Título
            ft.Container(
                ft.Text("Criar Nova Conta", size=24, weight="bold", color=ft.Colors.BLUE),
                padding=20,
                alignment=ft.alignment.center
            ),
            
            # Campos obrigatórios
            ft.Container(
                ft.Column([
                    ft.Text("Informações Pessoais *", size=16, weight="bold"),
                    nome,
                    sobrenome,
                    email,
                ], spacing=10),
                padding=ft.padding.symmetric(horizontal=20)
            ),
            
            # Senhas
            ft.Container(
                ft.Column([
                    ft.Text("Segurança *", size=16, weight="bold"),
                    senha,
                    confirmar,
                ], spacing=10),
                padding=ft.padding.symmetric(horizontal=20)
            ),
            
            # Tipo de usuário
            ft.Container(
                ft.Column([
                    ft.Text("Tipo de Conta *", size=16, weight="bold"),
                    tipo_usuario,
                ], spacing=10),
                padding=ft.padding.symmetric(horizontal=20)
            ),
            
            # Campos opcionais
            ft.Container(
                ft.Column([
                    ft.Text("Informações Adicionais", size=16, weight="bold", color=ft.Colors.GREY),
                    telefone,
                    endereco,
                    data_nascimento,
                ], spacing=10),
                padding=ft.padding.symmetric(horizontal=20)
            ),
            
            # Mensagem de erro
            ft.Container(
                erro,
                padding=ft.padding.symmetric(horizontal=20)
            ),
            
            # Botões
            ft.Container(
                ft.Column([
                    ft.ElevatedButton(
                        "Criar Conta",
                        width=320,
                        on_click=cadastrar,
                        style=ft.ButtonStyle(
                            color=ft.Colors.WHITE,
                            bgcolor=ft.Colors.BLUE,
                            padding=ft.padding.symmetric(vertical=15)
                        )
                    ),
                    ft.TextButton("← Voltar ao login", on_click=voltar_ao_login),
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=10),
                padding=20
            ),
            
            # Rodapé
            ft.Container(
                ft.Text("* Campos obrigatórios", size=12, color=ft.Colors.GREY),
                padding=10,
                alignment=ft.alignment.center
            )
        ], scroll="adaptive", spacing=15)
    )