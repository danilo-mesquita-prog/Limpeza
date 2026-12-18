# Limpeza de Pastas Temporárias

Ferramenta de linha de comando em Python para localizar arquivos temporários antigos, apresentar um relatório e, somente quando solicitado, removê-los.

## Segurança

**Por padrão, o programa executa apenas uma SIMULAÇÃO.** Nenhum arquivo é apagado sem a opção `--aplicar`. Confira a pasta e o relatório antes de autorizar a exclusão. Teste primeiro usando uma pasta de exemplo. A exclusão de arquivos pode ser irreversível.

O programa recusa pastas críticas, não segue links simbólicos e registra arquivos ignorados com o motivo.

## Requisitos

- Python 3.10 ou superior.
- Biblioteca padrão do Python para a aplicação.
- `pytest` somente para executar os testes.

## Instalação e execução

Na pasta do projeto:

```bash
python main.py
```

Simular arquivos com mais de três dias:

```bash
python main.py --dias 3
```

Aplicar a exclusão real:

```bash
python main.py --dias 3 --aplicar
```

Analisar uma pasta específica:

```bash
python main.py --raiz ./pasta_exemplo --dias 7
```

Escolher o arquivo de log:

```bash
python main.py --log historico.log
```

## Testes

Instale o pytest:

```bash
python -m pip install --user pytest
```

Execute:

```bash
python -m pytest
```

Os testes criam e removem arquivos exclusivamente dentro de `tmp_path`.

## Arquivos do projeto

- `localizar.py`: encontra as pastas temporárias padrão.
- `filtros.py`: valida caminhos e bloqueia pastas perigosas.
- `limpeza.py`: percorre arquivos, simula ou remove itens antigos.
- `relatorio.py`: formata relatórios e registra o histórico.
- `main.py`: interface de linha de comando.
- `tests/`: testes automatizados.

## Executável

O arquivo `gerar_executavel_windows.bat` cria um executável Windows com PyInstaller. A geração precisa ser executada no Windows:

```bat
gerar_executavel_windows.bat
```

O arquivo será criado em `dist\LimpezaTemporarias.exe`. O executável aceita os mesmos argumentos, por exemplo:

```bat
LimpezaTemporarias.exe --dias 3
LimpezaTemporarias.exe --dias 3 --aplicar
```

A opção `--aplicar` continua sendo necessária para apagar arquivos.
