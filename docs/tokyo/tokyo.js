(() => {
  "use strict"
  const get = id => document.getElementById(id)
  const data = JSON.parse(get("data").textContent)
  const t = JSON.parse(get("labels").textContent)
  const controls = {kind:"private", cap:"65000", walk:"any", max:"80000", sort:"near"}
  const grid = get("placesTable").tBodies[0]
  const rows = [...grid.rows]
  const pretty = n => n.toLocaleString("en-US")
  const title = id => get(id).selectedOptions[0].textContent
  const nameOrder = new Intl.Collator(t.lang)
  const canonical = document.querySelector('link[rel="canonical"]').href
  let current = "", toast, pending, region = false

  function costs() {
    const key = get("cap").value + "-" + get("walk").value
    const group = data.budget[key]
    const kind = get("kind").value
    const n = group[kind]
    get("selection").textContent = t.names[kind]
    get("chip").textContent = title("cap")
    for (const bar of get("bars").children) {
      const v = n[Number(bar.dataset.col)]
      bar.querySelector("strong").textContent = t.within.replace("{total}", pretty(n[0])).replace("{n}",pretty(v))
      bar.querySelector(".track div").style.width = (n[0] ? 100 * v / n[0] : 0).toFixed(3) + "%"
    }
    const partial = n[3] - n[4]
    get("cut").textContent = partial ? (partial === 1 ? t.crossOne : t.cut).replace("{cross}",pretty(partial)) : t.stable
    get("all").hidden = kind !== "all"
    for (const row of get("results").tBodies[0].rows) {
      row.classList.toggle("current", row.dataset.kind === kind)
      const values = group[row.dataset.kind]
      for (const [i,col] of [0,1,3,4].entries()) row.cells[i+1].textContent = pretty(values[col])
    }
  }

  function places() {
    const set = data.areas[get("max").value]
    const sort = get("sort").value
    get("areaCeiling").textContent = title("max")
    const ordered = [...rows].sort((a,b) => {
      const x = a.dataset.code, y = b.dataset.code
      let d = 0
      if (sort === "median") d = data.locations[x][2] - data.locations[y][2]
      if (sort === "hits") d = set[y][1] - set[x][1]
      if (sort === "near") d = set[y][3] - set[x][3]
      if (sort === "name") d = nameOrder.compare(a.cells[0].firstChild.textContent,b.cells[0].firstChild.textContent)
      return d || (x < y ? -1 : x > y ? 1 : 0)
    })
    for (const row of ordered) {
      const [total,fit,upper,near] = set[row.dataset.code]
      row.cells[3].textContent = pretty(fit)
      row.cells[4].textContent = pretty(upper)
      row.cells[5].firstElementChild.textContent = pretty(near)
      row.querySelector(".meter").style.setProperty("--pct",(100 * near / total).toFixed(3)+"%")
    }
    grid.replaceChildren(...ordered)
  }

  function share(save) {
    const args = new URLSearchParams()
    for (const id in controls) args.set(id,get(id).value)
    if (region) args.set("view","places")
    const hash = "#" + args.toString()
    current = canonical + hash
    clearTimeout(pending)
    if (save && location.hash !== hash) {
      pending = setTimeout(() => {
        try { history.replaceState(null,"",hash) } catch { /* Copy still works from a local file. */ }
      }, 90)
    }
    for (const link of get("locale").querySelectorAll("a")) link.href = link.href.split("#")[0] + hash
    clearTimeout(toast)
    for (const el of document.querySelectorAll("[data-copy]")) el.textContent = t.copy
    get("fallback").hidden = true
  }

  function init() {
    const query = new URLSearchParams(location.hash.slice(1))
    for (const [id,def] of Object.entries(controls)) {
      const field = get(id), pick = query.get(id)
      field.value = [...field.options].some(o=>o.value===pick) ? pick : def
    }
    region = query.get("view") === "places"
    costs()
    places()
    share(false)
    if (region) requestAnimationFrame(() => get("places").scrollIntoView({block:"start"}))
  }
  async function copy(e) {
    const button = e.currentTarget
    region = !!button.closest("#places")
    share(false)
    const chosen = current
    try {
      await navigator.clipboard.writeText(chosen)
      if (current !== chosen) return
      clearTimeout(toast)
      button.textContent = t.copied
      toast = setTimeout(() => {
        for (const el of document.querySelectorAll("[data-copy]")) el.textContent = t.copy
      },2300)
    } catch {
      get("fallback").hidden = false
      get("clipboard").value = current
      get("clipboard").select()
    }
  }
  init()
  for (const id in controls) {
    get(id).disabled = false
    get(id).addEventListener("change", () => {
      region = id === "max" || id === "sort"
      if (region) places()
      else costs()
      share(true)
    })
  }
  window.addEventListener("hashchange",init)
  get("print").addEventListener("click",() => window.print())
  get("print").hidden = false
  for (const button of document.querySelectorAll("[data-copy]")) {
    button.addEventListener("click",copy)
    button.hidden = false
  }
})()
