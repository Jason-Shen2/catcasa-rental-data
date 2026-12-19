/* Leave the entire list usable without scripts. A shared fragment only contains
   the selected city and language. Free text stays in the search box. */
(function () {
  "use strict";
  const el = id => document.getElementById("rd-" + id);
  const city = el("city"), language = el("lang"), query = el("keywords");
  const clean = s => s.normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase().replace(/[- /·、，,]+/g," ").trim();
  const labels = {"en":["Studies and tools","Subscribe via Atom","Explore {studies} studies and {tools} calculators, maps and worksheets. Choose a city or language to narrow the list. Each language link opens that edition.","City","All cities","Language","All languages","Search this collection","Clear filters","Link to this selection","No matches. Try another term or change the city or language.","{n} of {t} resources","Bocconi, Jussieu, deposit…"],
    "zh":["研究与工具","订阅 Atom","这里有 {studies} 篇研究和 {tools} 个工具。按城市或语言筛选，点击语言名称即可直达对应版本。","城市","全部城市","语言","全部语言","搜索研究与工具","清除筛选","显示分享链接","没有符合条件的条目。可以换个词，或更改城市和语言。","已显示 {n} 项，共 {t} 项","博科尼、押金、地铁…"],
    "it":["Studi e strumenti","Iscriviti via Atom","Consulta {studies} studi e {tools} strumenti tra mappe, fogli di lavoro e calcolatori. Filtra per città o lingua e apri la versione che preferisci.","Città","Tutte le città","Lingua","Tutte le lingue","Cerca tra le risorse","Azzera filtri","Link alla selezione","Nessun risultato. Cambia parola, città o lingua.","{n} risorse su {t}","Bocconi, Jussieu, anticipo…"],
    "fr":["Études et outils","S’abonner via Atom","Parcourez {studies} études et {tools} outils. Filtrez par ville ou par langue pour ouvrir la version de votre choix.","Ville","Toutes les villes","Langue","Toutes les langues","Rechercher","Effacer les filtres","Lien vers la sélection","Aucun résultat. Essayez un autre mot, une autre ville ou une autre langue.","{n} ressources sur {t}","Milan, Paris, Jussieu…"],
    "pt":["Estudos e ferramentas","Subscrever via Atom","Consulta {studies} estudos e {tools} ferramentas. Filtra por cidade ou idioma para abrir a versão que preferires.","Cidade","Todas as cidades","Idioma","Todos os idiomas","Pesquisar na coleção","Limpar filtros","Ligação para a seleção","Sem resultados. Tenta outra palavra, cidade ou idioma.","{n} de {t} recursos","Porto, Lisboa, renda…"],
    "es":["Estudios y herramientas","Suscribirse vía Atom","Consulta {studies} estudios y {tools} herramientas. Filtra por ciudad o idioma para abrir la versión que prefieras.","Ciudad","Todas las ciudades","Idioma","Todos los idiomas","Buscar en la colección","Borrar filtros","Enlace a esta selección","Sin resultados. Prueba con otra palabra, ciudad o idioma.","{n} de {t} recursos","Valencia, Madrid, alquiler…"],
    "de":["Studien und Werkzeuge","Atom-Feed abonnieren","Die Sammlung umfasst {studies} Studien und {tools} Werkzeuge. Wähle eine Stadt und eine Sprache aus.","Stadt","Alle Städte","Sprache","Alle Sprachen","Sammlung durchsuchen","Filter löschen","Link zur Auswahl","Keine Treffer. Ändere den Suchbegriff, die Stadt oder die Sprache.","{n} von {t} Einträgen","Berlin, Studio, Warmmiete…"],
    "ja":["調査とツール","Atom で購読","{studies} 件の調査と {tools} 件のツールを掲載しています。都市や言語を選ぶと、該当する資料を絞り込めます。","都市","すべての都市","言語","すべての言語","資料を検索","絞り込みを解除","この一覧へのリンク","該当する資料がありません。語句、都市または言語を変更してください。","全 {t} 件中 {n} 件を表示","東京、個室、家賃…"]};
  const names = {"zh":["柏林","博洛尼亚","佛罗伦萨","加埃塔","里斯本","马德里","米兰","蒙特西尔瓦诺","奥斯图尼","帕多瓦","巴黎","佩斯卡拉","波尔图","罗马","东京","都灵","瓦伦西亚","维莫德罗内","阿尔盖罗"],
    "ja":["ベルリン","ボローニャ","フィレンツェ","ガエータ","リスボン","マドリード","ミラノ","モンテジルヴァーノ","オストゥーニ","パドヴァ","パリ","ペスカーラ","ポルト","ローマ","東京","トリノ","バレンシア","ヴィモドローネ","アルゲーロ"],
    "it":["Berlino","Bologna","Firenze","Gaeta","Lisbona","Madrid","Milano","Montesilvano","Ostuni","Padova","Parigi","Pescara","Porto","Roma","Tokyo","Torino","Valencia","Vimodrone","Alghero"],
    "fr":["Berlin","Bologne","Florence","Gaète","Lisbonne","Madrid","Milan","Montesilvano","Ostuni","Padoue","Paris","Pescara","Porto","Rome","Tokyo","Turin","Valence","Vimodrone","Alghero"],
    "pt":["Berlim","Bolonha","Florença","Gaeta","Lisboa","Madrid","Milão","Montesilvano","Ostuni","Pádua","Paris","Pescara","Porto","Roma","Tóquio","Turim","Valência","Vimodrone","Alghero"],
    "es":["Berlín","Bolonia","Florencia","Gaeta","Lisboa","Madrid","Milán","Montesilvano","Ostuni","Padua","París","Pescara","Oporto","Roma","Tokio","Turín","Valencia","Vimodrone","Alghero"],
    "de":["Berlin","Bologna","Florenz","Gaeta","Lissabon","Madrid","Mailand","Montesilvano","Ostuni","Padua","Paris","Pescara","Porto","Rom","Tokio","Turin","Valencia","Vimodrone","Alghero"]};
  const placeCodes = [...city.options].slice(1).map(o=>o.value);
  names.en = [...city.options].slice(1).map(o=>o.textContent);
  const aliases = Object.fromEntries(placeCodes.map((key,i)=>[key,Object.values(names).map(a=>a[i]).join(" ")]));
  let shown;
  function localize(key) {
    const w=labels[key||"en"];
    if (shown!==w) {
      shown=w;
      document.getElementById("studies").lang=key||"en";
      const tags = [".rd-label h2", ".rd-label a", ".rd>p", "#rd-city-label", "#rd-city option", "#rd-lang-label", "#rd-lang option", "#rd-search-label", "#rd-clear","#rd-link","#rd-empty"];
      tags.forEach((t,i)=>{ document.querySelector(t).textContent=w[i].replace("{studies}",el("list").dataset.studies).replace("{tools}",el("list").dataset.tools); });
      names[key||"en"].forEach((value,i)=>{city.options[i+1].textContent=value;});
      query.placeholder=w[12];
    }
    return w[11];
  }
  const rows = Array.from(el("list").children, node => {
    const title = node.querySelector("h3"), description = node.querySelector("p");
    const head = title.querySelector("a");
    const choices = Array.from(node.querySelectorAll("[data-code]"));
    const editions = Object.fromEntries(choices.map(a => [a.dataset.code, {
      place:a.dataset.place, lang:a.lang, href:a.getAttribute("href"), title:a.dataset.title, description:a.dataset.summary
    }]));
    const main = {place:node.querySelector('small span').textContent, lang:title.lang, href:head.getAttribute("href"), title:head.textContent, description:description.textContent};
    const cities = node.dataset.cities.split(" ");
    const full = clean([node.innerText, node.dataset.cities, head.getAttribute("href"),
      ...cities.map(c=>aliases[c]), ...choices.flatMap(a=>[a.dataset.place, a.dataset.title, a.dataset.summary])].join(" "));
    return {node,title,description,head,cities,editions,main,full};
  });
  // Keep places and languages available, including combinations with no match.
  function apply() {
    const place = city.value, code = language.value;
    const terms = clean(query.value).split(/\s+/).filter(Boolean);
    let count = 0;
    for (const item of rows) {
      const target = code ? item.editions[code] : item.main;
      const visible = !!target && (!place || item.cities.includes(place)) &&
        terms.every(t => item.full.includes(t));
      item.node.hidden = !visible;
      if (!visible) continue;
      count++;
      item.title.lang = item.description.lang = target.lang;
      let href = target.href;
      if (href.startsWith("rent-decisions/")) {
        const which = {alghero:"alghero",lisbon:"lisboa",tokyo:"tokyo"}[place] || "bills";
        const focus = link => place ? link.split("#")[0] + "#" + which : link;
        href = focus(href);
        item.node.querySelectorAll("a[data-code]").forEach(a=>{
          a.setAttribute("href",focus(item.editions[a.dataset.code].href));
        });
      }
      item.head.setAttribute("href",href);
      item.head.textContent = target.title;
      item.node.querySelector("small span").textContent = target.place;
      item.description.textContent = target.description;
    }
    el("count").textContent = localize(code).replace("{n}",count).replace("{t}",rows.length);
    el("empty").hidden = count !== 0;
    el("share").open = false;
    el("share").hidden = !!terms.length || !(place || code);
    el("url").value = location.origin + location.pathname + "#studies/" + (place||"all") + "/" + (code||"all");
  }
  function restore() {
    const found = location.hash.match(/^#studies\/([a-z]+)\/([a-z]+)$/);
    if (found) {
      city.value = found[1]; language.value = found[2];
      if (city.selectedIndex < 0) city.value = "";
      if (language.selectedIndex < 0) language.value = "";
      query.value = "";
      apply();
      document.getElementById("studies").scrollIntoView({block:"start"});
    } else if (location.hash === "#studies" || location.hash === "") {
      city.value = language.value = query.value = "";
      apply();
    } else apply();
  }
  function change() {
    apply();
    const hash = el("share").hidden ? "#studies" : new URL(el("url").value).hash;
    if (location.hash !== hash) history.replaceState(null,"",hash);
  }
  for (const control of [city,language]) control.addEventListener("change",change);
  query.addEventListener("input",change);
  el("clear").addEventListener("click",()=>{
    city.value = language.value = query.value = "";
    change();
    city.focus({preventScroll:true});
  });
  el("url").addEventListener("focus",e=>e.target.select());
  el("url").addEventListener("click",e=>e.target.select());
  el("filters").hidden = false;
  document.querySelector(".rd-status").hidden = false;
  window.addEventListener("hashchange",restore);
  restore();
})();
