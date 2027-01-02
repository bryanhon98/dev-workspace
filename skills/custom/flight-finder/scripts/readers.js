// Paste ONE section into an open results page with the browser's JavaScript tool, then run ff(days,kg). It clicks
// only the site's own day arrows, price sorting and luggage box. Then run await ffWait() until a line says END.
// Trip.com and Traveloka take the departure hours as a third value, for example ff(1,0,'0900-1200'), and then leave out other flights.
// Each section also keeps itself in the tab: on the next page of that site window.ff=eval(sessionStorage.ff) is enough,
// as the first command of a script.
// BUNDLE = an airline that never includes luggage, sold together with paid luggage.
// BY THE AIRLINE'S RULE = every airline of the trip includes luggage in its cheapest Economy ticket: 20 kg or more, Firefly 10 kg.
// Read on the airlines' own pages on 2027-01-02, for flights within Asia.

// ==== Google Flights ====
window.ff=async(days=1,kg=0)=>{const W=ms=>new Promise(r=>setTimeout(r,ms)),out=window.ffOut=[],put=s=>{out.push(s);sessionStorage.ffOut=JSON.stringify(out)};let seen=0;
window.ffWait=async()=>{for(let i=0;i<50&&out[out.length-1]!=='END';i++)await W(500);const x=out.slice(seen);seen=out.length;return x};
const rule=names=>names.split(/, | and /).every(x=>kg<=20&&/^(Malaysia Airlines|Royal Brunei|Singapore Airlines|Cathay Pacific|China Airlines|EVA Air|STARLUX|Korean Air|JAL|Japan Airlines)/i.test(x)||kg<=10&&/^Firefly/i.test(x));
const box=l=>[...document.querySelectorAll('input[aria-label="'+l+'"]')].map(x=>x.value).find(Boolean)||'',n=s=>+(s||'').replace(/\D/g,'');
const read=()=>{const t=document.body.innerText,rows=[...document.querySelectorAll('li [aria-label^="From "]')].map(e=>{const l=e.getAttribute('aria-label').replace(/[\u202f\u00a0]/g,' '),x=(e.closest('li')||e).innerText;
return{my:/Malaysian ringgit/.test(l),air:(l.match(/ with (.+?)\./)||[])[1]||'?',p:n((l.match(/From ([\d,]+)/)||[])[1]),d:(l.match(/ on \w+, (\w+ \d+)/)||[])[1]||'',s:[(l.match(/ with (.+?)\./)||[])[1],(l.match(/ at (\d+:\d+ [AP]M) on/)||[])[1],/Nonstop/.test(l)?'direct':(l.match(/\d+ stops?/)||[])[0],(x.match(/[A-Z]{3}\u2013[A-Z]{3}/)||[])[0],/Self transfer/i.test(x)?'SELF-TRANSFER':'',/Separate tickets/i.test(x)?'SEPARATE TICKETS':''].filter(Boolean).join(' ')}}).filter(r=>r.my).sort((a,b)=>a.p-b.p);
return{t,rows,tab:n((t.match(/Cheapest\s+from\s+MYR\s*([\d,]+)/)||[])[1]),dep:box('Departure'),ret:box('Return')}};
try{for(let i=0;i<days;i++){let a,ok=0,prev='';for(let k=0;k<80&&!ok;k++){a=read();if(/unusual traffic|not a robot/i.test(a.t)){put('ROBOT CHECK: stop');put('END');return}
const f=a.rows[0],sig=a.dep+a.ret+a.tab,day=f&&a.dep.includes(f.d.replace(/(\w{3})\w* (\d+)/,'$1 $2'));ok=day&&!/Checking online/.test(a.t)&&a.tab&&f.p===a.tab&&sig===prev;prev=sig;if(!ok)await W(500)}
// The flights with luggage can be below the button for more flights.
const more=[...document.querySelectorAll('button[aria-label="View more flights"]')][0];if(ok&&kg&&more&&!a.rows.some(r=>rule(r.air)&&!/SELF-TRANSFER/.test(r.s))){more.click();await W(2500);a=read()}
put([new Date().toTimeString().slice(0,5),a.dep+(a.ret?' to '+a.ret:''),ok?'finished':'NOT FINISHED','MYR '+(a.tab||'?'),...a.rows.slice(0,3).map(r=>r.p+' '+r.s),...(kg?['LUGGAGE BY THE AIRLINE\'S RULE'+(a.ret?' ON THE WAY OUT':'')+': '+(a.rows.filter(r=>rule(r.air)&&!/SELF-TRANSFER/.test(r.s)).slice(0,1).map(r=>r.p+' '+r.s)[0]||'none')]:[])].join(' | '));
if(i<days-1){const b=[...document.querySelectorAll('button[jsname="a1ZUMe"]')].filter(x=>x.offsetParent);if(!b[1]){put('NO BUTTON FOR THE NEXT DAY: open the link of that day in a new tab');break}for(const x of b.length>2?[b[3],b[1]]:[b[1]]){x.click();await W(900)}}}}catch(e){put('STOPPED BY AN ERROR: '+e.message)}put('END')};
sessionStorage.ff=ff.toString();

