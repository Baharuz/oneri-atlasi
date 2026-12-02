import {useEffect, useState} from 'react';

type Work = {id:number;title:string;category:string};
type Row = {content:Work;reason:string};
type Groups = Record<string,Row[]>;
const names:Record<string,string>={kitap:'Kitap',film:'Film',dizi:'Dizi',oyun:'Oyun'};

async function request(path:string,data?:unknown){
  const csrf=document.cookie.split('; ').find(value=>value.startsWith('csrf='))?.slice(5);
  const response=await fetch('/api'+path,{method:data?'POST':'GET',credentials:'include',headers:{'Content-Type':'application/json',...(csrf?{'X-CSRF-Token':decodeURIComponent(csrf)}:{})},...(data?{body:JSON.stringify(data)}:{})});
  if(!response.ok)throw new Error('Konu önerileri alınamadı. Yeniden deneyebilirsin.');
  return response.json();
}

export function TopicRecommendations({sourceIds=[],categories=['kitap','film','dizi','oyun'],onOpen,excludedIds=[]}:{sourceIds?:number[];categories?:string[];onOpen:(id:number)=>void;excludedIds?:number[]}){
  const [topics,setTopics]=useState<{name:string;count:number}[]>([]);
  const [chosen,setChosen]=useState<string[]>([]),[search,setSearch]=useState('');
  const [groups,setGroups]=useState<Groups|null>(null),[error,setError]=useState(''),[busy,setBusy]=useState(false);
  useEffect(()=>{let active=true;request('/topics').then(data=>{if(active&&Array.isArray(data))setTopics(data)}).catch(()=>{if(active)setError('Konu listesi alınamadı.')});return()=>{active=false}},[]);
  async function load(){
    setBusy(true);setError('');setGroups(null);
    try{setGroups(await request('/topics/recommend',{source_ids:sourceIds,topics:sourceIds.length?[]:chosen,categories}))}
    catch(e){setError(e instanceof Error?e.message:'İstek başarısız')}
    finally{setBusy(false)}
  }
  const available=topics.filter(topic=>topic.count>0&&topic.name.toLocaleLowerCase('tr').includes(search.toLocaleLowerCase('tr')));
  return <section className="panel" aria-label={sourceIds.length?'Konusu benzer eserler':'Konuya göre keşfet'}>
    <h2>{sourceIds.length?'Konusu benzer eserler':'Konuya göre keşfet'}</h2>
    <p>{sourceIds.length?'Kaynak eserlerin sınıflandırılmış konularını paylaşan eserleri bul.':'Eser seçmene gerek yok. Örneğin yalnızca zombi salgını seçebilirsin. Birden fazla konu seçersen tümünü içeren eserler gösterilir.'}</p>
    {!sourceIds.length&&<><label>Konu ara<input value={search} placeholder="Örneğin: zombi" onChange={e=>setSearch(e.target.value)}/></label><div className="preference-options">{available.map(topic=><label className="preference-option" key={topic.name}><input type="checkbox" checked={chosen.includes(topic.name)} disabled={busy||(!chosen.includes(topic.name)&&chosen.length>=5)} onChange={()=>{setGroups(null);setChosen(current=>current.includes(topic.name)?current.filter(value=>value!==topic.name):[...current,topic.name])}}/>{topic.name} ({topic.count})</label>)}</div>{!available.length&&<p>Bu aramada sınıflandırılmış konu bulunamadı.</p>}</>}
    <button className="secondary" disabled={busy||(!sourceIds.length&&!chosen.length)} onClick={()=>void load()}>{busy?'Konular eşleştiriliyor…':'Konu önerilerini göster'}</button>
    {error&&<p role="alert">{error}</p>}
    {groups&&Object.entries(groups).map(([category,rows])=>{const visible=rows.filter(row=>!excludedIds.includes(row.content.id));return <section key={category}><h3>{names[category]||category}</h3>{visible.length?<ul>{visible.map(row=><li key={row.content.id}><button className="textbutton" onClick={()=>onOpen(row.content.id)}>{row.content.title}</button><p>{row.reason}</p></li>)}</ul>:<p>Bu kategoride eşleşen sınıflandırılmış eser bulunamadı.</p>}</section>})}
    <p><small>Konu sınıflandırması ilk aşamada seçili eserleri kapsar; konu atanmamış eserler bu listede görünmez.</small></p>
  </section>;
}
