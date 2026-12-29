-- PDF-only layout rules. README remains the source of report content.
-- Pandoc injects its API into the filter runtime.
---@diagnostic disable-next-line: undefined-global
local pandoc = pandoc

function Header(el)
  local title = pandoc.utils.stringify(el.content)
  if (el.level == 2 and (title:match("^3%.") or title:match("^5%.")))
      or (el.level == 3 and title:match("^5%.2 "))
      or (el.level == 4 and title:match("^5%.2%.[234]")) then
    return {pandoc.RawBlock("typst", "#pagebreak(weak: true)"), el}
  end
end

function Para(el)
  if pandoc.utils.stringify(el.content):match("^姓名：") then
    local body = pandoc.write(pandoc.Pandoc({el}), "typst")
    return pandoc.RawBlock("typst",
      "#align(center)[#text(font: \"PingFang SC\", size: 10pt)[" .. body .. "]]")
  end
end

function Image(el)
  -- Typst resolves leading slashes against the explicit project root.
  if not el.src:match("^/") and not el.src:match("^%a[%w+.-]*:") then
    el.src = "/" .. el.src
  end
  return el
end