// ==== Skyscanner ====
window.ff=async(days=1,kg=0)=>{const W=ms=>new Promise(r=>setTimeout(r,ms)),out=window.ffOut=[],put=s=>{out.push(s);sessionStorage.ffOut=JSON.stringify(out)};let seen=0;
window.ffWait=async()=>{for(let i=0;i<50&&out[out.length-1]!=='END';i++)await W(500);const x=out.slice(seen);seen=out.length;return x};
const T=()=>document.body.innerText.replace(/[\u00a0\u202f]/g,' '),n=s=>+s.replace(/\D/g,''),bag=()=>document.getElementById('baggage-filter-checked-bag'),never=/AirAsia|Scoot|Viet ?jet|Cebu|Jetstar|ZIPAIR|Peach|Spring|(HK|Hong Kong) Express/i,date=()=>(document.querySelector('[data-testid=dates-btn]')||{}).innerText||'';
// The hidden text has the total for everybody, the rest of the page the price for one person.
const adults=+new URL(location.href).searchParams.get('adultsv2')||1;
const air=()=>{const L=T().split('\n').map(x=>x.trim()).filter(Boolean),o={};for(let k=L.lastIndexOf('Airlines')+1;k&&k<L.length-1;k++){const p=L[k+1].match(/^from RM\s?([\d,]+)/);if(p)o[L[k]]=n(p[1])}return o};
const rows=()=>[...new Set([...T().replace(/\s+/g,' ').matchAll(/Total cost RM\s?([\d,]+)\.(.*?)(?=Total cost RM|$)/g)].map(m=>Math.round(n(m[1])/adults)+' '+[...m[2].matchAll(/light with ([^.]+)\. ?Departing from ([^.]*?) at (\d\d:\d\d), arriving in ([^.]*?) at [^.]*\. ?(Direct|Indirect) flight[^.]*?(?:with (\w+) stop|\.)/g)].map(x=>[x[1],x[3],x[2],'>',x[4],x[5]==='Direct'?'direct':(x[6]||'')+' stop'].join(' ').replace(/ International/g,'')).join(' + ')+(/self.transfer/i.test(m[2])?' SELF-TRANSFER':'')))].sort((a,b)=>parseInt(a)-parseInt(b));
const box=async on=>{for(let k=0;k<3;k++){for(let j=0;j<20&&!bag();j++)await W(300);if(!bag())return 0;if(bag().checked===on)return 1;bag().click();for(let j=0;j<20&&!(bag()&&bag().checked===on);j++)await W(300);await W(900)}return 0};let was='';
try{for(let i=0;i<days;i++){let t,ok=0,prev='';for(let k=0;k<80&&!ok;k++){t=T();if(/person or a robot|press (&|and) hold/i.test(t)){put('ROBOT CHECK: stop');put('END');return}
const c=(t.match(/Cheapest\s+RM\s?([\d,]+)/)||[])[1],sig=date()+c;ok=date()!==was&&/\d+ results?/.test(t)&&!/Checking prices/.test(t)&&c&&sig===prev;prev=sig;if(!ok)await W(500)}
was=date();let low=(t.match(/Cheapest\s+RM\s?([\d,]+)/)||[])[1],more=rows().slice(0,3);
if(kg){const on=await box(true)&&Object.entries(air()).sort((a,b)=>a[1]-b[1]),pick=(f,c)=>(on||[]).filter(f).slice(0,c).map(x=>x[1]+' '+x[0]),mix=x=>/combination/i.test(x[0]),own=pick(x=>!never.test(x[0])&&!mix(x),4);low=parseInt(own[0]);
more=on?['WITH LUGGAGE: '+(own.join(', ')||'none'),'BUNDLE: '+(pick(x=>never.test(x[0]),1)[0]||'none'),'SEVERAL AIRLINES: '+(pick(mix,1)[0]||'none')]:['NO LUGGAGE BOX FOUND']}
put([new Date().toTimeString().slice(0,5),was,ok?'finished':'NOT FINISHED','MYR '+(low||'?'),...more].join(' | '));if(i<days-1){const b=[...document.querySelectorAll('button[aria-label="1 day later"]')];if(!b[0]){put('NO BUTTON FOR THE NEXT DAY: open the link of that day in a new tab');break}for(const x of b.reverse()){x.click();await W(1200)}}}}catch(e){put('STOPPED BY AN ERROR: '+e.message)}put('END')};
sessionStorage.ff=ff.toString();

