import React from 'react';
import {afterEach, beforeEach, expect, test, vi} from 'vitest';
import {cleanup, render, screen, within, waitFor} from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import {App} from '../../src/frontend/src/main';

const items=Array.from({length:6},(_,i)=>({id:i+1,title:`Eser ${i+1}`,category:i%2?'film':'kitap',description:'Örnek açıklama',genres:['bilimkurgu'],themes:['gizem'],moods:['karanlık'],creators:['Örnek kişi'],year:2000,image_url:null}));
let requests:{url:string;method:string;body:any}[];
let account:any;
let feedback:Record<number,string>;
const result={content:items[5],score:4,reason:'Gizem eşleşmesi.'};
beforeEach(()=>{
  requests=[];feedback={};account={id:1,email:'demo@example.com',preferences:{},favorites:[6],feedback};
  vi.stubGlobal('fetch',vi.fn(async(input:string,options:any={})=>{
    const url=String(input),method=options.method||'GET',body=options.body?JSON.parse(options.body):null;
    requests.push({url,method,body});
    let data:any;
    if(url==='/api/me')data={...account,feedback};
    else if(url==='/api/contents')data=items;
    else if(url==='/api/me/saved')data=[items[5]];
    else if(url==='/api/me/history')data=[{id:9,created_at:'2026-11-24T10:00:00Z',sources:[{id:1,title:'Eser 1'},{id:2,title:'Eser 2'}],count:1}];
    else if(url==='/api/me/history/9')data={created_at:'2026-11-24T10:00:00Z',sources:items.slice(0,2),request:{answers:{mode:'discover'}},results:{film:[result]},missing_count:0,legacy:false};
    else if(url==='/api/recommend')data={film:[result]};
    else if(/^\/api\/contents\/\d+$/.test(url)){const id=Number(url.split('/').pop());const base=items.find(item=>item.id===id);data=id===6?{...base,imdb_rating:7.7,imdb_rating_source:'https://www.imdb.com/title/tt3148266/',imdb_rating_captured_on:'2026-12-01',trailer_url:'https://www.youtube.com/watch?v=wZNcVYqnCFw',external_links:[{label:'Beyazperde · Orijinal Fragman',url:'https://www.beyazperde.com/diziler/dizi-16835/video-19535909/'},{label:'JustWatch Türkiye',url:'https://www.justwatch.com/tr/tv-sovu/12-maymun'}],first_air_date:'2015-01-16',last_air_date:'2018-07-06',season_count:2,episode_count:3,runtime_status:'final',main_cast:['Aaron Stanford','Amanda Schull'],episodes:[{season:1,number:1,title:'Splinter',airdate:'2015-01-16'},{season:1,number:2,title:'Mentally Divergent',airdate:'2015-01-23'},{season:2,number:1,title:'Year of the Monkey',airdate:'2016-04-18'}],episodes_source_url:'https://api.tvmaze.com/shows/614/episodes'}:{...base};}
    else if(url==='/api/me/preferences'){account={...account,preferences:body};data={preferences:body};}
    else if(url.includes('/api/me/contents/')){const parts=url.split('/');const id=Number(parts[parts.length-2]);if(method==='DELETE')delete feedback[id];else feedback[id]=parts[parts.length-1];data={ok:true};}
    else return new Response(JSON.stringify({detail:'Bulunamadı'}),{status:404});
    return new Response(JSON.stringify(data),{status:200,headers:{'Content-Type':'application/json'}});
  }));
});
afterEach(()=>{cleanup();vi.unstubAllGlobals()});
async function choose(){const user=userEvent.setup();render(<App/>);await user.click(screen.getByRole('button',{name:'Eser seç →'}));await screen.findByRole('button',{name:/Eser 1.*Seç/});return user;}

