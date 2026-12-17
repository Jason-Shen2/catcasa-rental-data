(() => {
  "use strict"
  const element = id => document.getElementById(id)
  const groups = JSON.parse(element("observations").textContent)
  const mode = element("mode")
  const ceiling = element("ceiling")
  const area = element("area")
  const filters = element("filters")
  const body = element("results").tBodies[0]
  const normalize = value => value.normalize("NFD").replace(/\p{M}/gu, "").trim().toLowerCase()
  const options = () => new Set(Array.from(mode.options, option => option.value))

  function update() {
    const search = normalize(area.value)
    const rows = groups.filter(group => group.mode === mode.value &&
      normalize(group.scope + " " + group.area).includes(search))
    const fragment = document.createDocumentFragment()
    for (const group of rows) {
      const h = group.counts[ceiling.value]
      const cells = [group.area, group.scope, h, group.n, (100 * h / group.n).toFixed(1) + "%"]
      const tr = document.createElement("tr")
      cells.forEach((value, index) => {
        const cell = document.createElement(index ? "td" : "th")
        if (!index) cell.scope = "row"
        cell.textContent = String(value)
        tr.append(cell)
      })
      fragment.append(tr)
    }
    body.replaceChildren(fragment)
    const description = [mode.selectedOptions[0].text, ceiling.selectedOptions[0].text + " or less"]
    const count = rows.length === 1 ? "1 group" : rows.length + " groups"
    element("summary").textContent = rows.length
      ? [count, ...description].join(" · ")
      : "No published group matches. Clear the search or try a different housing type."
    const scroller = body.closest(".scroll")
    scroller.scrollTop = 0
    scroller.scrollLeft = 0
  }

  function setMode(amount) {
    const current = groups.find(group => group.mode === mode.value)
    const currency = mode.value.slice(0, 3)
    const fmt = new Intl.NumberFormat("en-US", {style: "currency", currency, maximumFractionDigits: 0})
    const values = Object.keys(current.counts).sort((a, b) => Number(a) - Number(b))
    ceiling.replaceChildren(...values.map(value => new Option(fmt.format(Number(value)), value)))
    ceiling.value = values.includes(amount) ? amount : mode.selectedOptions[0].dataset.start
    update()
  }

  function restore() {
    const params = new URLSearchParams(location.hash.slice(1))
    mode.value = options().has(params.get("type")) ? params.get("type") : "EUR-room"
    area.value = ""
    setMode(params.get("max"))
  }

  function save() {
    // Only the published type and rent ceiling are shareable. Free text stays out of the URL.
    const params = new URLSearchParams({type: mode.value, max: ceiling.value})
    if (location.protocol === "https:" || location.protocol === "http:") {
      history.replaceState(null, "", "#" + params)
    }
  }

  mode.addEventListener("change", () => {
    area.value = ""
    setMode()
    save()
  })
  ceiling.addEventListener("change", () => { update(); save() })
  area.addEventListener("input", update)
  filters.addEventListener("submit", event => event.preventDefault())
  filters.addEventListener("reset", event => {
    event.preventDefault()
    mode.value = "EUR-room"
    area.value = ""
    setMode()
    save()
  })
  window.addEventListener("hashchange", restore)
  restore()
  filters.hidden = false
})()