// ==== momondo and Cheapflights (one day per page) ====
window.ff=async(days=1,kg=0)=>{const W=ms=>new Promise(r=>setTimeout(r,ms)),out=window.ffOut=[];window.ffWait=async()=>{for(let i=0;i<50&&out[out.length-1]!=='END';i++)await W(500);return out};
const T=()=>document.body.innerText.replace(/\s+/g,' '),cut=x=>x.length>170?x.slice(0,90)+' ... '+x.slice(-75):x,never=/AirAsia|Scoot|Viet ?jet|Cebu|Jetstar|ZIPAIR|Peach|Spring|(HK|Hong Kong) Express/i;
const rule=names=>names.split(/, | and /).every(x=>kg<=20&&/^(Malaysia Airlines|Royal Brunei|Singapore Airlines|Cathay Pacific|China Airlines|EVA Air|STARLUX|Korean Air|JAL|Japan Airlines)/i.test(x)||kg<=10&&/^Firefly/i.test(x));
const g=()=>[...document.querySelectorAll('[aria-label^="Result item"]')].map(e=>[e.innerText.replace(/\s+/g,' '),e.innerText.split('\n').some(y=>rule(y.trim()))]).map(([x,sure])=>({sure,p:+((x.match(/RM\s?([\d,]+)/)||[])[1]||'').replace(/,/g,''),bag:+(x.match(/ \d (\d) RM\b/)||[])[1],s:cut(x.replace(/^.*?Compare /,'').replace(/ Select.*$/,'').replace(/\b([A-Z]{3})[A-Z][a-z]+( [A-Z][a-z]+)* Intl/g,'$1'))+(/self.transfer/i.test(x)?' SELF-TRANSFER':''),x})).filter(r=>r.p).sort((a,b)=>a.p-b.p),show=(r,k)=>r.slice(0,k).map(x=>x.s).join(', ')||'none';
const other=()=>!g().length&&[...document.querySelectorAll('[aria-label^="Result item"]')].some(e=>/([$\u20ac\u00a3\u00a5\u20b9\u0e3f]|USD|SGD|BND|IDR|THB|EUR|GBP|AUD) ?\d/.test(e.innerText));
try{let p='',n=0;for(let i=0;i<80&&n<4;i++){if(other()){out.push('NOT IN MYR: choose MYR in the menu at the top right of this page, then read it again','END');return}
const a=g(),s=a.length+'|'+(a[0]||{}).p+(T().match(/\d+ of [\d,]+/)||[''])[0];n=a.length&&s===p&&!/Loading|Searching/i.test(T().slice(0,800))&&!/have fully loaded/.test(T())?n+1:0;p=s;await W(600)}
const t=T(),r=g();out.push([new Date().toTimeString().slice(0,5),location.hostname.split('.')[1],location.pathname.split('/').slice(2,5).join(' '),n>3?'finished':'NOT FINISHED',(t.match(/Cheapest (\S+ ?[\d,]+)/)||[])[1]||'?',...(!kg?[show(r,3)]:r.some(x=>x.bag)?['LUGGAGE IN THE PRICE: '+show(r.filter(x=>x.bag&&!never.test(x.x)),3),'BUNDLE: '+show(r.filter(x=>x.bag&&never.test(x.x)),1)]:['LUGGAGE NOT SHOWN: '+show(r.filter(x=>!never.test(x.x)),2),'LUGGAGE BY THE AIRLINE\'S RULE: '+show(r.filter(x=>x.sure&&!/self.transfer/i.test(x.x)),1)])].join(' | '))}catch(e){out.push('STOPPED BY AN ERROR: '+e.message)}out.push('END')};
sessionStorage.ff=ff.toString();

