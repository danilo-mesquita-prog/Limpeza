# Importa recursos para criar arquivos temporários e controlar datas.
import os
import time
from pathlib import Path
from limpeza import limpar
from filtros import validar_raiz
from relatorio import formatar_tamanho

# Testa se a simulação identifica arquivos antigos sem apagá-los.
def test_simulacao_nao_apaga(tmp_path):
    # Cria um arquivo de teste dentro da pasta temporária do pytest.
    arquivo = tmp_path / "antigo.tmp"
    # Escreve conteúdo para que o arquivo tenha tamanho conhecido.
    arquivo.write_text("teste", encoding="utf-8")
    # Define a data de modificação como dez dias atrás.
    antigo = time.time() - (10 * 86400)
    # Atualiza os horários do arquivo.
    os.utime(arquivo, (antigo, antigo))
    # Executa a limpeza em modo de simulação.
    resultado = limpar(tmp_path, dias=7, aplicar=False)
    # Confirma que o arquivo foi identificado.
    assert len(resultado.arquivos) == 1
    # Confirma que o arquivo continua existindo.
    assert arquivo.exists()

# Testa a remoção real somente quando aplicar está ativado.
def test_aplicar_remove_arquivo_antigo(tmp_path):
    # Cria um arquivo dentro da pasta temporária do pytest.
    arquivo = tmp_path / "antigo.log"
    # Grava conteúdo no arquivo.
    arquivo.write_text("remover", encoding="utf-8")
    # Define a data como vinte dias atrás.
    antigo = time.time() - (20 * 86400)
    # Atualiza os horários do arquivo.
    os.utime(arquivo, (antigo, antigo))
    # Executa a limpeza real na pasta temporária.
    resultado = limpar(tmp_path, dias=7, aplicar=True)
    # Confirma que o arquivo foi removido.
    assert not arquivo.exists()
    # Confirma que o espaço removido foi contabilizado.
    assert resultado.bytes_removidos == len("remover")

# Testa a proteção contra limpeza da raiz do volume.
def test_recusa_raiz_do_volume():
    # Valida a raiz do volume atual.
    valida, motivo = validar_raiz(Path(Path.cwd().anchor))
    # Confirma que a pasta foi recusada.
    assert not valida
    # Confirma que a mensagem informa proteção.
    assert "protegida" in motivo.lower()

# Testa a conversão de tamanhos.
def test_formatar_tamanho():
    # Confirma a unidade de bytes.
    assert formatar_tamanho(10) == "10 B"
    # Confirma a conversão para kilobytes.
    assert formatar_tamanho(1024) == "1.00 KB"

# Testa que links simbólicos não são removidos nem seguidos.
def test_nao_segue_link_simbolico(tmp_path):
    # Cria uma pasta que será a raiz da limpeza, dentro da área de teste.
    raiz_teste = tmp_path / "raiz"
    # Cria a pasta de teste.
    raiz_teste.mkdir()
    # Cria o destino fora da raiz, mas ainda dentro de tmp_path.
    destino = tmp_path / "destino.txt"
    # Grava conteúdo no destino.
    destino.write_text("seguro", encoding="utf-8")
    # Cria um link simbólico dentro da raiz apontando para fora dela.
    link = raiz_teste / "atalho.txt"
    # Tenta criar o link, pulando o teste se o sistema não permitir.
    try:
        link.symlink_to(destino)
    except (OSError, NotImplementedError):
        return
    # Executa a limpeza com idade zero em modo real.
    limpar(raiz_teste, dias=0, aplicar=True, agora=time.time() + 1)
    # Confirma que o destino não foi removido.
    assert destino.exists()
    # Confirma que o link também não foi seguido ou apagado.
    assert link.is_symlink()