test('selects up to five sources across category filters and sends preferences and mode',async()=>{
  const user=await choose();
  await user.click(screen.getByRole('button',{name:/Eser 1.*Seç/}));
  const filters=screen.getByRole('group',{name:'Eser kategorisi'});
  await user.click(within(filters).getByRole('button',{name:'Film'}));
  await user.click(screen.getByRole('button',{name:/Eser 2.*Seç/}));
  expect(screen.getByText('Seçilen eserler (2/5)')).toBeTruthy();
  await user.click(within(filters).getByRole('button',{name:'Tümü'}));
  for(const n of [3,4,5,6])await user.click(screen.getByRole('button',{name:new RegExp(`Eser ${n}.*Seç`)}));
  expect(screen.getByText('Seçilen eserler (5/5)')).toBeTruthy();
  expect(screen.getByText(/En fazla 5 eser/)).toBeTruthy();
  await user.click(screen.getByRole('checkbox',{name:'bilimkurgu'}));
  await user.click(screen.getByRole('checkbox',{name:'karanlık'}));
  await user.click(screen.getByRole('radio',{name:/Şaşırt/}));
  await user.click(screen.getByRole('button',{name:'Önerileri göster'}));
  await waitFor(()=>expect(requests.some(r=>r.url==='/api/recommend')).toBe(true));
  const request=requests.find(r=>r.url==='/api/recommend')!;
  expect(request.body.source_ids).toEqual([1,2,3,4,5]);
  expect(request.body.answers).toMatchObject({features:['bilimkurgu'],moods:['karanlık'],mode:'surprise'});
  await user.click(screen.getByRole('button',{name:'← Eser seçimine dön'}));
  expect(screen.getByText('Seçilen eserler (5/5)')).toBeTruthy();
});

test('saved detail returns to saved items even after recommendations exist',async()=>{
  const user=await choose();await user.click(screen.getByRole('button',{name:/Eser 1.*Seç/}));
  await user.click(screen.getByRole('button',{name:'Önerileri göster'}));
  await screen.findByRole('button',{name:'Detay'});
  await user.click(screen.getByRole('button',{name:'Kaydedilenler'}));
  await user.click(await screen.findByRole('button',{name:'Detay'}));
  await user.click(screen.getByRole('button',{name:'← Kaydedilenlere dön'}));
  expect(screen.getByRole('heading',{name:'Kaydedilenler'})).toBeTruthy();
});

test('history names sources and opens stored results without making a new recommendation',async()=>{
  const user=userEvent.setup();render(<App/>);
  await user.click(await screen.findByRole('button',{name:'Profilim'}));
  expect(await screen.findByText('Eser 1 · Eser 2')).toBeTruthy();
  await user.click(screen.getByRole('button',{name:'Sonuçları aç'}));
  expect(await screen.findByText(/tarihindeki kayıtlı sonuçlar/)).toBeTruthy();
  expect(screen.getByText('Gizem eşleşmesi.')).toBeTruthy();
  expect(requests.filter(r=>r.url==='/api/recommend')).toHaveLength(0);
  await user.click(screen.getByRole('button',{name:'← Profilime dön'}));
  expect(screen.getByRole('heading',{name:'Profilim'})).toBeTruthy();
});

test('dislike removes a card and undo restores it',async()=>{
  const user=await choose();await user.click(screen.getByRole('button',{name:/Eser 1.*Seç/}));
  await user.click(screen.getByRole('button',{name:'Önerileri göster'}));
  await user.click(await screen.findByRole('button',{name:'Beğenme'}));
  await waitFor(()=>expect(screen.queryByRole('heading',{name:'Eser 6'})).toBeNull());
  await user.click(screen.getByRole('button',{name:'Geri al'}));
  expect(await screen.findByRole('heading',{name:'Eser 6'})).toBeTruthy();
});

test('profile saves persistent preferences independently of per-request choices',async()=>{
  const user=userEvent.setup();render(<App/>);
  await user.click(await screen.findByRole('button',{name:'Profilim'}));
  await user.click(screen.getByRole('checkbox',{name:'gizem'}));
  await user.click(screen.getByRole('button',{name:'Tercihleri kaydet'}));
  expect(await screen.findByText('Tercihlerin kaydedildi.')).toBeTruthy();
  expect(requests.find(r=>r.url==='/api/me/preferences')?.body.features).toEqual(['gizem']);
});