// ==== Trip.com (one day per page) ====
window.ff=async(days=1,kg=0,hours='')=>{const inside=x=>!hours||x.replace(':','')>=hours.slice(0,4)&&x.replace(':','')<=hours.slice(5);const W=ms=>new Promise(r=>setTimeout(r,ms)),out=window.ffOut=[],put=s=>{out.push(s);sessionStorage.ffOut=JSON.stringify(out)};let seen=0;
window.ffWait=async()=>{for(let i=0;i<50&&out[out.length-1]!=='END';i++)await W(500);const x=out.slice(seen);seen=out.length;return x};
const n=s=>+(s||'').replace(/\D/g,''),T=()=>document.body.innerText,date=()=>{const u=new URL(location.href).searchParams;return u.get('ddate')+(u.get('rdate')?' to '+u.get('rdate'):'')};
const cards=()=>[...document.querySelectorAll('.J_FlightItem')].map(e=>{const L=e.innerText.split('\n').map(x=>x.trim()).filter(Boolean),i=L.findIndex(x=>/^\d\d:\d\d$/.test(x)),c=L.filter(x=>/^[A-Z]{3}( T?\d)?$/.test(x)),b=(e.innerText.match(/Checked baggage\s*((?:\d+ x )?\d+)\s*kg/i)||[])[1]||'',p=n(L.find(x=>/^RM/.test(x)));
return{p,ok:inside(L[i]||''),bag:kg&&+b.split(' ').pop()>=kg,s:[p,(/^Operated/.test(L[i-1])?L[i-2]+' ('+L[i-1]+')':L[i-1]||'').replace(/ \(?Malaysia\)?$/,''),L[i],c[0]+'-'+c[c.length-1],L.find(x=>/^(Direct|\d+ stops?)/i.test(x))||L.find(x=>/\d[hm] in /.test(x))||'',b?b+'kg':'',/self.transfer/i.test(e.innerText)?'SELF-TRANSFER':'',L.filter(x=>/student|youth|senior|group|region|discounted fare/i.test(x)).join(' ')].filter(Boolean).join(' ')}}).filter((x,i,a)=>x.p&&x.ok&&a.findIndex(y=>y.s===x.s)===i).sort((a,b)=>a.p-b.p);
const settle=async()=>{let p='',k=0;for(let i=0;i<60&&k<3;i++){const c=cards(),s=date()+(c[0]||{}).s+(T().match(/\d+ flights found/)||[''])[0];k=(c.length||hours&&document.querySelector('.J_FlightItem'))&&s===p&&!/Loading the best/.test(T())?k+1:0;p=s;await W(500)}return k>2};
try{await settle();const b=[...document.querySelectorAll('[data-testid^=sort_type_item]')].find(e=>/Cheapest/.test(e.innerText));if(b)b.click();await W(800);const ok=await settle(),all=n((T().match(/(\d+) flights found/)||[])[1]);
let c=cards();for(let k=0,y=0;(kg||hours)&&k<60&&document.querySelectorAll('.J_FlightItem').length<all&&c.filter(x=>!kg||x.bag).length<3;k++){scrollTo(0,y+=700);await W(250);c=cards()}scrollTo(0,0);
put([new Date().toTimeString().slice(0,5),date(),ok?'finished':'NOT FINISHED','MYR '+((c[0]||{}).p||'?'),...c.slice(0,3).map(x=>x.s),kg?'LOWEST WITH CHECKED LUGGAGE IN THE LEFT COLUMN: '+((T().match(/Checked baggage\s+(?:from )?RM\s?([\d,]+)/i)||[])[1]||'not shown'):'',kg?'LUGGAGE INCLUDED'+(/ to /.test(date())?' ON THE WAY OUT: ':': ')+(c.filter(x=>x.bag).slice(0,3).map(x=>x.s).join(', ')||'none in first '+c.length+' of '+all):''].filter(Boolean).join(' | '));
}catch(e){put('STOPPED BY AN ERROR: '+e.message)}put('END')};
sessionStorage.ff=ff.toString();

