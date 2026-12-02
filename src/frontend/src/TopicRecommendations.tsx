import {useEffect, useRef, useState} from 'react';

type Work = {id:number;title:string;category:string;description?:string;image_url?:string|null;image_credit?:string|null;image_source_url?:string|null;topics?:string[]};
type Row = {content:Work;reason:string;matched_topics?:string[]};
type Groups = Record<string,Row[]>;
type Topic = {name:string;count:number;categories?:Record<string,number>};
type Resolution = {topics:string[];excluded_topics:string[];unparsed:string[]};
const names:Record<string,string>={kitap:'Kitap',film:'Film',dizi:'Dizi',oyun:'Oyun'};

async function request(path:string,data?:unknown,signal?:AbortSignal){
  const csrf=document.cookie.split('; ').find(value=>value.startsWith('csrf='))?.slice(5);
  const response=await fetch('/api'+path,{method:data?'POST':'GET',credentials:'include',signal,headers:{'Content-Type':'application/json',...(csrf?{'X-CSRF-Token':decodeURIComponent(csrf)}:{})},...(data?{body:JSON.stringify(data)}:{})});
  if(!response.ok){const error=await response.json().catch(()=>({}));throw new Error(typeof error.detail==='string'?error.detail:'Konu önerileri alınamadı. Yeniden deneyebilirsin.')}
  return response.json();
}

