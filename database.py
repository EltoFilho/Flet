# database.py
import mysql.connector
from mysql.connector import Error
import json
from datetime import datetime
from api_client import make_remote_client
from config_database import API_BRIDGE, DB_CONFIG


class DatabaseManager:
    def __init__(self):
        self.connection = None
        self.connect()
        # Se a conexão direta falhar, podemos usar um bridge HTTP -> MySQL (ex.: API PHP no InfinityFree)
        self.remote_api = None
        if not self.connection and API_BRIDGE.get("api_url"):
            self.remote_api = make_remote_client()

    def connect(self):
        """Conecta ao banco de dados MySQL"""
        try:
            # usa configuração definida em config_database.py
            host = DB_CONFIG.get("host", "localhost")
            user = DB_CONFIG.get("user", "root")
            password = DB_CONFIG.get("password", "Senai@118")
            database = DB_CONFIG.get("database", "somazoi_database")

            self.connection = mysql.connector.connect(
                host=host,
                user=user,
                password=password,
                database=database,
            )
            if self.connection.is_connected():
                print("✅ Conectado ao MySQL Database")
                self.criar_tabelas()
        except Error as e:
            print(f"❌ Erro ao conectar ao MySQL: {e}")
            # Fallback para dados em memória se não conseguir conectar
            self.connection = None

    def criar_tabelas(self):
        """Cria as tabelas se não existirem"""
        if not self.connection:
            return

        try:
            cursor = self.connection.cursor()

            # Tabela de usuários (passa a ter sobrenome)
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS usuarios (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    nome VARCHAR(100) NOT NULL,
                    sobrenome VARCHAR(100) DEFAULT '',
                    endereco VARCHAR(255) DEFAULT '',
                    telefone VARCHAR(50) DEFAULT '',
                    data_nascimento VARCHAR(20) DEFAULT '',
                    email VARCHAR(100) UNIQUE NOT NULL,
                    senha VARCHAR(100) NOT NULL,
                    tipo ENUM('cuidador', 'idoso') NOT NULL,
                    data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """
            )

            # Garante compatibilidade caso tabela já exista sem a coluna sobrenome
            # Garante compatibilidade caso tabela já exista sem as colunas extras
            try:
                cursor.execute(
                    "ALTER TABLE usuarios ADD COLUMN IF NOT EXISTS sobrenome VARCHAR(100) DEFAULT ''"
                )
                cursor.execute(
                    "ALTER TABLE usuarios ADD COLUMN IF NOT EXISTS endereco VARCHAR(255) DEFAULT ''"
                )
                cursor.execute(
                    "ALTER TABLE usuarios ADD COLUMN IF NOT EXISTS telefone VARCHAR(50) DEFAULT ''"
                )
                cursor.execute(
                    "ALTER TABLE usuarios ADD COLUMN IF NOT EXISTS data_nascimento VARCHAR(20) DEFAULT ''"
                )
            except Exception:
                # 'IF NOT EXISTS' pode não ser suportado em versões antigas do MySQL; ignoramos o erro
                pass

            # Tabela de tarefas
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS tarefas (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    nome_idoso VARCHAR(100) NOT NULL,
                    descricao TEXT NOT NULL,
                    data VARCHAR(20) NOT NULL,
                    horario VARCHAR(10) NOT NULL,
                    agendamento_completo VARCHAR(200) NOT NULL,
                    frequencia ENUM('unica', 'diaria', 'semanal', 'mensal') NOT NULL,
                    usuario_email VARCHAR(100) NOT NULL,
                    data_criacao VARCHAR(50) NOT NULL,
                    status ENUM('pendente', 'concluida', 'atrasada') DEFAULT 'pendente',
                    data_conclusao VARCHAR(50),
                    data_edicao VARCHAR(50),
                    FOREIGN KEY (usuario_email) REFERENCES usuarios(email) ON DELETE CASCADE
                )
            """
            )

            # Tabela de notificações
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS notificacoes (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    tipo ENUM('tarefa_nova', 'tarefa_concluida', 'lembrete', 'sistema', 'alerta') NOT NULL,
                    mensagem TEXT NOT NULL,
                    usuario_destino VARCHAR(100),
                    tarefa_id INT,
                    data_hora VARCHAR(50) NOT NULL,
                    lida BOOLEAN DEFAULT FALSE,
                    dados_tarefa JSON,
                    FOREIGN KEY (usuario_destino) REFERENCES usuarios(email) ON DELETE CASCADE,
                    FOREIGN KEY (tarefa_id) REFERENCES tarefas(id) ON DELETE CASCADE
                )
            """
            )

            self.connection.commit()
            print("✅ Tabelas criadas/verificadas com sucesso")

        except Error as e:
            print(f"❌ Erro ao criar tabelas: {e}")

    # ========== USUÁRIOS ==========

    def salvar_usuario(self, usuario):
        """Salva um usuário no banco"""
        if not self.connection:
            if self.remote_api:
                return self.remote_api.salvar_usuario(usuario)
            return None

        try:
            cursor = self.connection.cursor()
            # aceita usuário com 'sobrenome' opcional (compatibilidade)
            sobrenome = usuario.get("sobrenome", "")
            endereco = usuario.get("endereco", "")
            telefone = usuario.get("telefone", "")
            data_nascimento = usuario.get("data_nascimento", "")
            cursor.execute(
                """
                INSERT INTO usuarios (nome, sobrenome, endereco, telefone, data_nascimento, email, senha, tipo)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """,
                (
                    usuario["nome"],
                    sobrenome,
                    endereco,
                    telefone,
                    data_nascimento,
                    usuario["email"],
                    usuario["senha"],
                    usuario["tipo"],
                ),
            )
            self.connection.commit()
            return cursor.lastrowid
        except Error as e:
            print(f"❌ Erro ao salvar usuário: {e}")
            return None

    def buscar_usuarios(self):
        """Busca todos os usuários"""
        if not self.connection:
            if self.remote_api:
                return self.remote_api.buscar_usuarios()
            return []

        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute(
                "SELECT nome, sobrenome, endereco, telefone, data_nascimento, email, senha, tipo FROM usuarios"
            )
            usuarios = cursor.fetchall()

            # Converte para o formato esperado pelo app
            resultado = []
            for usuario in usuarios:
                # mantém compatibilidade com o restante do app: 'nome' continua sendo a string completa
                full_name = f"{usuario.get('nome','').strip()} {usuario.get('sobrenome','').strip()}".strip()
                resultado.append(
                    {
                        "nome": full_name,
                        "sobrenome": usuario.get("sobrenome", ""),
                        "endereco": usuario.get("endereco", ""),
                        "telefone": usuario.get("telefone", ""),
                        "data_nascimento": usuario.get("data_nascimento", ""),
                        "email": usuario["email"],
                        "senha": usuario["senha"],
                        "tipo": usuario["tipo"],
                    }
                )
            return resultado
        except Error as e:
            print(f"❌ Erro ao buscar usuários: {e}")
            return []

    def buscar_usuario_por_email(self, email):
        """Busca um usuário pelo email"""
        if not self.connection:
            if self.remote_api:
                return self.remote_api.buscar_usuario_por_email(email)
            return None

        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute(
                "SELECT nome, sobrenome, endereco, telefone, data_nascimento, email, senha, tipo FROM usuarios WHERE email = %s",
                (email,),
            )
            usuario = cursor.fetchone()

            if usuario:
                full_name = f"{usuario.get('nome','').strip()} {usuario.get('sobrenome','').strip()}".strip()
                return {
                    "nome": full_name,
                    "sobrenome": usuario.get("sobrenome", ""),
                    "endereco": usuario.get("endereco", ""),
                    "telefone": usuario.get("telefone", ""),
                    "data_nascimento": usuario.get("data_nascimento", ""),
                    "email": usuario["email"],
                    "senha": usuario["senha"],
                    "tipo": usuario["tipo"],
                }
            return None
        except Error as e:
            print(f"❌ Erro ao buscar usuário: {e}")
            return None

    def verificar_login(self, email, senha):
        """Verifica credenciais de login"""
        if not self.connection:
            if self.remote_api:
                return self.remote_api.verificar_login(email, senha)
            return None

        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute(
                "SELECT nome, sobrenome, endereco, telefone, data_nascimento, email, senha, tipo FROM usuarios WHERE email = %s AND senha = %s",
                (email, senha),
            )
            usuario = cursor.fetchone()

            if usuario:
                full_name = f"{usuario.get('nome','').strip()} {usuario.get('sobrenome','').strip()}".strip()
                return {
                    "nome": full_name,
                    "sobrenome": usuario.get("sobrenome", ""),
                    "endereco": usuario.get("endereco", ""),
                    "telefone": usuario.get("telefone", ""),
                    "data_nascimento": usuario.get("data_nascimento", ""),
                    "email": usuario["email"],
                    "senha": usuario["senha"],
                    "tipo": usuario["tipo"],
                }
            return None
        except Error as e:
            print(f"❌ Erro ao verificar login: {e}")
            return None

    # ========== TAREFAS ==========

    def salvar_tarefa(self, tarefa):
        """Salva uma tarefa no banco"""
        if not self.connection:
            if self.remote_api:
                return self.remote_api.salvar_tarefa(tarefa)
            return None

        try:
            cursor = self.connection.cursor()
            cursor.execute(
                """
                INSERT INTO tarefas (nome_idoso, descricao, data, horario, agendamento_completo, 
                                   frequencia, usuario_email, data_criacao, status, data_conclusao, data_edicao)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
                (
                    tarefa["nome_idoso"],
                    tarefa["descricao"],
                    tarefa["data"],
                    tarefa["horario"],
                    tarefa["agendamento_completo"],
                    tarefa["frequencia"],
                    tarefa["usuario"],
                    tarefa["data_criacao"],
                    tarefa.get("status", "pendente"),
                    tarefa.get("data_conclusao"),
                    tarefa.get("data_edicao"),
                ),
            )
            self.connection.commit()
            return cursor.lastrowid
        except Error as e:
            print(f"❌ Erro ao salvar tarefa: {e}")
            return None

    def atualizar_tarefa(self, tarefa_id, dados):
        """Atualiza uma tarefa existente"""
        if not self.connection:
            return False

        try:
            cursor = self.connection.cursor()

            # Monta a query dinamicamente
            campos = []
            valores = []

            for campo, valor in dados.items():
                if campo in [
                    "nome_idoso",
                    "descricao",
                    "data",
                    "horario",
                    "agendamento_completo",
                    "frequencia",
                    "status",
                    "data_conclusao",
                    "data_edicao",
                ]:
                    campos.append(f"{campo} = %s")
                    valores.append(valor)

            valores.append(tarefa_id)
            query = f"UPDATE tarefas SET {', '.join(campos)} WHERE id = %s"

            cursor.execute(query, valores)
            self.connection.commit()
            return cursor.rowcount > 0
        except Error as e:
            print(f"❌ Erro ao atualizar tarefa: {e}")
            return False

    def excluir_tarefa(self, tarefa_id):
        """Exclui uma tarefa"""
        if not self.connection:
            if self.remote_api:
                return self.remote_api.excluir_tarefa(tarefa_id)
            return False

        try:
            cursor = self.connection.cursor()
            cursor.execute("DELETE FROM tarefas WHERE id = %s", (tarefa_id,))
            self.connection.commit()
            return cursor.rowcount > 0
        except Error as e:
            print(f"❌ Erro ao excluir tarefa: {e}")
            return False

    def buscar_tarefas(self):
        """Busca todas as tarefas"""
        if not self.connection:
            if self.remote_api:
                return self.remote_api.buscar_tarefas()
            return []

        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute(
                """
                SELECT id, nome_idoso, descricao, data, horario, agendamento_completo, 
                       frequencia, usuario_email, data_criacao, status, data_conclusao, data_edicao
                FROM tarefas
                ORDER BY data_criacao DESC
            """
            )
            tarefas = cursor.fetchall()

            # Converte para o formato esperado pelo app
            resultado = []
            for tarefa in tarefas:
                resultado.append(
                    {
                        "id": tarefa["id"],
                        "nome_idoso": tarefa["nome_idoso"],
                        "descricao": tarefa["descricao"],
                        "data": tarefa["data"],
                        "horario": tarefa["horario"],
                        "agendamento_completo": tarefa["agendamento_completo"],
                        "frequencia": tarefa["frequencia"],
                        "usuario": tarefa["usuario_email"],
                        "data_criacao": tarefa["data_criacao"],
                        "status": tarefa["status"],
                        "data_conclusao": tarefa["data_conclusao"],
                        "data_edicao": tarefa["data_edicao"],
                    }
                )
            return resultado
        except Error as e:
            print(f"❌ Erro ao buscar tarefas: {e}")
            return []

    def buscar_tarefas_por_usuario(self, usuario_email):
        """Busca tarefas de um usuário específico"""
        if not self.connection:
            if self.remote_api:
                try:
                    all_tasks = self.remote_api.buscar_tarefas()
                    return [t for t in all_tasks if t.get("usuario") == usuario_email]
                except Exception:
                    return []
            return []

        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute(
                """
                SELECT id, nome_idoso, descricao, data, horario, agendamento_completo, 
                       frequencia, usuario_email, data_criacao, status, data_conclusao, data_edicao
                FROM tarefas
                WHERE usuario_email = %s
                ORDER BY data_criacao DESC
            """,
                (usuario_email,),
            )
            tarefas = cursor.fetchall()

            resultado = []
            for tarefa in tarefas:
                resultado.append(
                    {
                        "id": tarefa["id"],
                        "nome_idoso": tarefa["nome_idoso"],
                        "descricao": tarefa["descricao"],
                        "data": tarefa["data"],
                        "horario": tarefa["horario"],
                        "agendamento_completo": tarefa["agendamento_completo"],
                        "frequencia": tarefa["frequencia"],
                        "usuario": tarefa["usuario_email"],
                        "data_criacao": tarefa["data_criacao"],
                        "status": tarefa["status"],
                        "data_conclusao": tarefa["data_conclusao"],
                        "data_edicao": tarefa["data_edicao"],
                    }
                )
            return resultado
        except Error as e:
            print(f"❌ Erro ao buscar tarefas por usuário: {e}")
            return []

    # ========== NOTIFICAÇÕES ==========

    def salvar_notificacao(self, notificacao):
        """Salva uma notificação no banco"""
        if not self.connection:
            return None

        try:
            cursor = self.connection.cursor()

            # Converte dados da tarefa para JSON
            dados_tarefa_json = (
                json.dumps(notificacao.get("tarefa"))
                if notificacao.get("tarefa")
                else None
            )

            cursor.execute(
                """
                INSERT INTO notificacoes (tipo, mensagem, usuario_destino, tarefa_id, data_hora, lida, dados_tarefa)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """,
                (
                    notificacao["tipo"],
                    notificacao["mensagem"],
                    notificacao.get("usuario_destino"),
                    (
                        notificacao.get("tarefa", {}).get("id")
                        if notificacao.get("tarefa")
                        else None
                    ),
                    notificacao["data_hora"],
                    notificacao.get("lida", False),
                    dados_tarefa_json,
                ),
            )
            self.connection.commit()
            return cursor.lastrowid
        except Error as e:
            print(f"❌ Erro ao salvar notificação: {e}")
            return None

    def buscar_notificacoes(self, usuario_email=None):
        """Busca notificações (todas ou de um usuário específico)"""
        if not self.connection:
            return []

        try:
            cursor = self.connection.cursor(dictionary=True)

            if usuario_email:
                cursor.execute(
                    """
                    SELECT id, tipo, mensagem, usuario_destino, tarefa_id, data_hora, lida, dados_tarefa
                    FROM notificacoes
                    WHERE usuario_destino IS NULL OR usuario_destino = %s
                    ORDER BY data_hora DESC
                """,
                    (usuario_email,),
                )
            else:
                cursor.execute(
                    """
                    SELECT id, tipo, mensagem, usuario_destino, tarefa_id, data_hora, lida, dados_tarefa
                    FROM notificacoes
                    ORDER BY data_hora DESC
                """
                )

            notificacoes = cursor.fetchall()

            # Converte para o formato esperado pelo app
            resultado = []
            for notif in notificacoes:
                # Converte JSON de volta para objeto Python
                tarefa = None
                if notif["dados_tarefa"]:
                    try:
                        tarefa = json.loads(notif["dados_tarefa"])
                    except:
                        tarefa = None

                resultado.append(
                    {
                        "id": notif["id"],
                        "tipo": notif["tipo"],
                        "mensagem": notif["mensagem"],
                        "usuario_destino": notif["usuario_destino"],
                        "tarefa": tarefa,
                        "data_hora": notif["data_hora"],
                        "lida": bool(notif["lida"]),
                    }
                )
            return resultado
        except Error as e:
            print(f"❌ Erro ao buscar notificações: {e}")
            return []

    def marcar_notificacao_como_lida(self, notificacao_id):
        """Marca uma notificação como lida"""
        if not self.connection:
            return False

        try:
            cursor = self.connection.cursor()
            cursor.execute(
                "UPDATE notificacoes SET lida = TRUE WHERE id = %s", (notificacao_id,)
            )
            self.connection.commit()
            return cursor.rowcount > 0
        except Error as e:
            print(f"❌ Erro ao marcar notificação como lida: {e}")
            return False

    def limpar_notificacoes_usuario(self, usuario_email):
        """Remove todas as notificações de um usuário"""
        if not self.connection:
            return False

        try:
            cursor = self.connection.cursor()
            cursor.execute(
                "DELETE FROM notificacoes WHERE usuario_destino = %s", (usuario_email,)
            )
            self.connection.commit()
            return cursor.rowcount > 0
        except Error as e:
            print(f"❌ Erro ao limpar notificações: {e}")
            return False

    def fechar_conexao(self):
        """Fecha a conexão com o banco"""
        if self.connection and self.connection.is_connected():
            self.connection.close()
            print("✅ Conexão com MySQL fechada")


# Instância global do banco de dados
db = DatabaseManager()