// ==== Traveloka ====
window.ff=async(days=1,kg=0,hours='')=>{const inside=x=>!hours||x.replace(':','')>=hours.slice(0,4)&&x.replace(':','')<=hours.slice(5);const W=ms=>new Promise(r=>setTimeout(r,ms)),out=window.ffOut=[],put=s=>{out.push(s);sessionStorage.ffOut=JSON.stringify(out)};let seen=0;
window.ffWait=async()=>{for(let i=0;i<50&&out[out.length-1]!=='END';i++)await W(500);const x=out.slice(seen);seen=out.length;return x};
const L=()=>document.body.innerText.replace(/[\u00a0\u202f]/g,' ').split('\n').map(x=>x.trim()).filter(Boolean),n=s=>+s.replace(/\D/g,''),hit=t=>{const e=[...document.querySelectorAll('*')].find(e=>!e.children.length&&e.textContent.trim()===t);if(e)e.click()},never=/AirAsia|Scoot|Viet ?jet|Cebu|Jetstar|ZIPAIR|Peach|Spring|(HK|Hong Kong) Express/i;
const strip=()=>[...document.querySelectorAll('button')].filter(b=>/^(\w{3}, \d+ \w{3}|\d+( \w{3})? - \d+ \w{3})/.test(b.innerText.trim()));
const take=()=>{const l=L(),all={};l.forEach((x,i)=>{if(x!=='Choose')return;let a=i-1;while(a>0&&!/^(Choose|Searching|RM\s.*\u2022.*)/.test(l[a-1])&&i-a<22)a--;const s=l.slice(a,i),t=s.filter(y=>/^\d\d:\d\d$/.test(y)),j=s.indexOf(t[0]),p=n(s.find(y=>/^RM\s[\d,]+$/.test(y))||'0'),top=s.slice(0,j),kgs=top.map((y,k)=>/^(\d+ x )?\d+ kg$/.test(y)?k:0).filter(Boolean),b=[...new Set(kgs.map(k=>top[k]))].join(' + '),c=s.filter(y=>/^[A-Z]{3}$/.test(y));if(!p||j<1||!inside(t[0]))return;
const name=k=>/operated/i.test(top[k])?top[k-1]+' '+top[k]:top[k],f=[(kgs.length?kgs.map(k=>name(k-1)):[name(top.findLastIndex(y=>!/^\+/.test(y)))]).join(' + '),t[0]+'-'+t[1]+(s.find(y=>/^\+\dd$/.test(y))||''),c[0]+'-'+c[1],s.find(y=>/^(direct|\d+ transit)/.test(y))||'',/self.transfer/i.test(s.slice(j).join())?'SELF-TRANSFER':'',b].filter(Boolean).join(' ');
if(!all[f]||all[f].p>p)all[f]={p,bag:kgs.length>0&&kgs.every(k=>+top[k].match(/(\d+) kg$/)[1]>=kg),s:p+' '+f}});return Object.values(all).sort((a,b)=>a.p-b.p)};
const settle=async()=>{let p='',k=0;for(let i=0;i<70&&k<4;i++){const l=L(),s=l.filter(x=>/^RM\s[\d,]+$/.test(x)).slice(0,20).join();k=l.includes('Choose')&&s===p&&!l.some(x=>/^Searching for flights/.test(x))?k+1:0;p=s;await W(500)}return k>3};
// Traveloka brings back filters of an earlier search when the day changes. Keep only the ones of this search.
const set=()=>(location.search.match(/&f\w+=\w+/g)||[]).sort().join(''),want=(kg?'&fbg=baggage&ffc=baggage':'')+(/&fnt=0/.test(location.search)?'&fnt=0':'');
const tune=async()=>{if(set()===want)return 1;hit('Remove all');await W(900);for(const [x,id] of [[kg,'checked-baggage'],[/fnt/.test(want),'direct']]){const b=document.querySelector('[data-testid=filter-recommended-'+id+']');if(x&&b){b.click();await W(900)}}return set()===want};
try{for(let d=0;d<days;d++){hit('OK, Got it');let ok=await settle();ok=await tune()&&ok;hit('Lowest price');ok=await settle()&&ok;const good=r=>r.filter(x=>!kg||x.bag&&!never.test(x.s));
const box=document.getElementById('page-scroll-container')||document.documentElement;let r=take();for(let i=0,last=-1,same=0;(kg||hours)&&i<40&&same<4&&good(r).length<3;i++){box.scrollTop=box.scrollHeight;await W(600);r=take();const size=box.scrollHeight;same=size===last?same+1:0;last=size}box.scrollTop=0;
put([new Date().toTimeString().slice(0,5),document.title.replace(/^.*?, (.*?)(, .*, |$)/,'$1 ').trim(),ok?'finished':'NOT FINISHED','MYR '+((good(r)[0]||{}).p||'?'),...good(r).slice(0,3).map(x=>x.s),kg?'BUNDLE: '+((r.find(x=>x.bag&&never.test(x.s))||{}).s||'none'):'',kg&&/two/.test(location.pathname)?'THE WAY BACK CAN BE A BUNDLE':''].filter(Boolean).join(' | '));
if(d<days-1&&kg&&/two/.test(location.pathname)){put('STOPPED: the next-day button forgets the luggage on the way back. Open the link of each date pair');break}
if(d<days-1){const b=strip(),k=b.findIndex(x=>x.disabled),was=document.title;if(k<0||!b[k+1]){put('NO BUTTON FOR THE NEXT DAY: open the link of that day in a new tab');break}b[k+1].click();for(let j=0;j<60&&document.title===was;j++)await W(250);await W(700)}}}catch(e){put('STOPPED BY AN ERROR: '+e.message)}put('END')};
sessionStorage.ff=ff.toString();
