-- Layout rules for the PDF (report.md stays plain Markdown).

local function room(lines)
  return pandoc.RawBlock("latex", string.format("\\needspace{%d\\baselineskip}", lines))
end

local function table_rows(tbl)
  local rows = 0
  for _, body in ipairs(tbl.bodies) do rows = rows + #body.body end
  return rows
end

local function para_lines(para)
  return math.ceil(#pandoc.utils.stringify(para) / 95)
end

-- Sections that start on a new page: the full system (its own chapter of results), the Discussion
-- and the closing page (Reproducibility, then the References, which stay whole on that page).
local NEW_PAGE = {["the-full-turtle-system"] = true, discussion = true, reproducibility = true}

function Pandoc(doc)
  local out = pandoc.List()
  local blocks = doc.blocks
  for i, block in ipairs(blocks) do
    local prev, nxt = blocks[i - 1], blocks[i + 1]
    if block.t == "Header" and NEW_PAGE[block.identifier] then
      out:insert(pandoc.RawBlock("latex", "\\clearpage"))
    elseif block.t == "Header" and not (prev and prev.t == "Header") then
      -- A heading, or a chain of headings, stays with the table or first paragraph below it.
      local j = i
      while blocks[j] and blocks[j].t == "Header" do j = j + 1 end
      if blocks[j] and blocks[j].t == "Table" then
        out:insert(room(table_rows(blocks[j]) + 4 + 2 * (j - i)))
      elseif blocks[j] and blocks[j].t == "Para" then
        out:insert(room(para_lines(blocks[j]) + 2 * (j - i) + 1))
      end
    elseif block.t == "Para" and nxt and nxt.t == "Table" and not (prev and (prev.t == "Table" or prev.t == "Header")) then
      -- A paragraph that introduces a table stays with it.
      out:insert(room(para_lines(block) + table_rows(nxt) + 5))
    elseif block.t == "Table" and not (prev and (prev.t == "Header" or prev.t == "Para")) then
      -- A table is kept on one page instead of splitting after its header.
      out:insert(room(table_rows(block) + 4))
    end
    out:insert(block)
  end
  doc.blocks = out
  return doc
end
