# Importa recursos para verificar caminhos e sistema operacional.
import os
import platform
from pathlib import Path

# Define caminhos que nunca devem ser limpos.
def caminhos_proibidos():
    # Obtém o diretório pessoal do usuário.
    home = Path.home().resolve()
    # Inicia a lista de diretórios protegidos.
    proibidos = [Path(home.anchor)]
    # Protege a pasta pessoal e todos os seus diretórios superiores.
    proibidos.extend([home, *home.parents])
    # Adiciona caminhos específicos do Windows.
    if platform.system() == "Windows":
        # Protege a pasta do Windows e a pasta de programas.
        for variavel in ("WINDIR", "ProgramFiles", "ProgramFiles(x86)", "ProgramData"):
            # Lê cada variável de ambiente configurada.
            valor = os.environ.get(variavel)
            # Adiciona o caminho existente à lista de proteção.
            if valor:
                proibidos.append(Path(valor))
    # Adiciona diretórios críticos comuns em Linux e macOS.
    else:
        # Protege diretórios do sistema e aplicações.
        proibidos.extend([Path("/"), Path("/bin"), Path("/boot"), Path("/etc"),
                          Path("/lib"), Path("/lib64"), Path("/opt"), Path("/root"),
                          Path("/sbin"), Path("/System"), Path("/usr"), Path("/var")])
    # Resolve os caminhos possíveis e ignora entradas inválidas.
    resultado = set()
    # Percorre todos os caminhos protegidos.
    for caminho in proibidos:
        # Tenta normalizar o caminho.
        try:
            resultado.add(caminho.resolve())
        # Ignora caminhos que não possam ser resolvidos.
        except (OSError, RuntimeError):
            continue
    # Devolve o conjunto de caminhos proibidos.
    return resultado

# Verifica se uma raiz pode ser limpa com segurança.
def validar_raiz(raiz):
    # Converte a entrada em um caminho absoluto.
    caminho = Path(raiz).expanduser().absolute()
    # Recusa caminhos que não existam ou não sejam diretórios.
    if not caminho.exists() or not caminho.is_dir():
        return False, "A pasta informada não existe ou não é um diretório."
    # Recusa a própria raiz de um volume.
    if caminho == Path(caminho.anchor):
        return False, "A raiz do sistema ou do volume é protegida."
    # Recusa o caminho se ele próprio for um link simbólico.
    if caminho.is_symlink():
        return False, "A pasta raiz não pode ser um link simbólico."
    # Resolve o caminho para comparar com os diretórios protegidos.
    try:
        resolvido = caminho.resolve(strict=True)
    # Trata erros ao resolver o caminho.
    except (OSError, RuntimeError) as erro:
        return False, f"Não foi possível validar a pasta: {erro}"
    # Verifica se a raiz é um diretório protegido ou contém um deles.
    for proibido in caminhos_proibidos():
        # Recusa igualdade ou qualquer ancestral de uma pasta protegida.
        if resolvido == proibido or proibido.is_relative_to(resolvido):
            return False, f"Pasta recusada por segurança: {resolvido}"
    # Permite a limpeza quando nenhuma regra de proteção foi acionada.
    return True, str(resolvido)

# Confere se um arquivo continua dentro da raiz permitida.
def dentro_da_raiz(caminho, raiz):
    # Resolve somente o caminho pai para não seguir o link final.
    try:
        pai = caminho.parent.resolve(strict=True)
        # Confirma que o pai está dentro da raiz real.
        return pai == raiz or pai.is_relative_to(raiz)
    # Considera inseguro qualquer caminho que não possa ser validado.
    except (OSError, RuntimeError):
        return False