export function TopicRecommendations({sourceIds=[],categories=['kitap','film','dizi','oyun'],onOpen,excludedIds=[]}:{sourceIds?:number[];categories?:string[];onOpen:(id:number)=>void;excludedIds?:number[]}){
  const [topics,setTopics]=useState<Topic[]>([]),[topicError,setTopicError]=useState('');
  const [chosen,setChosen]=useState<string[]>([]),[excluded,setExcluded]=useState<string[]>([]);
  const [search,setSearch]=useState(''),[query,setQuery]=useState(''),[match,setMatch]=useState('all');
  const [groups,setGroups]=useState<Groups|null>(null),[resolution,setResolution]=useState<Resolution|null>(null);
  const [resolvedQuery,setResolvedQuery]=useState('');
  const [error,setError]=useState(''),[busy,setBusy]=useState(false),[limit,setLimit]=useState(8),[resultKey,setResultKey]=useState('');
  const pending=useRef<AbortController|null>(null);
  const key=JSON.stringify([sourceIds,categories,chosen,excluded,query,match,limit]);
  useEffect(()=>{const controller=new AbortController();request('/topics',undefined,controller.signal).then(data=>{if(!controller.signal.aborted&&Array.isArray(data))setTopics(data)}).catch(()=>{if(!controller.signal.aborted)setTopicError('Konu listesi alınamadı. Sayfayı yeniden açarak tekrar deneyebilirsin.')});return()=>{controller.abort();pending.current?.abort()}},[]);
  async function load(){
    pending.current?.abort();const controller=new AbortController();pending.current=controller;
    setBusy(true);setError('');setGroups(null);setResolution(null);
    try{
      const parsed:Resolution=query.trim()?await request('/topics/resolve?q='+encodeURIComponent(query),undefined,controller.signal):{topics:[],excluded_topics:[],unparsed:[]};
      if(!controller.signal.aborted){setResolution(parsed);setResolvedQuery(query)}
      const result=await request('/topics/recommend',{source_ids:sourceIds,topics:chosen,excluded_topics:excluded,query,match,limit,categories},controller.signal);
      if(!controller.signal.aborted){setGroups(result);setResultKey(key)}
    }catch(e){if(!controller.signal.aborted)setError(e instanceof Error?e.message:'İstek başarısız')}
    finally{if(!controller.signal.aborted)setBusy(false)}
  }
  function toggle(topic:string,negative=false){
    const values=negative?excluded:chosen;
    if(!values.includes(topic)&&values.length>=5)return;
    (negative?setExcluded:setChosen)(values.includes(topic)?values.filter(value=>value!==topic):[...values,topic]);
    (negative?setChosen:setExcluded)(current=>current.filter(value=>value!==topic));
  }
  const count=(topic:Topic)=>topic.categories?categories.reduce((total,category)=>total+(topic.categories?.[category]||0),0):topic.count;
  const available=topics.filter(topic=>count(topic)>0&&topic.name.toLocaleLowerCase('tr').includes(search.toLocaleLowerCase('tr'))).sort((a,b)=>count(b)-count(a)||a.name.localeCompare(b.name,'tr'));
  const show=groups&&resultKey===key;
  return <section className="panel topic-discovery" aria-label={sourceIds.length?'Konusu benzer eserler':'Konuya göre keşfet'}>
    <h2>{sourceIds.length?'Konusu benzer eserler':'Konuya göre keşfet'}</h2>
    <p>{sourceIds.length?'Kaynak eserlerin konularına göre keşfet veya aşağıdan istediğin konuyu ayrıca belirt.':'Eser seçmeden konunu yaz veya listeden seç.'}</p>
    <label>İsteğini yaz<input value={query} maxLength={300} disabled={busy} placeholder="Zombi olsun yeter" onChange={e=>setQuery(e.target.value)}/></label>
    <p><small>Tanımlı konu ve eş anlamlıları tanınır. Örnek: “uzay ama zombi olmasın”. Serbest metindeki her ayrıntı yorumlanmaz.</small></p>
    <div className="actions">{['zombi olsun yeter','zaman döngüsü','uzay ama zombi olmasın'].map(example=><button key={example} className="textbutton" disabled={busy} onClick={()=>setQuery(example)}>{example}</button>)}</div>
    <details><summary>Konu listesinden seç veya dışla</summary><label>Konu ara<input value={search} placeholder="Örneğin: zombi" onChange={e=>setSearch(e.target.value)}/></label>
      {topicError&&<p role="alert">{topicError}</p>}
      <div className="topic-options">{available.map(topic=><div className="topic-option" key={topic.name}><label><input type="checkbox" checked={chosen.includes(topic.name)} disabled={busy||(!chosen.includes(topic.name)&&chosen.length>=5)} onChange={()=>toggle(topic.name)}/>{topic.name} ({count(topic)})</label><button className="textbutton" aria-label={topic.name+' konusunu dışla'} aria-pressed={excluded.includes(topic.name)} disabled={busy||(!excluded.includes(topic.name)&&excluded.length>=5)} onClick={()=>toggle(topic.name,true)}>{excluded.includes(topic.name)?'Dışlandı · geri al':'İstemiyorum'}</button></div>)}</div>
      {!available.length&&!topicError&&<p>Bu kategorilerde ve aramada sınıflandırılmış konu bulunamadı.</p>}
    </details>
    {!!(chosen.length||excluded.length)&&<p>İstenen: {chosen.join(', ')||'kaynak eserlerin konuları'} · Dışlanan: {excluded.join(', ')||'yok'}</p>}
    <label>Konu eşleştirme<select value={match} disabled={busy} onChange={e=>setMatch(e.target.value)}><option value="all">Seçtiğim konuların hepsi bulunsun</option><option value="any">Seçtiğim konulardan en az biri bulunsun</option></select></label>
    <label>Kategori başına sonuç<select value={limit} disabled={busy} onChange={e=>setLimit(Number(e.target.value))}>{[8,16,24].map(value=><option key={value} value={value}>{value}</option>)}</select></label>
    <div className="actions"><button className="secondary" disabled={busy||(!sourceIds.length&&!chosen.length&&!query.trim())} onClick={()=>void load()}>{busy?'Konular eşleştiriliyor…':'Konu önerilerini göster'}</button><button className="textbutton" disabled={busy} onClick={()=>{setChosen([]);setExcluded([]);setQuery('');setSearch('');setGroups(null);setResolution(null);setError('')}}>Tercihleri temizle</button></div>
    {busy&&<p role="status">Konu önerileri hazırlanıyor…</p>}
    {error&&<p role="alert">{error}</p>}
    {resolution&&resolvedQuery===query&&<div role="status">Yazından tanınan konular: {resolution.topics.join(', ')||'yok'}. Dışlanan: {resolution.excluded_topics.join(', ')||'yok'}.{resolution.unparsed.length>0&&<p>Yorumlanmayan sözcükler: {resolution.unparsed.join(', ')}. Bu ayrıntılar filtreye uygulanmadı.</p>}</div>}
    {show&&Object.entries(groups).map(([category,rows])=>{const visible=rows.filter(row=>!excludedIds.includes(row.content.id));return <section key={category}><h3>{names[category]||category} · {visible.length} öneri</h3>{visible.length?<div className="resultgrid">{visible.map(row=><article className="card" key={row.content.id}>{row.content.image_url&&<img className="topic-poster" src={row.content.image_url} alt={row.content.title+' görseli'} loading="lazy" onError={e=>{e.currentTarget.hidden=true}}/>}<div className="cardbody">{row.content.image_credit&&<p className="imagecredit">Görsel: {row.content.image_source_url?.startsWith('https://')?<a href={row.content.image_source_url} target="_blank" rel="noopener noreferrer">{row.content.image_credit}</a>:row.content.image_credit}</p>}<h4>{row.content.title}</h4>{row.content.description&&<p>{row.content.description}</p>}<p className="reason"><strong>Neden önerildi?</strong> {row.reason}</p><button className="secondary compact" onClick={()=>onOpen(row.content.id)}>Detay: {row.content.title}</button></div></article>)}</div>:<p>Bu koşulları karşılayan sınıflandırılmış eser bulunamadı. Konu sayısını azaltabilir veya başka kategori seçebilirsin. İlgisiz eserler eklenmedi.</p>}</section>})}
    <p><small>Konu atanmamış eserler bu listede görünmez. Konular ortak bir başlangıç noktasıdır; eserlerin aynı hikâyeyi anlattığı anlamına gelmez.</small></p>
  </section>;
}