test('catalog card body selects while the arrow opens detail without changing selection',async()=>{
  const user=await choose();
  expect(screen.getByText('Seçilen eserler (0/5)')).toBeTruthy();
  const select=screen.getByRole('button',{name:'Eser 1 için Seç'});
  expect(select.getAttribute('aria-pressed')).toBe('false');
  await user.click(select);
  expect(screen.getByText('Seçilen eserler (1/5)')).toBeTruthy();
  expect(screen.getByRole('button',{name:'Eser 1 için seçimi kaldır'}).getAttribute('aria-pressed')).toBe('true');
  await user.click(screen.getByRole('button',{name:'Eser 1 detayını aç'}));
  expect(await screen.findByRole('heading',{name:'Eser 1'})).toBeTruthy();
  expect(screen.getByRole('button',{name:/Eser seçimine dön/})).toBeTruthy();
  await user.click(screen.getByRole('button',{name:/Eser seçimine dön/}));
  expect(await screen.findByRole('heading',{name:'Sevdiğin eserleri seç'})).toBeTruthy();
  expect(screen.getByText('Seçilen eserler (1/5)')).toBeTruthy();
  await user.click(screen.getByRole('button',{name:'Eser 1 için seçimi kaldır'}));
  expect(screen.getByText('Seçilen eserler (0/5)')).toBeTruthy();
});

test('detail page uses the editorial layout and only real metadata',async()=>{
  const user=await choose();
  await user.click(screen.getByRole('button',{name:'Eser 1 detayını aç'}));
  expect(await screen.findByRole('heading',{name:'Eser 1'})).toBeTruthy();
  const nav=screen.getByRole('navigation',{name:'Sayfa konumu'});
  expect(within(nav).getByText('Kitap')).toBeTruthy();
  expect(within(nav).getByText('Eser 1')).toBeTruthy();
  expect(screen.getByText('Kitap · 2000')).toBeTruthy();
  expect(screen.getByText('Bu eser için doğrulanmış bir görsel bulunmuyor.')).toBeTruthy();
  const info=screen.getByRole('complementary',{name:'Eser bilgileri'});
  expect(within(info).getByText('Yazar')).toBeTruthy();
  expect(within(info).getByText('Örnek kişi')).toBeTruthy();
  expect(within(info).getByText('2000')).toBeTruthy();
  expect(within(info).getByText('bilimkurgu')).toBeTruthy();
  const chips=screen.getByLabelText('Tür, tema ve atmosfer etiketleri');
  expect(within(chips).getByText('bilimkurgu')).toBeTruthy();
  expect(within(chips).getByText('gizem')).toBeTruthy();
  expect(within(chips).getByText('karanlık')).toBeTruthy();
  expect(screen.queryByText(/IMDb|Oyuncular|Sezon/)).toBeNull();
  await user.click(screen.getByRole('button',{name:'Kaydet'}));
  await waitFor(()=>expect(requests.some(r=>r.method==='PUT'&&r.url==='/api/me/contents/1/favorite')).toBe(true));
  await user.click(screen.getByRole('button',{name:'Öneri bul'}));
  await user.click(within(screen.getByRole('group',{name:'Hedef kategori seç'})).getByRole('button',{name:'Film'}));
  await waitFor(()=>expect(requests.find(r=>r.url==='/api/recommend')?.body.answers.categories).toEqual(['film']));
});

