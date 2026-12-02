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
  await user.click(await screen.findByRole('checkbox',{name:/zombi salgını/}));
  await user.click(screen.getByRole('button',{name:'Konu önerilerini göster'}));
  await user.click(await screen.findByRole('button',{name:'Train to Busan'}));
  expect(open).toHaveBeenCalledWith(1);
  const call=fetch.mock.calls.find(([url])=>url.endsWith('/topics/recommend'));
  expect(JSON.parse(call?.[1]?.body as string)).toEqual({source_ids:[],topics:['zombi salgını'],categories:['film']});
});
