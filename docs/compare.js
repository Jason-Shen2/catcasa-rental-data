(() => {
  "use strict"
  const byId = id => document.getElementById(id)
  const records = JSON.parse(byId("line-counts").textContent)
  const start = byId("first-line")
  const cap = byId("line-cap")
  const table = byId("compare").tBodies[0]
  const info = byId("line-info")
  const count = n => n + (n === 1 ? " ad" : " ads")
  function update() {
    const line = start.value
    const ceiling = Number(cap.value)
    const rows = []
    let base = 0
    for (const [a, b, c, x, y, shared] of records) {
      if (ceiling !== c || (line !== a && line !== b)) continue
      const alternative = line === a ? b : a
      const total = line === a ? y : x
      base = line === a ? x : y
      rows.push([alternative, total, shared, total - shared, x + y - shared])
    }
    const best = Math.max(...rows.map(r => r[3]))
    const leaders = rows.filter(row => row[3] === best).map(row => row[0])
    const subject = leaders.length === 1 ? leaders[0] + " adds" : leaders.join(" and ") + " each add"
    info.textContent = line + " has " + count(base) + " at €" + ceiling + " or less. " +
      (best ? subject + " " + best + " more, bringing the pair to " + (base + best) + " distinct IDs."
        : "No other line adds a new ad at this ceiling.")
    table.replaceChildren(...rows.map(row => {
      const tr = document.createElement("tr")
      row.forEach((value, index) => {
        const cell = document.createElement(index === 0 ? "th" : "td")
        if (index === 0) cell.scope = "row"
        if (index === 3) cell.append(document.createElement("strong"))
        ;(cell.firstChild || cell).textContent = value
        tr.append(cell)
      })
      return tr
    }))
  }
  start.addEventListener("change", update)
  cap.addEventListener("change", update)
  update()
  byId("line-filters").hidden = false
})()
