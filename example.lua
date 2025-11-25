-- Пример простого Lua скрипта для тестирования

function hello(name)
    print("Привет, " .. name .. "!")
    return "Добро пожаловать"
end

function calculate(a, b)
    local sum = a + b
    local product = a * b
    return sum, product
end

-- Основной код
local player_name = "Игрок"
local score = 100

hello(player_name)

local sum, product = calculate(10, 20)
print("Сумма: " .. sum)
print("Произведение: " .. product)

-- Таблица с данными
local game_config = {
    difficulty = "normal",
    sound_enabled = true,
    graphics = "high",
    players = {
        {name = "Player1", level = 5},
        {name = "Player2", level = 3}
    }
}

print("Конфигурация игры загружена")
