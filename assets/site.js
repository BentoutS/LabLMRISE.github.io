/* LMRiSE newsroom: accessible filters, inline summaries and local image assets. */
(() => {
  'use strict';
  const translations = {
    en: {
      'nav.workshop':'Workshop', 'hero.kicker':'UNIVERSITY OF AÏN TÉMOUCHENT · ALGERIA',
      'hero.title':'Research across disciplines.<br><span class="acc">Ideas that move forward.</span>',
      'hero.lede':'LMRiSE — Laboratory for Multidisciplinary Research and Innovation in Sciences and Engineering. Eight teams connect materials, biology, mathematics, artificial intelligence and engineering.',
      'hero.news':'Explore the latest news', 'hero.btnExplore':'Meet our teams', 'hero.faculty':'Faculty of Science and Technology',
      'hero.noteTeams':'Research teams','hero.noteConnect':'Connected by curiosity.','image.illustration':'Scientific illustration',
      'news.eyebrow':'THE LMRiSE SCIENCE BRIEF','news.title':'News, discoveries & opportunities',
      'news.intro':'From our university to the wider scientific world. Read the essentials here, explore the source when you need more.',
      'life.eyebrow':'LIFE AT THE LABORATORY','life.title':'Science is a conversation.','life.date':'Workshop highlights · 3 December 2026',
      'life.copy':'A look back at our second scientific workshop on materials, polymers and formulations for health, industry and the environment. Explore the programme and photographs from the laboratory’s event.',
      'life.button':'Discover the workshop','life.credit':'Photographs: LMRiSE workshop archive.',
      'teams.network':'Explore the team network','footer.credits':'Images & sources'
    },
    fr: {
      'nav.workshop':'Atelier','hero.kicker':'UNIVERSITÉ D’AÏN TÉMOUCHENT · ALGÉRIE',
      'hero.title':'Croiser les disciplines.<br><span class="acc">Faire avancer les idées.</span>',
      'hero.lede':'LMRiSE — Laboratoire de Recherche Multidisciplinaire et d’Innovation en Sciences et Ingénierie. Huit équipes relient les matériaux, la biologie, les mathématiques, l’intelligence artificielle et l’ingénierie.',
      'hero.news':'Explorer les actualités','hero.btnExplore':'Découvrir nos équipes','hero.faculty':'Faculté des sciences et de la technologie',
      'hero.noteTeams':'Équipes de recherche','hero.noteConnect':'La curiosité en partage.','image.illustration':'Illustration scientifique',
      'news.eyebrow':'LA VEILLE SCIENTIFIQUE DU LMRiSE','news.title':'Actualités, découvertes et opportunités',
      'news.intro':'De notre université au monde scientifique. Lisez l’essentiel ici et consultez la source pour en savoir plus.',
      'life.eyebrow':'LA VIE DU LABORATOIRE','life.title':'La science se construit ensemble.','life.date':'Retour sur l’atelier · 3 décembre 2026',
      'life.copy':'Retour sur notre deuxième atelier scientifique consacré aux matériaux, polymères et formulations pour la santé, l’industrie et l’environnement. Retrouvez le programme et les photographies de cet événement du laboratoire.',
      'life.button':'Découvrir l’atelier','life.credit':'Photographies : archives de l’atelier LMRiSE.',
      'teams.network':'Explorer le réseau des équipes','footer.credits':'Images et sources'
    },
    ar: {
      'nav.workshop':'الورشة','hero.kicker':'جامعة عين تموشنت · الجزائر',
      'hero.title':'بحثٌ يجمع التخصصات.<br><span class="acc">وأفكارٌ تصنع التقدم.</span>',
      'hero.lede':'LMRiSE — مخبر البحث المتعدد التخصصات للابتكار في العلوم والهندسة. تجمع ثماني فرق بين علوم المواد والبيولوجيا والرياضيات والذكاء الاصطناعي والهندسة.',
      'hero.news':'اكتشف آخر الأخبار','hero.btnExplore':'تعرّف على فرقنا','hero.faculty':'كلية العلوم والتكنولوجيا',
      'hero.noteTeams':'فرق بحث','hero.noteConnect':'يجمعها شغف المعرفة.','image.illustration':'رسم توضيحي علمي',
      'news.eyebrow':'الموجز العلمي لمخبر LMRiSE','news.title':'أخبار واكتشافات وفرص',
      'news.intro':'من جامعتنا إلى العالم العلمي. اقرأ الموجز هنا، واطّلع على المصدر للمزيد من التفاصيل.',
      'life.eyebrow':'الحياة في المخبر','life.title':'العلم حوارٌ وتعاون.','life.date':'من أجواء الورشة · 3 ديسمبر 2026',
      'life.copy':'عودة إلى ورشتنا العلمية الثانية حول المواد والبوليمرات والتركيبات للصحة والصناعة والبيئة. اطّلع على البرنامج وصور هذا اللقاء العلمي الذي نظّمه المخبر.',
      'life.button':'اكتشف الورشة','life.credit':'الصور: أرشيف ورشة مخبر LMRiSE.',
      'teams.network':'استكشف شبكة فرق البحث','footer.credits':'الصور والمصادر'
    }
  };
  Object.keys(translations).forEach(lang => Object.assign(I18N[lang], translations[lang]));
  const copy = {
    en: {
      categories:['All news','University','MESRS','Conferences','AI','Science','Funding'],
      search:'Search news…',searchLabel:'Search news',filter:'Filter news by category',more:'Show more news',
      read:'Read brief',original:'Original source ↗',close:'Close news brief',brief:'LMRiSE · Science brief',
      checked:'Sources checked',saved:'Saved news edition',stale:'Latest saved edition — a new source check is due.',
      shown:(n,total)=>`${n} of ${total} news briefs`,none:'No matching news',empty:'There are no announcements in this category in the current edition.',
      noSearch:'No news matches your search. Try another word or browse all news.',reset:'Show all news',loading:'Loading the science brief…',
      unavailable:'The news edition could not be loaded. Please try again later.',
      published:'Published',event:'Event',upcoming:'Upcoming',past:'Past event',today:'Today',deadline:'Deadline',closed:'Deadline passed',
      localTime:'Algeria time',sourceInfo:'About our news sources',
      sourceNote:'Short summaries and excerpts from official university, ministry and research sources. Original articles remain with their publishers. Source languages may differ from your selected language.',
      good:'Checked',retained:'Last available edition',curated:'Editorial selection',unavailableSource:'Temporarily unavailable',
      illustration:'Scientific illustration',universityLogo:'University identity',workshopPhoto:'LMRiSE workshop archive',
      workshop:'View workshop photographs & programme',menuOpen:'Open navigation',menuClose:'Close navigation',
      newsTitle:'News, discoveries & opportunities',reviewed:'Source reviewed',verifyDeadline:'Application dates: consult the official notice.'
    },
    fr: {
      categories:['Tout','Université','MESRS','Conférences','IA','Sciences','Financement'],
      search:'Rechercher une actualité…',searchLabel:'Rechercher une actualité',filter:'Filtrer par catégorie',more:'Voir plus d’actualités',
      read:'Lire le résumé',original:'Source originale ↗',close:'Fermer le résumé',brief:'LMRiSE · Veille scientifique',
      checked:'Sources vérifiées',saved:'Édition enregistrée',stale:'Dernière édition enregistrée — une nouvelle vérification est attendue.',
      shown:(n,total)=>`${n} actualités sur ${total}`,none:'Aucune actualité correspondante',empty:'Aucune annonce dans cette catégorie pour l’édition actuelle.',
      noSearch:'Aucune actualité ne correspond à votre recherche. Essayez un autre mot ou consultez toutes les actualités.',reset:'Voir toutes les actualités',loading:'Chargement des actualités…',
      unavailable:'L’édition des actualités est indisponible. Veuillez réessayer plus tard.',
      published:'Publié le',event:'Événement',upcoming:'À venir',past:'Événement passé',today:'Aujourd’hui',deadline:'Date limite',closed:'Date limite dépassée',
      localTime:'heure d’Algérie',sourceInfo:'À propos des sources',
      sourceNote:'Des résumés et extraits courts issus des sources officielles universitaires, ministérielles et scientifiques. Les articles originaux restent chez leurs éditeurs. La langue de la source peut différer de la langue sélectionnée.',
      good:'Vérifiée',retained:'Dernière édition disponible',curated:'Sélection éditoriale',unavailableSource:'Temporairement indisponible',
      illustration:'Illustration scientifique',universityLogo:'Identité de l’université',workshopPhoto:'Archives de l’atelier LMRiSE',
      workshop:'Voir les photographies et le programme',menuOpen:'Ouvrir la navigation',menuClose:'Fermer la navigation',
      newsTitle:'Actualités, découvertes et opportunités',reviewed:'Source consultée',verifyDeadline:'Dates de candidature : consultez l’annonce officielle.'
    },
    ar: {
      categories:['كل الأخبار','الجامعة','الوزارة','المؤتمرات','الذكاء الاصطناعي','العلوم','التمويل'],
      search:'ابحث في الأخبار…',searchLabel:'البحث في الأخبار',filter:'تصفية الأخبار حسب الفئة',more:'عرض المزيد من الأخبار',
      read:'اقرأ الموجز',original:'المصدر الأصلي ↗',close:'إغلاق الموجز',brief:'LMRiSE · الموجز العلمي',
      checked:'آخر فحص للمصادر',saved:'نسخة الأخبار المحفوظة',stale:'آخر نسخة محفوظة — ننتظر فحصاً جديداً للمصادر.',
      shown:(n,total)=>`${n} من ${total} أخبار`,none:'لا توجد أخبار مطابقة',empty:'لا توجد إعلانات في هذه الفئة ضمن النسخة الحالية.',
      noSearch:'لا توجد أخبار مطابقة لبحثك. جرّب كلمة أخرى أو تصفّح كل الأخبار.',reset:'عرض كل الأخبار',loading:'جارٍ تحميل الموجز العلمي…',
      unavailable:'تعذّر تحميل نسخة الأخبار. يرجى المحاولة لاحقاً.',
      published:'تاريخ النشر',event:'الفعالية',upcoming:'قادم',past:'فعالية سابقة',today:'اليوم',deadline:'آخر أجل',closed:'انتهى الأجل',
      localTime:'بتوقيت الجزائر',sourceInfo:'حول مصادر الأخبار',
      sourceNote:'ملخصات ومقتطفات قصيرة من المصادر الرسمية للجامعة والوزارة والمؤسسات العلمية. تبقى المقالات الأصلية لدى ناشريها، وقد تختلف لغة المصدر عن اللغة المختارة.',
      good:'تم الفحص',retained:'آخر نسخة متاحة',curated:'اختيار تحريري',unavailableSource:'غير متاح مؤقتاً',
      illustration:'رسم توضيحي علمي',universityLogo:'هوية الجامعة',workshopPhoto:'أرشيف ورشة LMRiSE',
      workshop:'عرض صور الورشة والبرنامج',menuOpen:'فتح القائمة',menuClose:'إغلاق القائمة',
      newsTitle:'أخبار واكتشافات وفرص',reviewed:'تاريخ مراجعة المصدر',verifyDeadline:'مواعيد الترشح: راجع الإعلان الرسمي.'
    }
  };
  const categoryIds = ['all','university','mesrs','conferences','ai','science','funding'];
  const icons = ['i-globe','i-building','i-building','i-users','i-cpu','i-atom','i-award'];
  const $ = id => document.getElementById(id);
  const feed = $('news-feed'), filters = $('news-filters'), status = $('news-status');
  const search = $('news-search'), more = $('news-more'), dialog = $('news-dialog');
  let data = null, selected = 'all', query = '', limit = 5, openedItem = null;
  const language = () => ['en','fr','ar'].includes(document.documentElement.lang) ? document.documentElement.lang : 'en';
  const t = () => copy[language()];
  const localized = value => typeof value === 'string' ? value : value?.[language()] || value?.en || value?.fr || value?.ar || '';
  const el = (tag, cls, text) => {const e=document.createElement(tag); if(cls)e.className=cls; if(text !== undefined)e.textContent=text; return e;};
  function icon(name) {
    const svg=document.createElementNS('http://www.w3.org/2000/svg','svg');
    svg.setAttribute('class','icon'); svg.setAttribute('aria-hidden','true');
    const use=document.createElementNS(svg.namespaceURI,'use');use.setAttribute('href','#'+name);svg.append(use);return svg;
  }
  function url(value) {
    try {const u=new URL(value); return u.protocol==='https:' && !u.username && !u.password ? u.href : null;} catch (_) {return null;}
  }
  function date(value, end=false) {
    if(!value) return null;
    const normalized=/^\d{4}-\d{2}-\d{2}$/.test(value) ? value+(end?'T23:59:59+01:00':'T12:00:00+01:00') : value;
    const d=new Date(normalized); return Number.isFinite(d.getTime())?d:null;
  }
  function formatDate(value, withTime=false) {
    const d=date(value);if(!d)return '';
    const locale={en:'en-GB',fr:'fr-DZ',ar:'ar-DZ'}[language()];
    const options={day:'numeric',month:'short',year:'numeric',timeZone:'Africa/Algiers'};
    if(withTime && String(value).includes('T')){options.hour='2-digit';options.minute='2-digit';options.hour12=false;}
    return new Intl.DateTimeFormat(locale,options).format(d);
  }
  function localDay(d=new Date()) {return new Intl.DateTimeFormat('en-CA',{timeZone:'Africa/Algiers',year:'numeric',month:'2-digit',day:'2-digit'}).format(d);}
  function categories(item) {return (item.categories || []).filter(c=>categoryIds.includes(c) && c!=='all');}
  function categoryLabel(id) {return t().categories[categoryIds.indexOf(id)] || id;}
  function imageFor(item) {
    if(item.id==='rama14-june2027') return {src:'assets/editorial/rama14-banner.svg',alt:localized(item.title)+' — '+formatDate(item.event_start)+' – '+formatDate(item.event_end),credit:'LMRiSE · '+t().illustration,kind:'illustration'};
    if(item.id==='mit-ai-scientists-dec2026') return {src:'assets/editorial/mit-ai-science.webp',alt:'Demis Hassabis and Sally Kornbluth in discussion at MIT',credit:'Steph Stevens / MIT News',kind:'photo'};
    if(item.id==='lmrise-workshop-dec2026') return {src:'assets/editorial/workshop-audience.webp',alt:'Participants at the LMRiSE scientific workshop',credit:t().workshopPhoto,kind:'photo'};
    if(categories(item).includes('funding')) return {src:'assets/univ-temouchent.png',alt:'University of Aïn Témouchent logo',credit:t().universityLogo,kind:'institution'};
    if(categories(item).includes('ai')) return {src:'assets/editorial/ai-systems.webp',alt:t().illustration,credit:t().illustration,kind:'illustration'};
    if(categories(item).includes('science')) return {src:'assets/editorial/biology-chemistry.webp',alt:t().illustration,credit:t().illustration,kind:'illustration'};
    return {src:'assets/editorial/science-hero.webp',alt:t().illustration,credit:t().illustration,kind:'illustration'};
  }
  function metadata(item) {
    const box=el('div','news-meta'); box.append(el('span','',item.source || ''));
    if(item.published_at && date(item.published_at)) {
      box.append(document.createTextNode(' · '));const time=el('time','',formatDate(item.published_at));
      time.dateTime=item.published_at;time.title=t().published;box.append(time);
    }
    return box;
  }
  function eventLines(item) {
    const lines=[], now=new Date();
    if(item.deadline && date(item.deadline,true)) {
      const closed=date(item.deadline,true)<now;
      const line=el('div','news-event '+(closed?'closed':'deadline'));
      line.append(icon('i-clock'),el('span','',`${closed?t().closed:t().deadline} · ${formatDate(item.deadline,true)}${String(item.deadline).includes('T')?' · '+t().localTime:''}`));lines.push(line);
    }
    if(categories(item).includes('funding') && !item.deadline) {
      const line=el('div','news-event notice');line.append(icon('i-calendar'),el('span','',t().verifyDeadline));lines.push(line);
    }
    if(item.event_start && date(item.event_start)) {
      const past=date(item.event_end || item.event_start,true)<now;
      const today=localDay()===String(item.event_start).slice(0,10);
      const label=past?t().past:today?t().today:t().upcoming;
      let when=formatDate(item.event_start);
      if(item.event_end && item.event_end!==item.event_start)when+=' – '+formatDate(item.event_end);
      const line=el('div','news-event '+(past?'closed':''));line.append(icon('i-calendar'),el('span','',`${label} · ${when}`));lines.push(line);
    }
    return lines;
  }
  function categoryTag(item) {
    const cats=categories(item);const first=selected!=='all' && cats.includes(selected)?selected:cats[0];
    const tag=el('div','news-category');tag.append(icon(icons[categoryIds.indexOf(first)] || 'i-globe'),el('span','',categoryLabel(first || 'science')));return tag;
  }
  function externalLink(item, cls, label) {
    const target=url(item.url);if(!target)return null;
    const a=el('a',cls,label);a.href=target;a.target='_blank';a.rel='noopener noreferrer';return a;
  }
  function renderCard(item) {
    const card=el('article','news-card');card.dataset.newsId=item.id;
    const media=imageFor(item), wrap=el('div','news-image '+media.kind), img=el('img');
    img.src=media.src;img.alt=media.alt;img.loading='lazy';img.decoding='async';img.width=1200;img.height=800;
    wrap.append(img,el('span','news-photo-label',media.credit));card.append(wrap);
    const body=el('div','news-card-body');body.append(categoryTag(item));
    const title=el('h3','',localized(item.title));title.dir='auto';body.append(title,metadata(item));
    const summary=el('p','',localized(item.summary));summary.dir='auto';body.append(summary,...eventLines(item));
    const footer=el('div','news-card-footer'),read=el('button','news-read',t().read+' →');read.type='button';
    read.setAttribute('aria-label',t().read+': '+localized(item.title));read.addEventListener('click',()=>openBrief(item));footer.append(read);
    const original=externalLink(item,'news-original',t().original);if(original)footer.append(original);
    body.append(footer);card.append(body);return card;
  }
  function openBrief(item) {
    openedItem=item;renderBrief(item);if(!dialog.open)dialog.showModal();
  }
  function renderBrief(item) {
    const content=$('dialog-content');content.replaceChildren();content.append(categoryTag(item));
    const title=el('h2','',localized(item.title));title.id='dialog-title';title.dir='auto';content.append(title,metadata(item));
    const media=imageFor(item), img=el('img','dialog-image '+media.kind);img.src=media.src;img.alt=media.alt;img.width=1200;img.height=800;
    content.append(img,el('div','dialog-credit',media.credit));
    const summary=el('p','',localized(item.summary));summary.dir='auto';content.append(summary,...eventLines(item));
    if(item.internal_url==='workshop.html') {const a=el('a','dialog-source',t().workshop);a.href='workshop.html';content.append(a);}
    const link=externalLink(item,'dialog-source',t().original);if(link)content.append(link);
    if(item.curated && item.source_checked_at)content.append(el('p','dialog-credit',t().reviewed+' · '+formatDate(item.source_checked_at)));
    $('dialog-kicker').textContent=t().brief;$('dialog-close').setAttribute('aria-label',t().close);
  }
  $('dialog-close').addEventListener('click',()=>dialog.close());
  dialog.addEventListener('click',event=> {if(event.target!==dialog)return;const r=dialog.getBoundingClientRect();if(event.clientX<r.left||event.clientX>r.right||event.clientY<r.top||event.clientY>r.bottom)dialog.close();});
  dialog.addEventListener('close',()=>{openedItem=null;});

  function sortedItems() {
    if(!data)return [];
    const all=[...data.items].sort((a,b)=>String(b.published_at || b.event_start || '').localeCompare(String(a.published_at || a.event_start || '')));
    // Keep a verified current university opportunity visible on the front page.
    const feature=all.findIndex(item=>item.curated && categories(item).includes('funding') && date(item.deadline,true)>new Date());
    if(feature>0)all.unshift(all.splice(feature,1)[0]);
    // Feature RAMA’14 while its conference dates are current; retain the usual funding priority otherwise.
    const rama=all.findIndex(item=>item.id==='rama14-june2027' && item.curated && date(item.event_end || item.event_start,true)>=new Date());
    if(rama>0)all.unshift(all.splice(rama,1)[0]);
    return all;
  }
  function renderFilters() {
    const focused=document.activeElement?.dataset.category;
    filters.replaceChildren();filters.setAttribute('aria-label',t().filter);
    categoryIds.forEach((id,i)=>{
      const count=(data?.items || []).filter(item=>id==='all'||categories(item).includes(id)).length;
      const button=el('button',selected===id?'active':'');button.type='button';button.dataset.category=id;
      button.setAttribute('aria-pressed',String(selected===id));button.setAttribute('aria-controls','news-feed');
      button.append(icon(icons[i]),el('span','',t().categories[i]),el('span','filter-count',String(count)));
      button.addEventListener('click',()=>{selected=id;limit=5;renderFilters();renderFeed();});filters.append(button);
    });
    if(focused)filters.querySelector(`[data-category="${focused}"]`)?.focus({preventScroll:true});
  }
  function matches(item) {
    if(selected!=='all'&&!categories(item).includes(selected))return false;
    const flatten=value=>typeof value==='string'?value:Object.values(value || {}).join(' ');
    return !query || [flatten(item.title),flatten(item.summary),item.source].join(' ').toLocaleLowerCase().includes(query);
  }
  function resetNews() {selected='all';query='';search.value='';limit=5;renderFilters();renderFeed();search.focus({preventScroll:true});}
  function renderFeed() {
    const items=sortedItems().filter(matches), shown=items.slice(0,limit);feed.replaceChildren();
    if(!items.length) {
      const empty=el('div','news-empty');empty.append(el('h3','',t().none),el('p','',!data?t().unavailable:query?t().noSearch:t().empty));
      if(data){const reset=el('button','btn btn-primary',t().reset);reset.type='button';reset.addEventListener('click',resetNews);empty.append(reset);}feed.append(empty);
    } else shown.forEach(item=>feed.append(renderCard(item)));
    status.textContent=data?t().shown(shown.length,items.length):t().unavailable;
    more.hidden=shown.length>=items.length;more.textContent=t().more;
  }
  function renderSources() {
    $('sources-summary').textContent=t().sourceInfo;$('sources-note').textContent=t().sourceNote;
    const list=$('sources-list');list.replaceChildren();
    const sources=Array.isArray(data?.sources)?data.sources:[];
    sources.forEach(source=>{
      const li=el('li'),strong=el('strong','',source.name || source.id),u=url(source.url);
      if(u){const a=el('a');a.href=u;a.target='_blank';a.rel='noopener noreferrer';a.append(strong);li.append(a);}else li.append(strong);
      const good=['ok','success','healthy'].includes(source.status);
      const label=good?t().good:source.status==='curated'?t().curated:source.last_success_at?t().retained:t().unavailableSource;
      const stamp=good?source.last_checked:source.last_success_at;
      li.append(document.createTextNode(' · '+label+(stamp?' · '+formatDate(stamp):'')));list.append(li);
    });
    const freshness=$('news-freshness');freshness.replaceChildren();
    const stamp=data?.generated_at || data?.last_success_at;
    freshness.append(el('strong','',t().checked),el('span','',stamp?formatDate(stamp,true)+' · '+t().localTime:t().saved));
    if(stamp && date(stamp) && Date.now()-date(stamp).getTime()>48*3600*1000)freshness.append(el('span','freshness-warning',t().stale));
  }
  function render() {
    search.placeholder=t().search;$('news-search-label').textContent=t().searchLabel;
    renderFilters();renderFeed();renderSources();updateMenuLabel();
    if(openedItem)renderBrief(openedItem);
  }
  function acceptSnapshot(snapshot) {
    if(snapshot?.schema_version!==2||!Array.isArray(snapshot.items))return false;
    const seen=new Set();const items=snapshot.items.filter(item=>{
      if(!item||!localized(item.title)||!localized(item.summary)||!url(item.url)||!categories(item).length)return false;
      const key=url(item.url);if(seen.has(key))return false;seen.add(key);return true;
    }).slice(0,120);
    if(!items.length)return false;
    data={...snapshot,items};return true;
  }
  search.addEventListener('input',()=>{query=search.value.trim().toLocaleLowerCase();limit=5;renderFeed();});
  more.addEventListener('click',()=>{
    const previous=limit;limit+=6;renderFeed();
    const firstNew=feed.children[previous];if(firstNew){firstNew.tabIndex=-1;firstNew.focus({preventScroll:true});}
  });
  const nav=$('mainNav'),navToggle=$('navToggle');
  function updateMenuLabel(){navToggle.setAttribute('aria-label',navToggle.getAttribute('aria-expanded')==='true'?t().menuClose:t().menuOpen);}
  navToggle.addEventListener('click',()=>{const open=navToggle.getAttribute('aria-expanded')!=='true';navToggle.setAttribute('aria-expanded',String(open));nav.classList.toggle('open',open);updateMenuLabel();});
  nav.addEventListener('click',event=>{if(event.target.closest('a')){nav.classList.remove('open');navToggle.setAttribute('aria-expanded','false');updateMenuLabel();}});
  document.addEventListener('keydown',event=>{if(event.key==='Escape'&&nav.classList.contains('open')){nav.classList.remove('open');navToggle.setAttribute('aria-expanded','false');updateMenuLabel();navToggle.focus();}});
  document.addEventListener('lmrise:language',render);
  acceptSnapshot(window.LMRISE_NEWS);
  applyTranslations(currentLang);
  async function refresh() {
    if(location.protocol==='file:')return;
    const controller=new AbortController();const timeout=setTimeout(()=>controller.abort(),8000);
    try {
      const response=await fetch('news.json',{cache:'no-cache',signal:controller.signal});
      if(!response.ok)throw new Error('Unavailable snapshot');
      const snapshot=await response.json();
      if(data?.generated_at && snapshot.generated_at && snapshot.generated_at<data.generated_at)return;
      if(acceptSnapshot(snapshot))render();
    } catch (_) {
      // The local edition stays usable when a remote refresh is unavailable.
      if(!data)renderFeed();
    } finally {clearTimeout(timeout);}
  }
  refresh();
  setInterval(()=>{if(!document.hidden)refresh();},15*60*1000);
})();
