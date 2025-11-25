#!/usr/bin/env python3
"""
Простой пример использования декомпилятора Lua из другого Python скрипта
"""

from lua_decompiler import LuaDecompiler
import sys

def main():
    print("=" * 60)
    print("  Пример использования LuaDecompiler как модуля")
    print("=" * 60)
    print()
    
    # Пример 1: Базовое использование
    print("📌 Пример 1: Базовая декомпиляция")
    print("-" * 60)
    
    decompiler = LuaDecompiler("example.lua", "output1.lua")
    decompiler.decompile()
    
    print()
    
    # Пример 2: Автоматическое имя файла
    print("📌 Пример 2: Автоматическое имя выходного файла")
    print("-" * 60)
    
    decompiler2 = LuaDecompiler("example.lua")
    print(f"Выходной файл будет: {decompiler2.output_file}")
    
    print()
    
    # Пример 3: Чтение байткода
    print("📌 Пример 3: Анализ файла")
    print("-" * 60)
    
    decompiler3 = LuaDecompiler("example.lua")
    data = decompiler3.read_file()
    print(f"Размер файла: {len(data)} байт")
    
    is_bytecode = decompiler3.check_lua_bytecode(data)
    if is_bytecode:
        print("Тип: Lua байткод")
    else:
        print("Тип: Текстовый файл")
    
    # Извлекаем строки
    strings = decompiler3.extract_strings(data)
    print(f"Найдено строк: {len(strings)}")
    if strings:
        print("Первые 5 строк:")
        for s in strings[:5]:
            print(f"  - {s}")
    
    print()
    print("=" * 60)
    print("✅ Примеры завершены!")
    print("=" * 60)

if __name__ == "__main__":
    main()
