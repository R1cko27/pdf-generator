# Python to PDF Converter

Конвертер Python кода в PDF с автоматическим добавлением условия задачи с сайта shkolkovo.online.
![PDF Converter](https://raw.githubusercontent.com/R1cko27/pdf-generator/refs/heads/main/img/image.png)
## 📋 Требования

Перед использованием необходимо установить:

### 1. Python 3.7+
Скачайте с официального сайта: https://www.python.org/downloads/

### 2. wkhtmltopdf
**Обязательно для работы!** Без этого программа не сможет создавать PDF файлы.

#### Windows:
1. Скачайте установщик: https://wkhtmltopdf.org/downloads.html
2. Установите в папку по умолчанию: `C:\Program Files\wkhtmltopdf\`
3. Или укажите путь в файле `config.ini`

#### Linux (Ubuntu/Debian):
```bash
sudo apt-get update
sudo apt-get install wkhtmltopdf
