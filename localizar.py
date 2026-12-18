# Importa recursos para identificar o sistema operacional e caminhos.
import os
import platform
from pathlib import Path

# Localiza as pastas temporárias padrão do sistema.
def localizar_pastas():
    # Cria uma lista para armazenar os caminhos candidatos.
    caminhos = []
    # Verifica se o sistema operacional é Windows.
    if platform.system() == "Windows":
        # Obtém a pasta temporária definida pelo Windows.
        temp = os.environ.get("TEMP")
        # Adiciona a pasta TEMP quando ela estiver definida.
        if temp:
            caminhos.append(Path(temp))
        # Obtém a pasta de instalação do Windows.
        windir = os.environ.get("WINDIR", r"C:\Windows")
        # Adiciona a pasta temporária geral do Windows.
        caminhos.append(Path(windir) / "Temp")
    # Trata sistemas Linux e macOS.
    else:
        # Adiciona as pastas temporárias padrão desses sistemas.
        caminhos.extend([Path("/tmp"), Path("/var/tmp")])
    # Mantém somente caminhos existentes que sejam diretórios.
    return [p for p in caminhos if p.exists() and p.is_dir()]
