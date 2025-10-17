"""
CLI para SQLBridge - Tradução de scripts SQL via linha de comando.
"""

import argparse
import sys
from pathlib import Path
from typing import Optional

from .dialects import get_dialect_class


def translate_file(
    input_file: str,
    output_file: Optional[str],
    source_dialect: str,
    target_dialect: str,
    verbose: bool = False
) -> None:
    """
    Traduz um arquivo SQL de um dialeto para outro.
    
    Args:
        input_file: Caminho do arquivo SQL de entrada
        output_file: Caminho do arquivo de saída (None = stdout)
        source_dialect: Dialeto de origem
        target_dialect: Dialeto de destino
        verbose: Modo verbose
    """
    # Ler arquivo de entrada
    input_path = Path(input_file)
    
    if not input_path.exists():
        print(f"❌ Erro: Arquivo '{input_file}' não encontrado.", file=sys.stderr)
        sys.exit(1)
    
    if verbose:
        print(f"📖 Lendo arquivo: {input_file}")
    
    sql_content = input_path.read_text(encoding='utf-8')
    
    # Obter dialeto de destino
    try:
        dialect_class = get_dialect_class(target_dialect)
        dialect = dialect_class()
    except ValueError as e:
        print(f"❌ Erro: {e}", file=sys.stderr)
        sys.exit(1)
    
    if verbose:
        print(f"🔄 Traduzindo de {source_dialect} para {target_dialect}...")
    
    # Traduzir SQL
    translated_sql = dialect.translate(sql_content)
    
    # Escrever saída
    if output_file:
        output_path = Path(output_file)
        output_path.write_text(translated_sql, encoding='utf-8')
        
        if verbose:
            print(f"✅ Arquivo traduzido salvo em: {output_file}")
        else:
            print(f"✅ Tradução concluída: {output_file}")
    else:
        # Imprimir no stdout
        print(translated_sql)


def translate_stdin(target_dialect: str, verbose: bool = False) -> None:
    """
    Traduz SQL do stdin para o dialeto especificado.
    
    Args:
        target_dialect: Dialeto de destino
        verbose: Modo verbose
    """
    if verbose:
        print("📖 Lendo SQL do stdin...", file=sys.stderr)
    
    sql_content = sys.stdin.read()
    
    # Obter dialeto
    try:
        dialect_class = get_dialect_class(target_dialect)
        dialect = dialect_class()
    except ValueError as e:
        print(f"❌ Erro: {e}", file=sys.stderr)
        sys.exit(1)
    
    if verbose:
        print(f"🔄 Traduzindo para {target_dialect}...", file=sys.stderr)
    
    # Traduzir e imprimir
    translated_sql = dialect.translate(sql_content)
    print(translated_sql)


def list_dialects() -> None:
    """Lista todos os dialetos suportados."""
    from .dialects import DIALECT_MAP
    
    print("🗄️  Dialetos SQL Suportados:")
    print()
    
    dialects_info = {
        'mysql': 'MySQL / MariaDB',
        'postgresql': 'PostgreSQL',
        'oracle': 'Oracle Database',
        'sqlserver': 'Microsoft SQL Server',
        'db2': 'IBM DB2',
        'informix': 'IBM Informix',
        'sqlite': 'SQLite',
    }
    
    for key in sorted(DIALECT_MAP.keys()):
        if key in dialects_info:
            print(f"  • {key:12} - {dialects_info[key]}")
        else:
            print(f"  • {key}")


def show_examples() -> None:
    """Mostra exemplos de uso do CLI."""
    examples = """
📚 Exemplos de Uso do SQLBridge CLI

1. Traduzir arquivo SQL:
   sqlbridge translate -i script.sql -o output.sql -t postgresql

2. Traduzir e imprimir no terminal:
   sqlbridge translate -i script.sql -t mysql

3. Traduzir do stdin:
   echo "SELECT * FROM users LIMIT 10" | sqlbridge translate -t oracle

4. Modo verbose:
   sqlbridge translate -i script.sql -o output.sql -t sqlserver -v

5. Listar dialetos suportados:
   sqlbridge list

6. Comparar traduções:
   sqlbridge translate -i script.sql -t mysql > mysql.sql
   sqlbridge translate -i script.sql -t postgresql > postgresql.sql
   diff mysql.sql postgresql.sql
"""
    print(examples)


def main():
    """Função principal do CLI."""
    parser = argparse.ArgumentParser(
        prog='sqlbridge',
        description='SQLBridge CLI - Tradutor SQL multi-banco de dados',
        epilog='Use "sqlbridge <command> --help" para mais informações sobre um comando.'
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Comandos disponíveis')
    
    # Comando: translate
    translate_parser = subparsers.add_parser(
        'translate',
        help='Traduz SQL de um dialeto para outro'
    )
    translate_parser.add_argument(
        '-i', '--input',
        help='Arquivo SQL de entrada (omita para ler do stdin)'
    )
    translate_parser.add_argument(
        '-o', '--output',
        help='Arquivo SQL de saída (omita para imprimir no stdout)'
    )
    translate_parser.add_argument(
        '-s', '--source',
        default='standard',
        help='Dialeto de origem (padrão: standard)'
    )
    translate_parser.add_argument(
        '-t', '--target',
        required=True,
        help='Dialeto de destino (mysql, postgresql, oracle, sqlserver, db2, informix, sqlite)'
    )
    translate_parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Modo verbose'
    )
    
    # Comando: list
    list_parser = subparsers.add_parser(
        'list',
        help='Lista todos os dialetos suportados'
    )
    
    # Comando: examples
    examples_parser = subparsers.add_parser(
        'examples',
        help='Mostra exemplos de uso'
    )
    
    # Parse argumentos
    args = parser.parse_args()
    
    # Executar comando
    if args.command == 'translate':
        if args.input:
            translate_file(
                args.input,
                args.output,
                args.source,
                args.target,
                args.verbose
            )
        else:
            translate_stdin(args.target, args.verbose)
    
    elif args.command == 'list':
        list_dialects()
    
    elif args.command == 'examples':
        show_examples()
    
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
