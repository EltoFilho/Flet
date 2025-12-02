import requests
from config_database import API_BRIDGE


class RemoteApiClient:
    def __init__(self, base_url=None, api_key=None, timeout=10.0):
        self.base_url = base_url.rstrip("/") if base_url else None
        self.api_key = api_key
        self.timeout = timeout

    def _url(self, action: str) -> str:
        if not self.base_url:
            raise RuntimeError("API base_url not configured")
        return f"{self.base_url}?action={action}"

    def _post(self, action: str, payload: dict):
        url = self._url(action)
        headers = {"Content-Type": "application/json"}
        data = payload.copy() if payload else {}
        if self.api_key:
            data["api_key"] = self.api_key
        try:
            r = requests.post(url, json=data, headers=headers, timeout=self.timeout)
            r.raise_for_status()
            return r.json()
        except Exception:
            return None

    def _get(self, action: str, params: dict = None):
        url = self._url(action)
        params = params.copy() if params else {}
        if self.api_key:
            params["api_key"] = self.api_key
        try:
            r = requests.get(url, params=params, timeout=self.timeout)
            r.raise_for_status()
            return r.json()
        except Exception:
            return None

    # ========== USUÁRIOS ==========
    def buscar_usuarios(self):
        res = self._get("buscar_usuarios")
        if not res:
            return []
        # API retorna { success: true, usuarios: [...] }
        if isinstance(res, dict) and "usuarios" in res:
            return res["usuarios"]
        # se a API retornou diretamente a lista
        return res

    def salvar_usuario(self, usuario: dict):
        # recebe dict com nome, sobrenome, email, senha, tipo
        res = self._post("salvar_usuario", usuario)
        # espera {'success': True, 'id': <int>}
        if res and res.get("success"):
            return res.get("id")
        return None

    def buscar_usuario_por_email(self, email: str):
        res = self._get("buscar_usuario_por_email", {"email": email})
        return res.get("usuario") if res else None

    def verificar_login(self, email: str, senha: str):
        res = self._post("verificar_login", {"email": email, "senha": senha})
        return res.get("usuario") if res else None

    # ========== TAREFAS ==========
    def buscar_tarefas(self):
        res = self._get("buscar_tarefas")
        if not res:
            return []
        if isinstance(res, dict) and "tarefas" in res:
            return res["tarefas"]
        return res

    def salvar_tarefa(self, tarefa: dict):
        res = self._post("salvar_tarefa", tarefa)
        if res and res.get("success"):
            return res.get("id")
        return None

    def excluir_tarefa(self, tarefa_id: int):
        res = self._post("excluir_tarefa", {"tarefa_id": tarefa_id})
        return bool(res and res.get("success"))


# Helper factory using config
def make_remote_client():
    api_url = API_BRIDGE.get("api_url", "")
    api_key = API_BRIDGE.get("api_key", "")
    if not api_url:
        return None
    return RemoteApiClient(api_url, api_key)


# class RemoteApiClient:
#     def __init__(self, base_url=None, api_key=None, timeout=10.0):
#         self.base_url = base_url.rstrip("/") if base_url else None
#         self.api_key = api_key
#         self.timeout = timeout

#     def _url(self, action: str) -> str:
#         if not self.base_url:
#             raise RuntimeError("API base_url not configured")
#         return f"{self.base_url}?action={action}"

#     def _post(self, action: str, payload: dict):
#         url = self._url(action)
#         headers = {"Content-Type": "application/json"}
#         data = payload.copy() if payload else {}
#         if self.api_key:
#             data["api_key"] = self.api_key
#         try:
#             r = requests.post(url, json=data, headers=headers, timeout=self.timeout)
#             r.raise_for_status()
#             return r.json()
#         except Exception:
#             return None

#     def _get(self, action: str, params: dict = None):
#         url = self._url(action)
#         params = params.copy() if params else {}
#         if self.api_key:
#             params["api_key"] = self.api_key
#         try:
#             r = requests.get(url, params=params, timeout=self.timeout)
#             r.raise_for_status()
#             return r.json()
#         except Exception:
#             return None

#     # ========== USUÁRIOS ==========
#     def buscar_usuarios(self):
#         res = self._get("buscar_usuarios")
#         if not res:
#             return []
#         # API retorna { success: true, usuarios: [...] }
#         if isinstance(res, dict) and "usuarios" in res:
#             return res["usuarios"]
#         # se a API retornou diretamente a lista
#         return res

#     def salvar_usuario(self, usuario: dict):
#         # recebe dict com nome, sobrenome, email, senha, tipo
#         res = self._post("salvar_usuario", usuario)
#         # espera {'success': True, 'id': <int>}
#         if res and res.get("success"):
#             return res.get("id")
#         return None

#     def buscar_usuario_por_email(self, email: str):
#         res = self._get("buscar_usuario_por_email", {"email": email})
#         return res.get("usuario") if res else None

#     def verificar_login(self, email: str, senha: str):
#         res = self._post("verificar_login", {"email": email, "senha": senha})
#         return res.get("usuario") if res else None

#     # ========== TAREFAS ==========
#     def buscar_tarefas(self):
#         res = self._get("buscar_tarefas")
#         if not res:
#             return []
#         if isinstance(res, dict) and "tarefas" in res:
#             return res["tarefas"]
#         return res

#     def salvar_tarefa(self, tarefa: dict):
#         res = self._post("salvar_tarefa", tarefa)
#         if res and res.get("success"):
#             return res.get("id")
#         return None

#     def excluir_tarefa(self, tarefa_id: int):
#         res = self._post("excluir_tarefa", {"tarefa_id": tarefa_id})
#         return bool(res and res.get("success"))


def make_remote_client():
    api_url = API_BRIDGE.get("api_url", "")
    api_key = API_BRIDGE.get("api_key", "")
    if not api_url:
        return None
    return RemoteApiClient(api_url, api_key)
