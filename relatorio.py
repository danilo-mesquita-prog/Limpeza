# Importa recursos para registrar data, hora e caminhos.
from datetime import datetime
from pathlib import Path

# Formata uma quantidade de bytes em unidade legível.
def formatar_tamanho(total):
    # Mantém o valor original como número decimal.
    valor = float(total)
    # Define as unidades aceitas pelo relatório.
    unidades = ("B", "KB", "MB", "GB", "TB")
    # Percorre as unidades até encontrar uma escala adequada.
    for unidade in unidades:
        # Usa bytes inteiros para a unidade inicial.
        if unidade == "B":
            if valor < 1024:
                return f"{int(valor)} {unidade}"
        # Retorna valores com duas casas decimais nas demais unidades.
        elif valor < 1024:
            return f"{valor:.2f} {unidade}"
        # Avança para a próxima unidade.
        valor /= 1024
    # Retorna o maior intervalo disponível.
    return f"{valor:.2f} PB"

# Monta o relatório textual da execução.
def montar_relatorio(resultado, raiz, dias, aplicar):
    # Define o tipo de operação para o cabeçalho.
    modo = "LIMPEZA APLICADA" if aplicar else "SIMULAÇÃO"
    # Cria a lista de linhas do relatório.
    linhas = [
        f"Execução: {datetime.now().astimezone().isoformat(timespec='seconds')}",
        f"Modo: {modo}",
        f"Pasta analisada: {raiz}",
        f"Arquivos mais antigos que: {dias} dia(s)",
        f"Arquivos encontrados: {len(resultado.arquivos)}",
        f"Espaço previsto: {formatar_tamanho(resultado.bytes_previstos)}",
    ]
    # Informa o espaço removido quando a limpeza foi aplicada.
    if aplicar:
        linhas.append(f"Espaço removido: {formatar_tamanho(resultado.bytes_removidos)}")
    # Acrescenta a lista de arquivos candidatos.
    linhas.append("Arquivos candidatos:")
    # Percorre os caminhos encontrados.
    linhas.extend([f"  - {item}" for item in resultado.arquivos] or ["  - Nenhum"])
    # Acrescenta a seção de arquivos ignorados.
    linhas.append(f"Ignorados: {len(resultado.ignorados)}")
    # Percorre os arquivos ignorados e seus motivos.
    linhas.extend([f"  - {item}: {motivo}" for item, motivo in resultado.ignorados] or ["  - Nenhum"])
    # Junta as linhas em um único texto.
    return "\n".join(linhas)

# Acrescenta o relatório ao arquivo de histórico.
def gravar_log(texto, arquivo_log="limpeza.log"):
    # Abre o arquivo em modo de acréscimo e codificação UTF-8.
    with Path(arquivo_log).open("a", encoding="utf-8") as arquivo:
        # Grava o relatório e separa execuções.
        arquivo.write(texto + "\n" + ("-" * 72) + "\n")
