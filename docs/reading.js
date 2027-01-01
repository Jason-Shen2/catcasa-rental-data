/* Links work without scripts. Only the area and language can enter a share URL. */
(() => {
  'use strict'
  const el = id => document.getElementById('rd-'+id)
  if (!el('meta')) return
  const {areas,names,countries,ui,iso,fx,fromProfile,eligible} = JSON.parse(el('meta').textContent)
  const city = el('city'), language = el('lang'), query = el('keywords')
  const tidy = value => value.normalize('NFD').replace(/[\u0300-\u036f]/g,'')
    .toLowerCase().replace(/ß/g,'ss').replace(/['’.()_,\/·、，\s-]+/g,' ').trim()
  const display = (key,tag) => names[key][tag] || names[key].en
  const codeOf = href => href.split('/')[0]
  const langName = Object.fromEntries(Array.from(language.options,x=>[x.value,x.textContent]))
  const places = Object.keys(areas)
  const aliases = new Map()
  const tokens = {}
  for (const key of places) {
    const forms = new Set([key,...Object.values(names[key])].map(tidy))
    tokens[key] = [...forms].join(' ')
    for (const form of forms) {
      if (!aliases.has(form)) aliases.set(form,new Set())
      aliases.get(form).add(key)
    }
  }
  // Only infer one unambiguous area. A phrase like "Milan Madrid" must leave
  // both options open. Never turn a partial place or free text into a URL.
  const matchesLocation = [...aliases].sort((a,b)=>b[0].length-a[0].length)
  function inferred(phrase) {
    if (!phrase) return ['',phrase]
    const exact=aliases.get(phrase)
    if (exact) return [exact.size===1 ? exact.values().next().value : '',phrase]
    let chosen='', rest=' '+phrase+' '
    for (const [form,keys] of matchesLocation) {
      const match=' '+form+' '
      const prefix=/^[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]+$/.test(form)
        && form.length>=2 && rest.startsWith(' '+form)
      if (!prefix && !rest.includes(match)) continue
      const k=keys.values().next().value
      if (keys.size!==1 || (chosen && chosen!==k)) return ['',phrase]
      chosen=k
      rest=prefix ? ' '+rest.slice(form.length+1).trimStart() : rest.replace(match,' ')
    }
    return [chosen,rest.trim()]
  }
  const list = el('list')
  const labels = ['.rd-label h2','.rd-label a','#rd-intro','#rd-city-label',
    '#rd-city option','#rd-lang-label','#rd-lang option','#rd-search-label',
    '#rd-clear','#rd-link','#rd-empty'].map(s=>document.querySelector(s))
  let previous
  function localize(tag) {
    if (tag===previous) return
    previous=tag
    const words=ui[tag].words
    document.getElementById('studies').lang=iso[tag]
    labels.forEach((node,i)=>{
      node.textContent=words[i].replace(/\{(studies|tools|films|areas)\}/g,(_,k)=>list.dataset[k])
    })
    for (const group of city.querySelectorAll('optgroup')) {
      group.label=countries[tag][group.dataset.c]
      for (const option of group.children) option.textContent=display(option.value,tag)
    }
    query.placeholder=words[12]
  }

  // Search vocabulary only. The labels and links keep the source study's scope.
  const keywords = {
    "budget-steps": "monthly rent cap private room budget steps Wohnungsbudget Mietgrenze chambre individuelle chambre privée quarto individual stanza singola 個室 房租预算 單人房 habitación individual 가격 상한 huurgrens anggaran sewa",
    "waseda-exchange": "Waseda exchange dorm costs room lottery Hoshien Nishi-Waseda Sodai-ryo early move out 2027 spring university Tokyo 早稲田 交換留学生寮 早稲田奉仕園 申込 費用 早稻田 交换生宿舍 交換生宿舍 월세 와세다대 기숙사 교환학생 résidences Tokyo Waseda scadenze alloggio scambio",
    "room-board": "college dorm room and board residence meal plan canteen university halls Oviedo Pomona Peset Temple San Gregorio Mensa Wohnheim residencia pensión completa alojamiento collegio vitto alloggio propinas cantina loyer pension complète campus pension maaltijden kot 住校 宿舍 包餐 学生寮 食費 学食",
    "lease-dates": "lease dates cheaper spring semester move in minimum stay five or six months Mietbeginn Vertragsdauer Frühjahr data ingresso semestre duración estancia entrada datas arrendar alojamento renda durée entrée location huurperiode voorjaarssemester 入住日期 租期 低月租 租屋 入居日 契約期間 입주일 계약기간 tanggal masuk durasi sewa",
    "lower-rent": "rent deposit lower rent more cash caution Kaution cauzione anticipo fianza mudanza caução renda loyer dépôt waarborg borg verhuizing 押金 保証金 引っ越し",
    "rent-deposit": "fianza deposito deposit kaution caução borg waarborgsom dépôt de garantie 敷金 押金 保証金 初期費用 租房入住费用 入住資金",
    "semester-lab": "worksheet student rental quiz school classroom budget deposit cases esercizi semestre preguntas ficha exercícios logement corrigé Übungsblatt 留学費用 練習問題 租房练习 视频 字幕",
    "campus-rooms": "campus university distance km room budget quartier chambre loyer distance affitto stanza università habitación alquiler universidad quarto universidade renda WG Uni Entfernung Zimmer Miete 大学 校区 单间 距离 月租",
    "japan-rent": "Japan JPY starting rent utilities service charge furnished apartment electric bill Japanische Miete 家賃 光熱費 共益費 家具付き 家具家電付き シェアハウス 月額 水电费 家具 租房 水電費 전기세 공과금 월세 giá thuê tiền điện nước कोठा भाडा किराया வாடகை කුලිය အိမ်ငှားခ",
    "room-message": "landlord message rental enquiry bedroom size room area colloquio proprietario messaggio stanza chambre propriétaire Vermieter Zimmeranfrage habitación mensaje senhorio quarto kamer verhuurder 询房 房东 询问 房東 詢問 問い合わせ 問合せ 内見 문의 pesan kamar",
    "first-pay": "salary payroll relocation reimbursement cash deposit transfer paycheck Umzug Gehalt prime déménagement nómina stipendio salário salaris 首薪 搬迁补助 薪水 周轉 初任給 給料 이사 월급 gaji",
    "minimum-stay": "minimum lease period duration Mietdauer durata minima aluguer estancia mínima bail séjour minimumduur Mindestmietdauer 最低租期 最短租期 最低契約期間 최소 임대 기간 masa sewa minimum",
    "exam-rent": "exam exams examenes Prüfungszeit sessione esami 期末考试 期末考試 試験 退寮",
    "semester-gaps": "move out checkout keys room handover kot sleutel blok Leuven Stuvo Dresden HTWD logement étudiant remise des clés Übergang Wohnheim Schlüsselübergabe 高校宿舍 大学宿舍 宿舍退房 宿舍退租 领取钥匙 迎新",
    "rent-library": "rent prices median percentiles alquileres preço da renda loyers Miete Mietpreise affitti 統計 统计 賃貸相場 租金中位数",
    "campus-lines": "metro subway campus lines overlap 地铁 换乘 校区 地鐵",
    "tokyo-lines": "Tokyo train line rail commute 线路 駅から 徒歩 路線 车站 电车",
    "rent-fit": "budget range 费用 区间 欧元 单间 預算",
    "term-budget": "semester rent budget currency comparison 家賃 房租 换算 生活费 一学期 學期 租金 匯率",
    "erasmus-rent": "Erasmus grant stipend mobility stipendium ajuda 月租 补贴 助学金 交换生 奖学金",
    "studio-or-room": "studio room bedsit 私人房间 开间 单间 套房",
    "italy-stays": "vacation rentals Istat case vacanze 容量 旅遊住宿 床位 短租",
    "read-rent": "Japanese reading furigana apartment advert utilities rent included service fee 日本租房广告 日语阅读 共益费 公益费 另付 假名 共益費 家賃 水道光熱費 ふりがな ひらがな 別途 込み 日本語 読解 日本租屋廣告 日語閱讀 管理費 房租 일본어 후리가나 월세 광고 공과금 관리비 membaca iklan sewa Jepang furigana",
    "keys-at-eight": "English listening practice IELTS student accommodation check-in room keys note completion arrival housing learn ingles escucha chiavi alloggio Hörverstehen Schlüssel étudiant compréhension orale arrivée 英语听力 租房英语 入住 鍵 受け取り",
    "fle-logement": "FLE français A2 B1 annonce logement location jeux de rôle clés loyer corrigé fiche élève enseignant French role play rent lease worksheet PDF 法语租房 角色扮演",
    "mietvergleich": "Unterrichtsmaterial Arbeitsblatt Praktikum Mietrechner"
  }
  const rows = Array.from(list.children, node=>{
    const title=node.querySelector('h3'),description=node.querySelector('p')
    const head=title.querySelector('a'),context=node.querySelector('small span')
    const choices=Array.from(node.querySelectorAll('[data-code]'))
    const editions=Object.fromEntries(choices.map(a=>[a.dataset.code,{
      key:a.dataset.code, lang:a.lang, place:a.dataset.place, href:a.getAttribute('href'),
      title:a.dataset.title, description:a.dataset.summary
    }]))
    const main={key:choices[0].dataset.code,lang:title.lang,place:context.textContent,
      href:head.getAttribute('href'),title:head.textContent,description:description.textContent}
    const cities=node.dataset.cities.split(' ').filter(Boolean)
    const full=tidy([node.textContent,main.href,keywords[node.dataset.topic],...cities.map(k=>tokens[k]),
      ...choices.flatMap(a=>[a.dataset.place,a.dataset.title,a.dataset.summary])].join(' '))
    return {node,title,description,head,context,cities,editions,main,choices,full}
  })

  function localLink(article,key) {
    const {href,key:tag}=article
    if (!key) return href
    const r=areas[key]
    switch (codeOf(href)) {
      case 'semester-lab': return href+'#'+({barcelona:'madrid',bruxelles:'brussels'}[key] || key)
      case 'campus-rooms': return href+'#'+r.campusRooms
      case 'japan-rent':
      case 'room-message': return href+'#area='+key
      case 'rent-library': return href+'#rent='+[r.c,key,r.u].join('/')
      case 'budget-steps': return href+'#'+key+(r.c==='JP'?'/60000/70000/room':'/700/800/room')
      case 'waseda-exchange': return href+'#budget'
      case 'room-board': return href+'#'+key
      case 'lease-dates': return href+'#'+key+'/3/5'
      case 'lower-rent': return href+'#'+key+'-'+r.lowerRent
      case 'rent-deposit': return href+'#area='+key+'&unit='+r.deposit
      case 'minimum-stay': return href+'#compare/'+key+'.'+r.minimum
      case 'exam-rent': return href+'#'+r.exam
      case 'semester-gaps': return href+'#'+r.gap
      case 'rent-fit': return href+'#'+r.u+'-'+key
      case 'studio-or-room': return href+'?area='+key
      case 'campus-lines': return href+'#'+r.lines
      case 'term-budget':
        return href+'#'+new URLSearchParams({unit:r.u,a:key,ma:'5',b:r.b,mb:'5',w:'18',fx:fx[tag]})
      case 'erasmus-rent': {
        const from=eligible[r.c].includes(fromProfile[tag]) ? fromProfile[tag] : 'utrecht'
        return href+'#'+new URLSearchParams({from,area:key,unit:r.u,rent:'5'})
      }
      case 'italy-stays':
        return href+'#a='+r.istat+'&b='+areas[key==='milan'?'rome':'milan'].istat
      case 'rent-decisions': {
        const anchor={alghero:'alghero',lisbon:'lisboa',tokyo:'tokyo'}[key] || 'bills'
        return href.split('#')[0]+'#'+anchor
      }
      default: return href
    }
  }
  function contextFor(key,selected,tag,showAll) {
    el('context').hidden=!key
    if (!key) return
    const version=areas[key].versions.includes(tag) ? tag :
      tag==='zh-hant' && areas[key].versions.includes('zh') ? 'zh' : 'en'
    const guide=el('guide')
    guide.textContent=ui[tag].guide.replace('{area}',display(key,tag))
    guide.href='https://catcasa.io/'+version+'/'+key
    guide.hreflang=iso[version]
    el('target').textContent=ui[tag].version.replace('{lang}',langName[version])
    el('note').textContent=ui[tag].caveat
    const all=el('other')
    all.hidden=!selected || !showAll
    all.href='#studies/'+key+'/all'
    all.textContent=ui[tag].all
  }

  function apply(){
    const selected=language.value,tag=selected||'en'
    localize(tag)
    const phrase=tidy(query.value)
    const [guess,remainder]=inferred(phrase)
    const key=city.value||guess
    const terms=(guess && key===guess ? remainder : phrase).split(/\s+/).filter(Boolean)
    let count=0,other=0
    for (const row of rows) {
      const entry=selected ? row.editions[selected] : row.main
      const matches=(!key || row.cities.includes(key)) && terms.every(t=>row.full.includes(t))
      row.node.hidden=!entry || !matches
      if (!matches) continue
      if (!entry) { other++; continue }
      count++
      row.title.lang=row.description.lang=entry.lang
      row.head.setAttribute('href',localLink(entry,key))
      row.head.hreflang=entry.lang
      row.head.textContent=entry.title
      const kind=row.node.dataset.kind
      row.context.lang=kind ? iso[tag] : entry.lang
      row.context.textContent=kind ? [ui[tag][kind],key ? display(key,tag) : ''].filter(Boolean).join(' · ') : entry.place
      row.description.textContent=entry.description
      for(const link of row.choices) {
        link.setAttribute('href',localLink(row.editions[link.dataset.code],key))
      }
    }
    contextFor(key,selected,tag,other>0)
    el('count').textContent=ui[tag].words[11].replace('{n}',count).replace('{t}',rows.length)
    el('empty').hidden=count!==0
    el('share').open=false
    el('share').hidden=!!query.value.trim() || !(city.value || selected)
    el('url').value=location.origin+location.pathname+'#studies/'+(city.value||'all')+'/'+(selected||'all')
  }

  function restore(){
    const hash=location.hash
    const found=hash.match(/^#studies\/([a-z0-9-]{1,60})\/([a-z-]{1,16})$/)
    if (found) {
      city.value=Object.hasOwn(areas,found[1]) ? found[1] : ''
      language.value=Object.hasOwn(ui,found[2]) ? found[2] : ''
      query.value=''
    } else if (hash==='' || hash==='#studies' || hash.startsWith('#studies/')) {
      city.value=language.value=query.value=''
    }
    apply()
    if (found) document.getElementById('studies').scrollIntoView({block:'start'})
  }
  function change() {
    apply()
    const hash=el('share').hidden ? '#studies' : new URL(el('url').value).hash
    if (location.hash!==hash) {
      try { history.replaceState(null,'',hash) } catch { /* file-based preview */ }
    }
  }
  for (const control of [city,language]) control.addEventListener('change',change)
  query.addEventListener('input',change)
  el('clear').addEventListener('click',()=>{
    city.value=language.value=query.value=''
    change()
    city.focus({preventScroll:true})
  })
  for (const type of ['focus','click']) el('url').addEventListener(type,e=>e.target.select())
  el('filters').hidden=false
  document.querySelector('.rd-status').hidden=false
  window.addEventListener('hashchange',restore)
  restore()
})()
