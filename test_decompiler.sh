#!/bin/bash

# Тестовый скрипт для демонстрации декомпилятора

echo "╔═══════════════════════════════════════════════════════════╗"
echo "║     Тест декомпилятора Lua                                ║"
echo "╚═══════════════════════════════════════════════════════════╝"
echo ""

# Проверяем наличие luac
if command -v luac &> /dev/null; then
    echo "✅ luac найден, создаем тестовый байткод..."
    luac -o example.luac example.lua
    echo "✅ Создан example.luac"
    echo ""
    echo "--- Тест 1: Декомпиляция байткода ---"
    python3 lua_decompiler.py example.luac
    echo ""
else
    echo "⚠️ luac не найден, компиляция пропущена"
    echo ""
fi

echo "--- Тест 2: Работа с текстовым файлом ---"
python3 lua_decompiler.py example.lua test_output.lua
echo ""

echo "--- Тест 3: Справка ---"
python3 lua_decompiler.py
echo ""

echo "✅ Все тесты завершены!"
