-- Hours from UTC, without summer time
local HOME = 1
local CITIES = { { "London", 0 }, { "New York", -5 }, { "Tokyo", 9 }, { "Sydney", 11 } }

local WIDTH, ROW = 220, 34
local HEIGHT = #CITIES * ROW + 24

ui.window(WIDTH, HEIGHT)
ui.panel("back", { width = WIDTH, height = HEIGHT, radius = "theme", glass = true, color = "widget/80", border = "widgetBorder" })
for i, city in ipairs(CITIES) do
  local y = 18 + (i - 1) * ROW
  ui.text("name" .. i, { x = 18, y = y + 3, width = 110, size = 14, text = tr(city[1]), color = "muted" })
  ui.text("time" .. i, { x = WIDTH - 98, y = y, width = 80, size = 18, weight = 600, align = "right", color = "text" })
end

function update()
  local t = clock.now()
  for i, city in ipairs(CITIES) do
    ui.set("time" .. i, "text", string.format("%d:%02d", (t.hour + city[2] - HOME) % 24, t.min))
  end
end
