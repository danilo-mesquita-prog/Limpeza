# Importa recursos para montar a interface de linha de comando.
import argparse
import sys
from pathlib import Path
from localizar import localizar_pastas
from filtros import validar_raiz
from limpeza import limpar
from relatorio import montar_relatorio, gravar_log

# Cria e configura os argumentos da aplicação.
def criar_parser():
    # Inicializa o parser com descrição em português.
    parser = argparse.ArgumentParser(description="Limpeza segura de pastas temporárias.")
    # Define a idade mínima dos arquivos, em dias.
    parser.add_argument("--dias", type=int, default=7, help="Idade mínima em dias (padrão: 7).")
    # Habilita a exclusão real somente quando explicitamente informado.
    parser.add_argument("--aplicar", action="store_true", help="Apaga os arquivos encontrados.")
    # Permite informar uma pasta específica para analisar.
    parser.add_argument("--raiz", type=str, help="Pasta específica para limpar.")
    # Permite escolher o caminho do arquivo de log.
    parser.add_argument("--log", type=str, default="limpeza.log", help="Arquivo de histórico.")
    # Devolve a configuração dos argumentos.
    return parser

# Executa a aplicação com os argumentos recebidos.
def main(argv=None):
    # Cria o parser da linha de comando.
    parser = criar_parser()
    # Interpreta os argumentos informados pelo usuário.
    args = parser.parse_args(argv)
    # Recusa quantidade de dias negativa.
    if args.dias < 0:
        parser.error("--dias não pode ser negativo.")
    # Monta a lista de pastas a partir da opção --raiz ou do sistema.
    if args.raiz:
        pastas = [Path(args.raiz).expanduser()]
    else:
        pastas = localizar_pastas()
    # Retorna código 1 quando nenhuma pasta temporária foi encontrada.
    if not pastas:
        print("Nenhuma pasta temporária encontrada.")
        return 1
    # Processa cada pasta encontrada.
    for pasta in pastas:
        # Valida a pasta antes de iniciar qualquer operação.
        valida, mensagem = validar_raiz(pasta)
        # Recusa a pasta e retorna código 2 por segurança.
        if not valida:
            print(mensagem, file=sys.stderr)
            return 2
        # Exibe o aviso de simulação ou aplicação.
        if args.aplicar:
            print("ATENÇÃO: modo de exclusão real ativado.")
        else:
            print("Modo SIMULAÇÃO: nenhum arquivo será apagado.")
        # Executa a análise ou a limpeza.
        resultado = limpar(Path(mensagem), args.dias, args.aplicar)
        # Monta o relatório detalhado.
        relatorio = montar_relatorio(resultado, mensagem, args.dias, args.aplicar)
        # Mostra o relatório na tela.
        print(relatorio)
        # Registra a execução no arquivo de log.
        try:
            gravar_log(relatorio, args.log)
        # Não interrompe a aplicação se o log não puder ser gravado.
        except OSError as erro:
            print(f"Aviso: não foi possível gravar o log: {erro}", file=sys.stderr)
    # Retorna código zero quando a execução termina.
    return 0

# Inicia a aplicação quando o arquivo é executado diretamente.
if __name__ == "__main__":
    # Encerra com o código de saída retornado pela função principal.
    raise SystemExit(main())
