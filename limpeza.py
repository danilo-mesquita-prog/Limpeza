# Importa recursos para datas, caminhos e operações de arquivos.
import os
import stat
import time
from dataclasses import dataclass, field
from pathlib import Path
from filtros import dentro_da_raiz

# Define a estrutura com os resultados da limpeza.
@dataclass
class ResultadoLimpeza:
    # Armazena os arquivos que seriam removidos ou foram removidos.
    arquivos: list = field(default_factory=list)
    # Armazena os arquivos ignorados e seus motivos.
    ignorados: list = field(default_factory=list)
    # Soma o tamanho dos arquivos candidatos.
    bytes_previstos: int = 0
    # Soma o tamanho dos arquivos efetivamente removidos.
    bytes_removidos: int = 0

# Percorre a pasta sem seguir links simbólicos.
def listar_arquivos(raiz):
    # Usa os.walk com seguimento de links desativado.
    for atual, diretorios, nomes in os.walk(raiz, topdown=True, followlinks=False):
        # Converte a pasta atual em caminho.
        pasta = Path(atual)
        # Remove diretórios que sejam links ou que apontem para fora da raiz.
        diretorios[:] = [nome for nome in diretorios
                         if not (pasta / nome).is_symlink()
                         and dentro_da_raiz(pasta / nome, raiz)]
        # Percorre os nomes de arquivos encontrados.
        for nome in nomes:
            # Monta o caminho completo do arquivo.
            arquivo = pasta / nome
            # Ignora links simbólicos e itens fora da raiz.
            if arquivo.is_symlink() or not dentro_da_raiz(arquivo, raiz):
                continue
            # Entrega somente arquivos regulares.
            try:
                if stat.S_ISREG(arquivo.lstat().st_mode):
                    yield arquivo
            # Ignora itens que desapareçam ou não possam ser consultados.
            except OSError:
                continue

# Executa a simulação ou a remoção de arquivos antigos.
def limpar(raiz, dias=7, aplicar=False, agora=None):
    # Cria o objeto que acumulará os resultados.
    resultado = ResultadoLimpeza()
    # Calcula o limite de idade em segundos.
    instante = time.time() if agora is None else agora
    # Converte dias para segundos e calcula a data de corte.
    limite = instante - (dias * 86400)
    # Percorre os arquivos regulares da raiz validada.
    for arquivo in listar_arquivos(raiz):
        # Tenta consultar idade e tamanho do arquivo.
        try:
            # Obtém metadados sem seguir o link final.
            dados = arquivo.lstat()
            # Ignora arquivos que não sejam mais antigos que o limite.
            if dados.st_mtime > limite:
                continue
            # Registra o caminho e soma o tamanho previsto.
            resultado.arquivos.append(str(arquivo))
            resultado.bytes_previstos += dados.st_size
            # Mantém os arquivos intactos no modo de simulação.
            if not aplicar:
                continue
            # Tenta apagar o arquivo antigo.
            arquivo.unlink()
            # Soma o tamanho realmente removido.
            resultado.bytes_removidos += dados.st_size
        # Registra falhas sem interromper a limpeza dos demais arquivos.
        except PermissionError as erro:
            resultado.ignorados.append((str(arquivo), f"Sem permissão: {erro}"))
        # Trata arquivos em uso e outros erros do sistema operacional.
        except OSError as erro:
            resultado.ignorados.append((str(arquivo), f"Não foi possível acessar/remover: {erro}"))
    # Devolve o relatório estruturado.
    return resultado
