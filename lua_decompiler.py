#!/usr/bin/env python3
"""
Скрипт для декомпиляции Lua байткода
Поддерживает несколько методов декомпиляции
"""

import sys
import os
import subprocess
import struct
from pathlib import Path


class LuaDecompiler:
    def __init__(self, input_file, output_file=None):
        self.input_file = input_file
        self.output_file = output_file or self.generate_output_filename()
        
    def generate_output_filename(self):
        """Генерирует имя выходного файла"""
        path = Path(self.input_file)
        return str(path.parent / f"{path.stem}_decompiled.lua")
    
    def read_file(self):
        """Читает входной файл"""
        try:
            with open(self.input_file, 'rb') as f:
                return f.read()
        except FileNotFoundError:
            print(f"❌ Ошибка: файл '{self.input_file}' не найден")
            sys.exit(1)
        except Exception as e:
            print(f"❌ Ошибка чтения файла: {e}")
            sys.exit(1)
    
    def check_lua_bytecode(self, data):
        """Проверяет, является ли файл Lua байткодом"""
        # Lua 5.1-5.4 signature
        lua_signatures = [
            b'\x1bLua',  # Стандартная сигнатура Lua
            b'LuaQ',     # Альтернативная сигнатура
        ]
        
        for sig in lua_signatures:
            if data.startswith(sig):
                return True
        return False
    
    def try_unluac_decompile(self):
        """Пытается использовать unluac для декомпиляции"""
        try:
            # Проверяем наличие unluac
            result = subprocess.run(
                ['which', 'unluac'],
                capture_output=True,
                text=True
            )
            
            if result.returncode != 0:
                return False, "unluac не установлен"
            
            # Запускаем unluac
            result = subprocess.run(
                ['unluac', self.input_file],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode == 0 and result.stdout:
                return True, result.stdout
            else:
                return False, result.stderr or "Неизвестная ошибка unluac"
                
        except subprocess.TimeoutExpired:
            return False, "Timeout при декомпиляции"
        except Exception as e:
            return False, f"Ошибка: {e}"
    
    def try_luadec_decompile(self):
        """Пытается использовать luadec для декомпиляции"""
        try:
            result = subprocess.run(
                ['which', 'luadec'],
                capture_output=True,
                text=True
            )
            
            if result.returncode != 0:
                return False, "luadec не установлен"
            
            result = subprocess.run(
                ['luadec', self.input_file],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode == 0 and result.stdout:
                return True, result.stdout
            else:
                return False, result.stderr or "Ошибка luadec"
                
        except Exception as e:
            return False, f"Ошибка: {e}"
    
    def parse_bytecode_info(self, data):
        """Парсит информацию из байткода"""
        info = []
        info.append("=== Информация о Lua байткоде ===\n")
        
        if len(data) < 12:
            return "Файл слишком мал для анализа"
        
        # Сигнатура
        signature = data[:4]
        info.append(f"Сигнатура: {signature}")
        
        if signature == b'\x1bLua':
            version = data[4]
            info.append(f"Версия Lua: 5.{version - 0x50}")
            
            format_version = data[5] if len(data) > 5 else 0
            info.append(f"Формат: {format_version}")
            
            # Пытаемся найти строковые константы
            info.append("\n=== Поиск строковых констант ===")
            strings = self.extract_strings(data)
            if strings:
                info.append(f"Найдено строк: {len(strings)}\n")
                for i, s in enumerate(strings[:50], 1):  # Первые 50 строк
                    info.append(f"  [{i}] {s}")
                if len(strings) > 50:
                    info.append(f"  ... и еще {len(strings) - 50} строк")
            else:
                info.append("Строки не найдены")
        
        return "\n".join(info)
    
    def extract_strings(self, data):
        """Извлекает читаемые строки из байткода"""
        strings = []
        current_string = []
        min_length = 4
        
        for byte in data:
            if 32 <= byte <= 126 or byte in (9, 10, 13):  # Печатные символы
                current_string.append(chr(byte))
            else:
                if len(current_string) >= min_length:
                    strings.append(''.join(current_string))
                current_string = []
        
        if len(current_string) >= min_length:
            strings.append(''.join(current_string))
        
        return strings
    
    def decompile(self):
        """Основной метод декомпиляции"""
        print(f"🔍 Анализ файла: {self.input_file}")
        
        # Читаем файл
        data = self.read_file()
        file_size = len(data)
        print(f"📊 Размер файла: {file_size} байт")
        
        # Проверяем тип файла
        is_bytecode = self.check_lua_bytecode(data)
        
        if is_bytecode:
            print("✅ Обнаружен Lua байткод")
        else:
            # Проверяем, может это текстовый Lua файл
            try:
                text = data.decode('utf-8')
                print("📄 Файл содержит текстовый Lua код")
                self.save_output(text)
                print(f"✅ Код сохранен в: {self.output_file}")
                return
            except:
                print("⚠️ Неизвестный формат файла")
        
        decompiled_code = None
        
        # Пытаемся декомпилировать разными методами
        print("\n🔧 Попытка декомпиляции с помощью unluac...")
        success, result = self.try_unluac_decompile()
        if success:
            print("✅ Успешно декомпилировано с помощью unluac")
            decompiled_code = result
        else:
            print(f"❌ unluac: {result}")
        
        if not decompiled_code:
            print("\n🔧 Попытка декомпиляции с помощью luadec...")
            success, result = self.try_luadec_decompile()
            if success:
                print("✅ Успешно декомпилировано с помощью luadec")
                decompiled_code = result
            else:
                print(f"❌ luadec: {result}")
        
        # Если декомпиляция не удалась, извлекаем информацию
        if not decompiled_code:
            print("\n⚠️ Автоматическая декомпиляция не удалась")
            print("📝 Извлечение доступной информации из байткода...\n")
            decompiled_code = self.parse_bytecode_info(data)
            decompiled_code += "\n\n-- ПРИМЕЧАНИЕ: Это не полная декомпиляция, а извлеченная информация\n"
            decompiled_code += "-- Для полной декомпиляции установите unluac или luadec\n"
        
        # Сохраняем результат
        self.save_output(decompiled_code)
        print(f"\n✅ Результат сохранен в: {self.output_file}")
        
    def save_output(self, content):
        """Сохраняет декомпилированный код"""
        try:
            with open(self.output_file, 'w', encoding='utf-8') as f:
                f.write(content)
        except Exception as e:
            print(f"❌ Ошибка сохранения файла: {e}")
            sys.exit(1)


def print_usage():
    """Выводит справку по использованию"""
    print("""
╔═══════════════════════════════════════════════════════════╗
║           Декомпилятор Lua байткода                       ║
╚═══════════════════════════════════════════════════════════╝

Использование:
    python lua_decompiler.py <входной_файл> [выходной_файл]

Примеры:
    python lua_decompiler.py script.luac
    python lua_decompiler.py script.luac decompiled.lua

Описание:
    Скрипт пытается декомпилировать Lua байткод обратно в
    исходный код. Поддерживает несколько методов декомпиляции.

Требования (опционально):
    - unluac: для декомпиляции Lua 5.1-5.2
    - luadec: альтернативный декомпилятор

Установка декомпиляторов:
    # unluac (Java)
    wget https://sourceforge.net/projects/unluac/files/unluac_2015_06_13.jar
    # Использование: java -jar unluac.jar file.luac
    
    # luadec (компиляция из исходников)
    git clone https://github.com/viruscamp/luadec
    cd luadec && make
""")


def main():
    if len(sys.argv) < 2:
        print_usage()
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    if not os.path.exists(input_file):
        print(f"❌ Ошибка: файл '{input_file}' не найден")
        sys.exit(1)
    
    decompiler = LuaDecompiler(input_file, output_file)
    decompiler.decompile()


if __name__ == "__main__":
    main()