test('detail fetch adds IMDb snapshot and seasons only when the response has them',async()=>{
  const user=await choose();
  await user.click(screen.getByRole('button',{name:'Eser 1 detayını aç'}));
  await screen.findByRole('heading',{name:'Eser 1'});
  await waitFor(()=>expect(requests.some(r=>r.url==='/api/contents/1')).toBe(true));
  expect(screen.queryByLabelText(/IMDb puanı/)).toBeNull();
  expect(screen.queryByRole('group',{name:'Sezon seç'})).toBeNull();
  await user.click(screen.getByRole('button',{name:/Eser seçimine dön/}));
  await user.click(await screen.findByRole('button',{name:'Eser 6 detayını aç'}));
  const card=await screen.findByLabelText('IMDb puanı 7,7/10');
  expect(card.textContent).toContain('7,7');
  expect(within(card).getByRole('link',{name:'Puan kaynağı'}).getAttribute('href')).toBe('https://www.imdb.com/title/tt3148266/');
  expect(within(card).getByText('01.12.2026 itibarıyla')).toBeTruthy();
  await user.click(screen.getByRole('tab',{name:/Bölümler/}));
  await screen.findByRole('group',{name:'Sezon seç'});
  expect(screen.getByText('Splinter')).toBeTruthy();
  await user.click(screen.getByRole('button',{name:'2. sezon'}));
  expect(screen.getByText('Year of the Monkey')).toBeTruthy();
  expect(screen.queryByText('Splinter')).toBeNull();
  const info=screen.getByRole('complementary',{name:'Eser bilgileri'});
  expect(within(info).getByText('2015–2018')).toBeTruthy();
  expect(within(info).getByText('2 sezon')).toBeTruthy();
  expect(within(info).getByText('3 bölüm')).toBeTruthy();
  expect(within(info).getByText('Tamamlandı (final)')).toBeTruthy();
  expect(within(info).getByText(/Aaron Stanford/)).toBeTruthy();
  expect(screen.getByRole('link',{name:'Bölüm verisi: TVmaze'}).getAttribute('href')).toBe('https://api.tvmaze.com/shows/614/episodes');
});

test('official trailer opens an in-page privacy-enhanced player only on demand',async()=>{
  const user=await choose();
  await user.click(screen.getByRole('button',{name:'Eser 1 detayını aç'}));
  await screen.findByRole('heading',{name:'Eser 1'});
  await waitFor(()=>expect(requests.some(r=>r.url==='/api/contents/1')).toBe(true));
  expect(screen.queryByRole('button',{name:/Fragmanı izle/})).toBeNull();
  await user.click(screen.getByRole('button',{name:/Eser seçimine dön/}));
  await user.click(await screen.findByRole('button',{name:'Eser 6 detayını aç'}));
  const open=await screen.findByRole('button',{name:/Fragmanı izle/});
  expect(screen.queryByTitle('Eser 6 dizi fragmanı')).toBeNull();
  await user.click(open);
  const frame=screen.getByTitle('Eser 6 dizi fragmanı');
  expect(frame.tagName).toBe('IFRAME');
  expect(frame.getAttribute('src')).toBe('https://www.youtube-nocookie.com/embed/wZNcVYqnCFw?rel=0');
  expect(screen.getByRole('button',{name:/Fragmanı kapat/}).getAttribute('aria-expanded')).toBe('true');
  const fallback=screen.getByRole('link',{name:/YouTube üzerinde izle/});
  expect(fallback.getAttribute('href')).toBe('https://www.youtube.com/watch?v=wZNcVYqnCFw');
  expect(fallback.getAttribute('rel')).toContain('noopener');
  await user.click(screen.getByRole('button',{name:/Fragmanı kapat/}));
  expect(screen.queryByTitle('Eser 6 dizi fragmanı')).toBeNull();
});

test('Türkiye external links render as separate safe links',async()=>{
  const user=await choose();
  await user.click(await screen.findByRole('button',{name:'Eser 6 detayını aç'}));
  const links=await screen.findByLabelText('Türkiye bağlantıları');
  const beyazperde=within(links).getByRole('link',{name:'Beyazperde · Orijinal Fragman'});
  expect(beyazperde.getAttribute('href')).toBe('https://www.beyazperde.com/diziler/dizi-16835/video-19535909/');
  expect(beyazperde.getAttribute('target')).toBe('_blank');
  expect(within(links).getByRole('link',{name:'JustWatch Türkiye'}).getAttribute('href')).toBe('https://www.justwatch.com/tr/tv-sovu/12-maymun');
  await user.click(screen.getByRole('button',{name:/Eser seçimine dön/}));
  await user.click(await screen.findByRole('button',{name:'Eser 1 detayını aç'}));
  await waitFor(()=>expect(requests.some(r=>r.url==='/api/contents/1')).toBe(true));
  expect(screen.queryByLabelText('Türkiye bağlantıları')).toBeNull();
});
