import React from 'react';
import {afterEach,expect,test,vi} from 'vitest';
import {cleanup,render,screen} from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import {TopicRecommendations} from '../../src/frontend/src/TopicRecommendations';

afterEach(()=>{cleanup();vi.unstubAllGlobals()});

test('topic-only discovery needs no source work',async()=>{
  const fetch=vi.fn(async(url:string,options?:RequestInit)=>({ok:true,json:async()=>url.endsWith('/topics')?[{name:'zombi salgını',count:2}]:{film:[{content:{id:1,title:'Train to Busan',category:'film'},reason:'Ortak konu: zombi salgını.'}]}}));
  vi.stubGlobal('fetch',fetch);
  const open=vi.fn();
  render(<TopicRecommendations onOpen={open} categories={['film']}/>);
  const user=userEvent.setup();
  await user.click(screen.getByText('Konu listesinden seç veya dışla'));
  await user.click(await screen.findByRole('checkbox',{name:/zombi salgını/}));
  await user.click(screen.getByRole('button',{name:'Konu önerilerini göster'}));
  await user.click(await screen.findByRole('button',{name:'Detay: Train to Busan'}));
  expect(open).toHaveBeenCalledWith(1);
  const call=fetch.mock.calls.find(([url])=>url.endsWith('/topics/recommend'));
  expect(JSON.parse(call?.[1]?.body as string)).toEqual({source_ids:[],topics:['zombi salgını'],excluded_topics:[],query:'',match:'all',limit:8,categories:['film']});
});

test('text query exposes interpreted and unsupported words and hides outdated results',async()=>{
  const fetch=vi.fn(async(url:string)=>({ok:true,json:async()=>url.includes('/resolve?')?{topics:['zombi salgını'],excluded_topics:[],unparsed:['komik']}:url.endsWith('/topics')?[{name:'zombi salgını',count:2}]:{film:[{content:{id:1,title:'Train to Busan',category:'film'},reason:'Seçtiğin konularla eşleşiyor: zombi salgını.'}]}}));
  vi.stubGlobal('fetch',fetch);
  render(<TopicRecommendations onOpen={vi.fn()} categories={['film']}/>);
  const user=userEvent.setup();
  await user.type(screen.getByRole('textbox',{name:'İsteğini yaz'}),'zombi komik olsun');
  await user.click(screen.getByRole('button',{name:'Konu önerilerini göster'}));
  expect(await screen.findByRole('button',{name:'Detay: Train to Busan'})).toBeTruthy();
  expect(screen.getByText(/Yorumlanmayan sözcükler: komik/)).toBeTruthy();
  await user.clear(screen.getByRole('textbox',{name:'İsteğini yaz'}));
  expect(screen.queryByRole('button',{name:'Detay: Train to Busan'})).toBeNull();
});

test('topic exclusion and any-match are sent explicitly',async()=>{
  const fetch=vi.fn(async(url:string,_options?:RequestInit)=>({ok:true,json:async()=>url.endsWith('/topics')?[{name:'zombi salgını',count:2},{name:'uzay yolculuğu',count:5}]:{film:[]}}));
  vi.stubGlobal('fetch',fetch);
  render(<TopicRecommendations sourceIds={[5]} onOpen={vi.fn()} categories={['film']}/>);
  const user=userEvent.setup();
  await user.click(screen.getByText('Konu listesinden seç veya dışla'));
  await user.click(await screen.findByRole('button',{name:'zombi salgını konusunu dışla'}));
  await user.selectOptions(screen.getByRole('combobox',{name:'Konu eşleştirme'}),'any');
  await user.click(screen.getByRole('button',{name:'Konu önerilerini göster'}));
  await screen.findByText(/Bu koşulları karşılayan/);
  const call=fetch.mock.calls.find(([url])=>url.endsWith('/topics/recommend'));
  expect(JSON.parse(call?.[1]?.body as string)).toMatchObject({source_ids:[5],excluded_topics:['zombi salgını'],match:'any'});
});
