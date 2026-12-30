(function(){
  var d=document,w=window,CFG=w.FFN_CONFIG||{};
  d.documentElement.classList.add('js');
  var RM=w.matchMedia&&w.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var SB=(RM||d.documentElement.classList.contains('static-page'))?'auto':'smooth';
  function replay(el,cls){if(!el||RM)return;cls=cls||'view-in';el.classList.remove(cls);void el.offsetWidth;el.classList.add(cls)}
  var $=function(id){return d.getElementById(id)};
  var yr=$('yr');if(yr)yr.textContent=new Date().getFullYear();

  /* ---------- phone: hidden until PHONE is set in site-config.js ---------- */
  var phone=(CFG.PHONE||'').trim();
  if(phone){
    var dg=phone.replace(/\D/g,'');var tel='tel:'+(dg.length===10?'+1'+dg:'+'+dg);
    d.querySelectorAll('[data-call]').forEach(function(a){
      a.setAttribute('href',tel);a.classList.remove('hidden');
      var t=a.querySelector('[data-phone-text]');if(t)t.textContent=phone;
      a.addEventListener('click',function(){track('Call click',{page:location.pathname})});
    });
  }


  /* ---------- mobile menu: plain open and close, no animation ---------- */
  var mb=d.querySelector('.menu-btn'),root=d.documentElement;
  if(mb){
    function setMenu(open){root.classList.toggle('menu-open',open);mb.setAttribute('aria-expanded',open?'true':'false')}
    mb.addEventListener('click',function(){setMenu(!root.classList.contains('menu-open'))});
    d.addEventListener('keydown',function(e){if(e.key==='Escape'&&root.classList.contains('menu-open')){setMenu(false);mb.focus()}});
    d.querySelectorAll('#mainNav a').forEach(function(a){a.addEventListener('click',function(){setMenu(false)})});
    d.addEventListener('click',function(e){if(root.classList.contains('menu-open')&&!e.target.closest('.site-head'))setMenu(false)});
    w.addEventListener('resize',function(){if(w.innerWidth>960&&root.classList.contains('menu-open'))setMenu(false)});
  }
  /* old one-page links (/#about, /#faq) now have their own pages */
  if(location.pathname==='/'||location.pathname==='/index.html'){
    var old={'#about':'/about','#faq':'/faq'}[location.hash];if(old)location.replace(old);
  }

  /* ---------- analytics helper (Vercel Web Analytics custom events) ---------- */
  function track(name,data){try{if(w.va)w.va('event',{name:name,data:data||{}})}catch(e){}}

  /* ---------- header + reveal motion ---------- */
  /* Header state from a top sentinel (no per-frame scroll work). */
  var head=d.querySelector('.site-head');
  if(head&&'IntersectionObserver' in w){
    var sen=d.createElement('div');sen.setAttribute('aria-hidden','true');
    sen.style.cssText='position:absolute;top:0;left:0;width:1px;height:8px;pointer-events:none';
    d.body.insertBefore(sen,d.body.firstChild);
    new IntersectionObserver(function(es){head.classList.toggle('scrolled',!es[0].isIntersecting)}).observe(sen);
  }
  /* Reveal once, starting just before an element enters the viewport, so it has
     finished by the time it is read. Elements entering together stagger 0.05s (max 4). */
  d.querySelectorAll('.stagger').forEach(function(g){[].forEach.call(g.children,function(c,i){c.style.setProperty('--i',Math.min(i,3))})});
  var rv=[].slice.call(d.querySelectorAll('.reveal,.stagger'));
  function settle(t){setTimeout(function(){t.classList.add('settled');t.style.removeProperty('--d')},1000)}
  if(RM||!('IntersectionObserver' in w)){rv.forEach(function(el){el.classList.add('in','settled')})}
  else{
    var io=new IntersectionObserver(function(es){var n=0;
      es.forEach(function(e){
        var el=e.target;
        if(!e.isIntersecting&&e.boundingClientRect.top>0)return;
        if(el.classList.contains('reveal')&&e.isIntersecting&&e.boundingClientRect.top>0){el.style.setProperty('--d',(Math.min(n,3)*0.05).toFixed(2)+'s');n++}
        el.classList.add('in');io.unobserve(el);settle(el);
      });
    },{threshold:0,rootMargin:'0px 0px 15% 0px'});
    rv.forEach(function(el){io.observe(el)});
  }
  /* About section has no reveal (always visible); its photos load eagerly with async decode. */

  /* ---------- sticky mobile bar: appears after the first screen, hides over the form ---------- */
  var bar=d.querySelector('.mbar'),formEl=$('leadForm'),formVisible=false,pastTop=false;
  if(bar){
    function upd(){bar.classList.toggle('show',pastTop&&!formVisible)}
    if('IntersectionObserver' in w){
      if(formEl){new IntersectionObserver(function(es){formVisible=es[0].isIntersecting;upd()}).observe(formEl)}
      var s2=d.createElement('div');s2.setAttribute('aria-hidden','true');
      s2.style.cssText='position:absolute;top:420px;left:0;width:1px;height:1px;pointer-events:none';
      d.body.insertBefore(s2,d.body.firstChild);
      new IntersectionObserver(function(es){pastTop=!es[0].isIntersecting&&es[0].boundingClientRect.top<0;upd()}).observe(s2);
    }else{pastTop=true;upd()}
  }

  /* ---------- attribution: first touch + current touch ---------- */
  var KEYS=['utm_source','utm_medium','utm_campaign','utm_content','utm_term','gclid','fbclid'];
  var qs=new URLSearchParams(location.search),now={};
  KEYS.forEach(function(k){var v=qs.get(k);if(v)now[k]=v.slice(0,120)});
  var ref=d.referrer&&d.referrer.indexOf(location.host)===-1?d.referrer.slice(0,300):'';
  var first=null;try{first=JSON.parse(localStorage.getItem('ffn_ft')||'null')}catch(e){}
  if(!first){first={landing:location.pathname+location.search,referrer:ref||'(direct)',at:new Date().toISOString(),utm:now};
    try{localStorage.setItem('ffn_ft',JSON.stringify(first))}catch(e){}}
  var lastUtm=now;
  if(Object.keys(now).length){try{localStorage.setItem('ffn_lt',JSON.stringify({utm:now,landing:location.pathname+location.search,referrer:ref,at:new Date().toISOString()}))}catch(e){}}
  var lt=null;try{lt=JSON.parse(localStorage.getItem('ffn_lt')||'null')}catch(e){}

  /* ---------- estimator (general estimates only, never a quote) ---------- */
  var money=function(n){return '$'+Math.round(n).toLocaleString('en-US')};
  var num=function(id){var el=$(id);if(!el)return 0;var v=parseFloat(String(el.value).replace(/[^\d.]/g,''));return isNaN(v)?0:v};
  var estimate=null;
  d.querySelectorAll('.est-tabs button').forEach(function(b){b.addEventListener('click',function(){
    d.querySelectorAll('.est-tabs button').forEach(function(x){x.classList.toggle('on',x===b);x.setAttribute('aria-selected',x===b)});
    d.querySelectorAll('.est-panel').forEach(function(p){var on=p.id===b.getAttribute('data-panel');p.classList.toggle('on',on);if(on)replay(p)});
    placeInd();calc();
  })});
  /* sliding tab indicator */
  var tabsEl=d.querySelector('.est-tabs'),ind=tabsEl&&tabsEl.querySelector('.tab-ind');
  function placeInd(){
    if(!ind)return;var b=tabsEl.querySelector('button.on');if(!b)return;
    var row=getComputedStyle(tabsEl).flexDirection==='row',x=b.offsetLeft,y=b.offsetTop,bw=b.offsetWidth,bh=b.offsetHeight;
    ind.style.transform=row?'translate('+x+'px,'+(y+bh-2)+'px) scale('+(bw/100)+',0.02)':'translate('+x+'px,'+y+'px) scale(0.02,'+(bh/100)+')';
  }
  if(ind){placeInd();requestAnimationFrame(function(){requestAnimationFrame(function(){ind.classList.add('ready')})});
    w.addEventListener('resize',placeInd);if(d.fonts&&d.fonts.ready)d.fonts.ready.then(placeInd);w.addEventListener('load',placeInd)}
  function round(n,step){return Math.max(0,Math.ceil(n/step)*step)}
  function calc(){
    var active=d.querySelector('.est-panel.on');if(!active)return;
    var id=active.id,out,txt,prod;
    if(id==='est-life'){
      var need=num('e_income')*num('e_years')+num('e_debt')+num('e_kids')*num('e_edu')+num('e_final')-num('e_have')-num('e_savings');
      out=round(need,5000);prod='Indexed Universal Life';
      $('r_life').textContent=money(out);
      txt='Life insurance need estimate: '+money(out)+' (income '+money(num('e_income'))+' x '+num('e_years')+' yrs, debts '+money(num('e_debt'))+', '+num('e_kids')+' kids x '+money(num('e_edu'))+', final '+money(num('e_final'))+', minus coverage '+money(num('e_have'))+' and savings '+money(num('e_savings'))+')';
    } else if(id==='est-fe'){
      var t=(d.querySelector('input[name=fe_type]:checked')||{}).value||'burial';
      var base=t==='burial'?8300:6280;
      var extra=num('f_bills')+(t==='burial'?num('f_plot'):0);
      var low=round(base+extra,1000),high=round((base+extra)*1.25,1000);
      out=low;prod='Final Expense';
      $('r_fe').textContent=money(low)+' to '+money(high);
      txt='Final expense estimate: '+money(low)+' to '+money(high)+' ('+t+', other costs '+money(extra)+')';
    } else {
      var gap=Math.max(0,num('a_want')-num('a_ss')-num('a_pension'));
      var total=gap*12*num('a_years');
      out=total;prod='Annuities';
      $('r_gap').textContent=money(gap)+' / month';
      $('r_gap_total').textContent=money(total);
      txt='Retirement income gap estimate: '+money(gap)+'/month, about '+money(total)+' over '+num('a_years')+' years before growth';
    }
    estimate={product:prod,summary:txt};
  }
  d.querySelectorAll('.est-panel input').forEach(function(i){i.addEventListener('input',calc);i.addEventListener('change',calc)});
  d.querySelectorAll('.money-in input').forEach(function(i){var f=function(){var v=parseFloat(String(i.value).replace(/[^\d.]/g,''));if(!isNaN(v))i.value=Math.round(v).toLocaleString('en-US')};f();i.addEventListener('blur',f)});
  calc();
  var estUsed=false;
  d.querySelectorAll('.est-panel input').forEach(function(i){i.addEventListener('change',function(){if(!estUsed){estUsed=true;track('Estimator used',{page:location.pathname})}})});
  d.querySelectorAll('[data-est-cta]').forEach(function(b){b.addEventListener('click',function(e){
    calc();if(!estimate)return;
    try{sessionStorage.setItem('ffn_est',JSON.stringify(estimate))}catch(x){}
    track('Estimator to quote',{product:estimate.product});
    if(formEl){e.preventDefault();selectGoal(estimate.product);$('quote').scrollIntoView({behavior:SB});}
  })});

  /* ---------- lead delivery ----------
     When FFN_CONFIG.FORM_KEY (FormSubmit's random alias, never the email itself) is set,
     the visitor's browser posts the lead straight to FormSubmit. While it is empty,
     the form keeps using the /api/lead serverless function. */
  var LEAD_STATES={'North Carolina':'NC','Maryland':'MD','Texas':'TX'};
  var LEAD_SHORT={'Indexed Universal Life':'IUL','Final Expense':'Final Expense','Annuities':'Annuity','Not sure yet':'Undecided'};
  function leadUtm(u){if(!u||typeof u!=='object')return '';
    return ['utm_source','utm_medium','utm_campaign','utm_content','utm_term','gclid','fbclid'].filter(function(k){return u[k]})
      .map(function(k){return k.replace('utm_','')+'='+String(u[k]).slice(0,120)}).join(', ');}
  function leadPayload(b){
    var ft=b.firstTouch||{},lt2=b.lastTouch||{},cu=b.currentUtm||{};
    var src=cu.utm_source||(lt2.utm&&lt2.utm.utm_source)||(ft.utm&&ft.utm.utm_source)||
      (ft.referrer&&ft.referrer!=='(direct)'?((String(ft.referrer).match(/^https?:\/\/([^/]+)/)||[])[1]||''):'')||'direct';
    var sig=[];if(b.estimate)sig.push('used calculator');if(b.notes)sig.push('left notes');if(/^any/i.test(b.bestTime))sig.push('call any time');
    var pri=sig.length>=2?'HOT':sig.length===1?'WARM':'NEW';
    var tag=pri+' | '+(LEAD_SHORT[b.interest]||b.interest||'Undecided')+' | '+LEAD_STATES[b.state]+' | '+((b.bestTime||'').split(' ')[0]||'Any');
    var when=new Date().toLocaleString('en-US',{timeZone:'America/New_York',dateStyle:'medium',timeStyle:'short'})+' ET';
    return {_subject:'New lead ['+tag+'] '+b.name+', source: '+src,_template:'table',_captcha:'false',
      'Lead tag':tag+(sig.length?' ('+sig.join(', ')+')':''),'Name':b.name,'Phone':b.phone,email:b.email,'State':b.state,
      'Interested in':b.interest||'Not given','Best time to call':b.bestTime,'Notes':b.notes||'(none)',
      'Calculator result':b.estimate||'(did not use calculator)','Source':src,
      'Campaign (this visit)':leadUtm(cu)||'(none)','Campaign (last tagged visit)':leadUtm(lt2.utm)||'(none)',
      'Campaign (first visit)':leadUtm(ft.utm)||'(none)','First landing page':ft.landing||'(unknown)',
      'Referrer (first visit)':ft.referrer||'(direct)','First visit':ft.at||'(unknown)','Submitted from page':b.page,
      'Submitted at':when,'Visitor timezone':b.tz,'Contact consent':'YES, checked box: '+b.consentText};
  }
  function sendLead(b){
    var key=((w.FFN_CONFIG||{}).FORM_KEY||'').trim();
    if(!key){
      return fetch('/api/lead',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)})
        .then(function(r){return r.json().catch(function(){return {}}).then(function(j){return {ok:r.ok&&!!j.ok}})});
    }
    if(b.company)return Promise.resolve({ok:true}); // honeypot: quietly drop bots
    if(!LEAD_STATES[b.state])return Promise.resolve({ok:false});
    return fetch('https://formsubmit.co/ajax/'+encodeURIComponent(key),{method:'POST',
      headers:{'Content-Type':'application/json',Accept:'application/json'},body:JSON.stringify(leadPayload(b))})
      .then(function(r){return r.json().catch(function(){return {}}).then(function(j){return {ok:r.ok&&String(j.success)==='true'}})});
  }

  /* ---------- quote funnel ---------- */
  if(!formEl)return;
  var goal='',started=false;
  function selectGoal(v){goal=v;d.querySelectorAll('#goal button').forEach(function(x){x.classList.toggle('on',x.getAttribute('data-v')===v)})}
  d.querySelectorAll('#goal button').forEach(function(b){b.addEventListener('click',function(){selectGoal(b.getAttribute('data-v'));$('err1').textContent='';start()})});
  var preP=qs.get('product')||formEl.getAttribute('data-product');
  if(preP){d.querySelectorAll('#goal button').forEach(function(b){if(b.getAttribute('data-v').toLowerCase()===preP.toLowerCase())selectGoal(b.getAttribute('data-v'))})}
  try{var se=JSON.parse(sessionStorage.getItem('ffn_est')||'null');if(se){estimate=se;if(!goal)selectGoal(se.product)}}catch(x){}
  var preS=formEl.getAttribute('data-state');if(preS)$('state').value=preS;
  function start(){if(!started){started=true;track('Quote started',{page:location.pathname})}}
  formEl.addEventListener('focusin',start);
  function show(n){[1,2,3].forEach(function(i){$('step'+i).classList.toggle('hidden',i!==n)});
    replay($('step'+n));$('bar').style.transform='scaleX('+(n/3)+')';$('stepnote').textContent='Step '+n+' of 3';
    var f=$('step'+n).querySelector('input,select,button');if(f&&n>1)f.focus({preventScroll:true});}
  $('next1').addEventListener('click',function(){
    if(!goal){$('err1').textContent='Please choose what you are interested in.';return}
    if(!$('state').value){$('err1').textContent='Please select your state.';return}
    $('err1').textContent='';show(2);});
  $('next2').addEventListener('click',function(){
    if(!$('time').value){$('err2').textContent='Please choose the best time to call.';return}
    $('err2').textContent='';show(3);});
  d.querySelectorAll('[data-back]').forEach(function(b){b.addEventListener('click',function(){show(+b.getAttribute('data-back'))})});
  formEl.addEventListener('submit',function(e){
    e.preventDefault();var err=$('err3');
    var name=$('name').value.trim(),ph=$('phone').value.trim(),email=$('email').value.trim();
    if(name.length<2){err.textContent='Please enter your full name.';return}
    if(ph.replace(/\D/g,'').length<10){err.textContent='Please enter a phone number with area code.';return}
    if(!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email)){err.textContent='Please enter a valid email address.';return}
    if(!$('consent').checked){err.textContent='Please check the consent box so Yemi can contact you.';return}
    err.textContent='';var btn=$('submitBtn');btn.disabled=true;btn.textContent='Sending...';
    var data={interest:goal,state:$('state').value,bestTime:$('time').value,notes:$('notes').value.trim(),
      name:name,phone:ph,email:email,consent:true,consentText:formEl.querySelector('.consent span').textContent,
      company:$('company').value,page:location.pathname+location.search,
      firstTouch:first,lastTouch:lt,currentUtm:lastUtm,estimate:estimate?estimate.summary:'',
      tz:(Intl.DateTimeFormat().resolvedOptions().timeZone||'')};
    sendLead(data)
    .then(function(res){
      if(!res.ok)throw new Error('failed');
      [1,2,3].forEach(function(i){$('step'+i).classList.add('hidden')});
      $('stepnote').textContent='Sent';$('bar').style.transform='scaleX(1)';$('done').classList.remove('hidden');replay($('done'));
      $('doneName').textContent=name.split(/\s+/)[0];
      var bt=data.bestTime.split(' ')[0].toLowerCase();
      $('doneTime').textContent=bt==='any'?'at the first available time':'in the '+bt;
      var s=$('summary');s.innerHTML='';
      [['Interest',data.interest],['State',data.state],['Best time',data.bestTime],['Phone',ph],['Email',email]].forEach(function(p){var li=d.createElement('li');li.textContent=p[0]+': '+p[1];s.appendChild(li)});
      try{sessionStorage.removeItem('ffn_est')}catch(x){}
      track('Lead submitted',{product:data.interest,state:data.state,source:(lastUtm.utm_source||(first.utm&&first.utm.utm_source)||'direct')});
      $('done').scrollIntoView({behavior:SB,block:'center'});
    }).catch(function(){
      btn.disabled=false;btn.textContent='Request my quote';
      err.textContent='Sorry, your request did not go through. Please try again in a minute.';
    });
  });
})();
