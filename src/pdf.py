"""
ВАЖНО!
Что бы программа смогла вставить задание в pdf необходимо в начале .py файла вставить строку с id номера
например: #72428
"""
from pygments import highlight
from pygments.lexers import PythonLexer
from pygments.formatters import HtmlFormatter
import pdfkit
import re
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import os
from tempfile import NamedTemporaryFile
import configparser
import argparse

def get_config():
    """Чтение конфигурации из config.ini"""
    config = configparser.ConfigParser()
    if os.path.exists('config.ini'):
        config.read('config.ini')
    return config

def get_task_content(task_id):
    try:
        base_url = 'https://3.shkolkovo.online'
        response = requests.get(f'https://3.shkolkovo.online/catalog/4415/{task_id}')
        response.raise_for_status()
        
        response.encoding = 'utf-8'
        soup = BeautifulSoup(response.content, 'html.parser')
        tex_container = soup.find('div', class_='TexRender_texRender__S8_x_')
        if not tex_container:
            return "Условие задачи отсутствует"
        tex_container['style'] = 'font-size: 1.35em;'
        
        for img in tex_container.find_all('img'):
            if img.get('src'):
                img['src'] = urljoin(base_url, img['src'])

                if 'math' not in img.get('class', []):
                    img['style'] = 'display: block; margin: 0 auto; max-width: 100%;'
        
        for style in tex_container.find_all('style'):
            style.decompose()
        
        table_style = """
        <style>
            .tabular {
                margin: 12px auto;
                border-collapse: collapse;
                font-size: 24px;
            }
            
            .tabular td {
                padding: 4px 8px;
                text-align: center;
                white-space: nowrap;
                vertical-align: middle;
                border-left: 1px solid #000;
                border-right: 1px solid #000;
                min-width: 30px;
            }
            .tabular td:not(:first-child) {
                border-left: 1px solid #000;
            }
            .tabular tr.hline td {
                border-top: 1px solid #000;
                padding: 0;
                height: 1px;
                border-left: none;
                border-right: none;
            }
            .tabular tr:first-child:not(.hline) td {
                border-top: 1px solid #000;
            }
            
            .tabular tr:last-child:not(.hline) td {
                border-bottom: 1px solid #000;
            }
            img:not(.math) {
                display: block;
                margin: 10px auto;
                max-width: 100%;
            }
        </style>
        """
        tex_container.insert(0, BeautifulSoup(table_style, 'html.parser'))
        
        return str(tex_container)
    except Exception as e:
        print(f"Ошибка при получении задачи {task_id}: {e}")
        return "Условие задачи отсутствует"

def convert_py_to_pdf(input_file, output_file, title, x, config):
    if not os.path.exists(input_file):
        print(f"Ошибка: Файл {input_file} не найден!")
        return
    
    with open(input_file, 'r', encoding='utf-8') as file:
        code_lines = file.readlines()
    
    task_id = None
    original_line_count = len(code_lines)
    if code_lines and re.match(r'^#\d+', code_lines[0].strip()):
        task_id = code_lines[0].strip()[1:]
        code_lines = code_lines[1:]
        
    while code_lines and not code_lines[0].strip():
        code_lines.pop(0)
    while code_lines and not code_lines[-1].strip():
        code_lines.pop()
        
    code = ''.join(code_lines)

    task_content = get_task_content(task_id) if task_id else "Условие задачи отсутствует"
    task_content = f"#<b>{task_id}</b>\n{task_content}"
    
    lexer = PythonLexer()
    formatter = HtmlFormatter(style='monokai', noclasses=True, linenostart=1)
    highlighted_code = highlight(code, lexer, formatter)
    
    soup = BeautifulSoup(highlighted_code, 'html.parser')
    line_numbers = soup.find_all('span', class_='lineno')
    for i, line in enumerate(line_numbers, start=1):
        line.string = str(i)
    
    highlighted_code = str(soup)

    html_content = f"""
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Номер - {x} | {title}</title>
    <style>
        body {{
            font-family: 'Roboto', sans-serif;
            background: #f7f7f7;
            margin: 0;
            padding: 0;
            color: #333;
            line-height: 1.6;
            display: flex;
            flex-direction: column;
            min-height: 100vh;
        }}

        .container {{
            max-width: 1700px;
            margin: 20px auto;
            padding: 20px;
            box-sizing: border-box;
        }}

        header {{
            background: #2c3e50;
            color: #fff;
            padding: 10px 0;
            text-align: center;
            box-shadow: 0 2px 5px rgba(0, 0, 0, 0.2);
            margin-bottom: 20px;
            border-radius: 8px;
        }}

        header h1 {{
            font-size: 2.5em;
            margin: 0;
            font-weight: 500;
        }}

        .card {{
            background: #fff;
            box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
            border-radius: 8px;
            margin-bottom: 30px;
            overflow: hidden;
            transition: transform 0.3s ease;
            page-break-inside: avoid;
        }}

        .card:hover {{
            transform: translateY(-5px);
        }}

        .card-header {{
            background: #3498db;
            color: #fff;
            padding: 15px 20px;
            font-size: 1.4em;
            font-weight: 500;
            border-bottom: 1px solid rgba(0, 0, 0, 0.1);
            page-break-after: avoid;
        }}

        .task-content {{
            padding: 20px;
            font-size: 1.1em;
            color: #555;
        }}

        .code-container {{
            background: #282c34;
            padding: 20px;
            overflow: auto;
            border-bottom-left-radius: 8px;
            border-bottom-right-radius: 8px;
            page-break-inside: avoid;
        }}

        pre {{
            margin: 0;
            font-family: 'Fira Code', monospace;
            font-size: 1.1em;
            line-height: 1.45;
            color: #abb2bf;
            white-space: pre-wrap;
            word-break: break-all;
        }}

        .highlight .hll {{ background-color: #495162 }}
        .highlight .c {{ color: #6b7a8e }}
        .highlight .err {{ color: #960050; background-color: #1e0010 }}
        .highlight .k {{ color: #c678dd }}
        .highlight .l {{ color: #d19a66 }}
        .highlight .n {{ color: #abb2bf }}
        .highlight .o {{ color: #e06c75 }}
        .highlight .p {{ color: #abb2bf }}
        .highlight .cm {{ color: #6b7a8e }}
        .highlight .cp {{ color: #6b7a8e }}
        .highlight .c1 {{ color: #6b7a8e }}
        .highlight .cs {{ color: #a6accd }}
        .highlight .gd {{ color: #e06c75 }}
        .highlight .ge {{ font-style: italic }}
        .highlight .gi {{ color: #98c379 }}
        .highlight .gs {{ font-weight: bold }}
        .highlight .gu {{ color: #c678dd }}
        .highlight .kc {{ color: #c678dd }}
        .highlight .kd {{ color: #c678dd }}
        .highlight .kn {{ color: #e06c75 }}
        .highlight .kp {{ color: #c678dd }}
        .highlight .kr {{ color: #c678dd }}
        .highlight .kt {{ color: #56b6c2 }}
        .highlight .ld {{ color: #98c379 }}
        .highlight .m {{ color: #d19a66 }}
        .highlight .s {{ color: #98c379 }}
        .highlight .na {{ color: #e5c07b }}
        .highlight .nb {{ color: #abb2bf }}
        .highlight .nc {{ color: #e5c07b }}
        .highlight .no {{ color: #61afef }}
        .highlight .nd {{ color: #abb2bf }}
        .highlight .ni {{ color: #61afef }}
        .highlight .ne {{ color: #e06c75 }}
        .highlight .nf {{ color: #61afef }}
        .highlight .nl {{ color: #abb2bf }}
        .highlight .nn {{ color: #abb2bf }}
        .highlight .nx {{ color: #abb2bf }}
        .highlight .py {{ color: #abb2bf }}
        .highlight .nt {{ color: #e06c75 }}
        .highlight .nv {{ color: #abb2bf }}
        .highlight .ow {{ color: #e06c75 }}
        .highlight .w {{ color: #abb2bf }}
        .highlight .mb {{ color: #d19a66 }}
        .highlight .mf {{ color: #d19a66 }}
        .highlight .mh {{ color: #d19a66 }}
        .highlight .mi {{ color: #d19a66 }}
        .highlight .mo {{ color: #d19a66 }}
        .highlight .sa {{ color: #98c379 }}
        .highlight .sb {{ color: #98c379 }}
        .highlight .sc {{ color: #98c379 }}
        .highlight .dl {{ color: #98c379 }}
        .highlight .sd {{ color: #6b7a8e }}
        .highlight .s2 {{ color: #98c379 }}
        .highlight .se {{ color: #d19a66 }}
        .highlight .sh {{ color: #98c379 }}
        .highlight .si {{ color: #e5c07b }}
        .highlight .sx {{ color: #98c379 }}
        .highlight .sr {{ color: #98c379 }}
        .highlight .s1 {{ color: #98c379 }}
        .highlight .ss {{ color: #98c379 }}
        .highlight .bp {{ color: #abb2bf }}
        .highlight .fm {{ color: #61afef }}
        .highlight .vc {{ color: #abb2bf }}
        .highlight .vg {{ color: #abb2bf }}
        .highlight .vi {{ color: #abb2bf }}
        .highlight .vm {{ color: #abb2bf }}
        .highlight .il {{ color: #d19a66 }}

        .highlight {{
            display: flex;
            background: #282c34;
            padding: 14px;
            border-radius: 5px;
            overflow: auto;
            page-break-inside: avoid;
        }}
        
        .linenos {{
            color: #6b7a8e;
            padding-right: 15px;
            border-right: 1px solid #495162;
            margin-right: 15px;
            user-select: none;
            text-align: right;
            line-height: 1;
            font-size: 13px !important; 
            min-width: 30px;
        }}
        
        .code {{
            flex: 1;
            overflow-x: auto;
            font-size: 13px !important;
        }}
        
        .line {{
            line-height: 1.5;
            white-space: pre;
            font-family: 'Fira Code', monospace;
            font-size: 0.95em;
        }}

        .lineno, .line {{
            line-height: 1.5 !important;
            vertical-align: top;
            font-size: 13px !important;
        }}

        .task-content {{
            padding: 15px;
            font-size: 0.95em;
        }}
        
        .code-container {{
            overflow: auto;
        }}

        .keep-together {{
            page-break-inside: avoid;
        }}
        
        .code-block {{
            page-break-before: auto;
            page-break-after: auto;
            page-break-inside: avoid;
        }}
    </style>
    <link href="https://fonts.googleapis.com/css2?family=Roboto:wght@400;500&family=Fira+Code&display=swap" rel="stylesheet">
</head>
<body>
    <header>
        <div class="container">
            <h1>{title}</h1>
        </div>
    </header>

    <div class="container">
        <div class="card">
            <div class="card-header">Задание #{x}</div>
            <div class="task-content">
                {task_content}
            </div>
        </div>
        <div class="card keep-together">
            <div class="card-header">Код программы</div>
            <div class="code-container code-block">
                <pre>{highlighted_code}</pre>
            </div>
        </div>
    </div>
</body>
</html>
"""
    html_file = 'temp.html'
    with open(html_file, 'w', encoding='utf-8') as file:
        file.write(html_content)
    
    # Получение пути к wkhtmltopdf из конфига
    path_to_wkhtmltopdf = config.get('PATHS', 'wkhtmltopdf', fallback=r'C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe')
    
    config_pdfkit = pdfkit.configuration(wkhtmltopdf=path_to_wkhtmltopdf)

    options = {
        'margin-top': '5mm',
        'margin-right': '5mm',
        'margin-bottom': '5mm',
        'margin-left': '5mm',
        'encoding': 'UTF-8',
        'quiet': '',
        'page-size': 'A2',
        'dpi': 300,
        'zoom': 0.95,
    }
    
    try:
        pdfkit.from_file(html_file, output_file, configuration=config_pdfkit, options=options)
        print(f"Файл {output_file} успешно создан.")
    except Exception as e:
        print(f"Ошибка при создании PDF: {e}")
    finally:
        if os.path.exists(html_file):
            os.remove(html_file)

def main():
    parser = argparse.ArgumentParser(description='Конвертер Python кода в PDF с условием задачи')
    parser.add_argument('input', help='Входной .py файл')
    parser.add_argument('output', help='Выходной .pdf файл')
    parser.add_argument('--title', default='Школково', help='Название пробника')
    parser.add_argument('--number', required=True, help='Номер задания')
    
    args = parser.parse_args()
    
    config = get_config()
    convert_py_to_pdf(args.input, args.output, args.title, args.number, config)

if __name__ == "__main__":
    config = get_config()
    title = 'Школково'# Название пробника
    input_file = '27.py' #Ваш код
    output_file = '27.pdf' # Название pdf на выходе
    number = '27'# Номер из егэ
    convert_py_to_pdf(input_file, output_file, title, number, config)