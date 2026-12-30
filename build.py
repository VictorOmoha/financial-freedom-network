#!/usr/bin/env python3
"""Build the Financial Freedom Network site into ./public.
Edit SITE_URL when her domain is connected; edit PHONE in site-config.js.
Run:  python3 build.py   then deploy the folder (public/ + api/ + vercel.json)."""
import json, os, re, html, shutil

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, 'public')
SITE_URL = os.environ.get('SITE_URL', 'https://financial-freedom-network.vercel.app').rstrip('/')
BIZ = 'Financial Freedom Network'
AGENT = 'Yemi Fasheun'
cfg = open(os.path.join(ROOT, 'site-config.js')).read()
PHONE = re.search(r'PHONE:\s*"([^"]*)"', cfg).group(1).strip()
_d = re.sub(r'\D', '', PHONE)
TEL = ('+1' + _d if len(_d) == 10 else '+' + _d) if _d else ''
STATES = [('north-carolina', 'North Carolina', 'NC'), ('maryland', 'Maryland', 'MD'), ('texas', 'Texas', 'TX')]
e = html.escape

# ------------------------------------------------------------------ shared pieces
NAV = [('home', '/', 'Home'), ('coverage', '/coverage', 'Coverage'), ('about', '/about', 'About'),
       ('estimate', '/estimate', 'Calculator'), ('faq', '/faq', 'FAQ')]

def nav_html(current):
    # current: nav key of this page; 'coverage-section' marks Coverage on product and state pages
    out = []
    for key, href, label in NAV:
        cur = ''
        if key == current:
            cur = ' aria-current="page"'
        elif current == 'coverage-section' and key == 'coverage':
            cur = ' aria-current="true"'
        out.append(f'<a href="{href}"{cur}>{label}</a>')
    return ''.join(out)

def head(title, desc, path, og='og-default.jpg', extra_ld=None, noindex=False, current=''):
    ld = [{
        '@context': 'https://schema.org', '@type': 'InsuranceAgency', 'name': BIZ,
        'url': SITE_URL + '/', 'image': SITE_URL + '/images/yemi-hero.jpg',
        'description': 'Life insurance, final expense coverage and annuities for families in North Carolina, Maryland and Texas.',
        'areaServed': [{'@type': 'State', 'name': s[1]} for s in STATES],
        'employee': {'@type': 'Person', 'name': AGENT, 'jobTitle': 'Licensed insurance agent'},
        'knowsAbout': ['Indexed Universal Life insurance', 'Final expense insurance', 'Annuities'],
    }]
    if PHONE:
        ld[0]['telephone'] = TEL
    if extra_ld:
        ld += extra_ld
    canon = SITE_URL + path
    return f'''<!doctype html>
<html lang="en" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canon}">
{'<meta name="robots" content="noindex">' if noindex else ''}
<meta property="og:type" content="website">
<meta property="og:site_name" content="{BIZ}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{SITE_URL}/images/og/{og}">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0f1b2d">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preload" href="/fonts/fraunces-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fonts/inter-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/styles.css">
<script>var h=document.documentElement;h.classList.remove('no-js');h.classList.add('js')</script>
<script type="application/ld+json">{json.dumps(ld if len(ld) > 1 else ld[0])}</script>
</head>
<body>
<header class="site-head">
  <div class="shell head-row">
    <a class="wordmark" href="/">Financial Freedom<span>Network</span></a>
    <nav class="nav" id="mainNav" aria-label="Main">{nav_html(current)}</nav>
    <a class="head-call hidden" data-call href="#">Call <span data-phone-text></span></a>
    <a class="head-cta" href="#quote">Get my quote</a>
    <button class="menu-btn" type="button" aria-controls="mainNav" aria-expanded="false"><span class="menu-open-label">Menu</span><span class="menu-close-label">Close</span></button>
  </div>
</header>
<main>
'''

def foot():
    prods = ''.join(f'<a href="/{s}">{n}</a>' for s, n in PRODUCTS_NAV)
    sts = ''.join(f'<a href="/{s}">{n}</a>' for s, n, _ in STATES)
    return f'''</main>
<footer class="site-foot">
  <div class="shell foot-grid">
    <div><a class="wordmark light" href="/">Financial Freedom<span>Network</span></a>
      <p>{AGENT}<br>Licensed in North Carolina, Maryland and Texas</p>
      <p><a class="hidden" data-call href="#" style="color:#fff;text-decoration:none"><span data-phone-text></span></a></p></div>
    <div class="foot-links"><strong>Pages</strong><a href="/">Home</a><a href="/coverage">Coverage</a><a href="/about">About Yemi</a><a href="/estimate">Coverage calculator</a><a href="/faq">FAQ</a><a href="/quote">Request a quote</a></div>
    <div class="foot-links"><strong>Coverage</strong>{prods}</div>
    <div class="foot-links"><strong>States</strong>{sts}<a href="/privacy">Privacy policy</a></div>
  </div>
  <div class="shell disclaimer">
    <p>This site is for general information only and does not guarantee coverage. Policy availability, eligibility, features and pricing vary by insurance company and by state. Calculator results are general estimates, not quotes. Indexed Universal Life cash values are subject to policy terms, fees and caps. Annuity guarantees are backed by the issuing insurer. Nothing on this site is tax or legal advice.</p>
    <p>&copy; <span id="yr">2026</span> {BIZ}. Website by Omoha Solutions.</p>
  </div>
</footer>
<div class="mbar" aria-label="Quick actions">
  <a class="btn ghost hidden" data-call href="#">Call now</a>
  <a class="btn" href="#quote">Get my quote</a>
</div>
<script src="/site-config.js"></script>
<script src="/app.js" defer></script>
<script defer src="/_vercel/insights/script.js"></script>
<script>window.va=window.va||function(){{(window.vaq=window.vaq||[]).push(arguments)}};</script>
</body>
</html>
'''

CONSENT = (f'I agree that {AGENT} of {BIZ} may contact me by phone call, text message and email at the number and '
           'address above about insurance and annuity options, including by automated means. Consent is not a '
           'condition of purchase. Message and data rates may apply. I can opt out at any time by replying STOP '
           'or asking not to be contacted.')

def quote_section(title='Tell me what you are looking for.', intro='Three short steps, about two minutes. Your details come straight to me and nowhere else.', product='', state=''):
    dp = f' data-product="{e(product)}"' if product else ''
    ds = f' data-state="{e(state)}"' if state else ''
    return f'''
  <section id="quote" class="quote">
    <div class="shell quote-grid">
      <div class="quote-intro reveal">
        <span class="kicker light">Free quote</span>
        <h2>{e(title)}</h2>
        <p>{e(intro)}</p>
        <ul class="ticks"><li>No cost and no obligation</li><li>A call at the time you choose</li><li>Serving North Carolina, Maryland and Texas</li></ul>
        <p class="fine">Read the <a href="/privacy">privacy policy</a>.</p>
      </div>
      <form id="leadForm" class="form reveal" novalidate{dp}{ds}>
        <div class="form-top"><span id="stepnote">Step 1 of 3</span><div class="progress"><i id="bar"></i></div></div>
        <div class="hp" aria-hidden="true"><label for="company">Company</label><input id="company" name="company" tabindex="-1" autocomplete="off"></div>
        <div id="step1" class="step">
          <fieldset><legend>What are you interested in?</legend>
            <div class="choice" id="goal">
              <button type="button" data-v="Indexed Universal Life">Indexed Universal Life</button>
              <button type="button" data-v="Final Expense">Final Expense</button>
              <button type="button" data-v="Annuities">Annuities</button>
              <button type="button" data-v="Not sure yet">Not sure yet</button>
            </div></fieldset>
          <label for="state">Your state</label>
          <select id="state"><option value="">Select your state</option><option>North Carolina</option><option>Maryland</option><option>Texas</option></select>
          <p class="hint">I am licensed in these three states.</p>
          <p class="err" id="err1" role="alert"></p>
          <div class="row"><button class="btn" type="button" id="next1">Continue</button></div>
        </div>
        <div id="step2" class="step hidden">
          <label for="time">Best time to call</label>
          <select id="time"><option value="">Choose a time</option><option>Morning (9am to 12pm)</option><option>Afternoon (12pm to 5pm)</option><option>Evening (5pm to 8pm)</option><option>Any time</option></select>
          <label for="notes">Anything I should know?<span class="opt">Optional</span></label>
          <textarea id="notes" rows="3" maxlength="600" placeholder="For example: I want to cover my mortgage, or I retire in five years."></textarea>
          <p class="err" id="err2" role="alert"></p>
          <div class="row"><button class="btn ghost" type="button" data-back="1">Back</button><button class="btn" type="button" id="next2">Continue</button></div>
        </div>
        <div id="step3" class="step hidden">
          <label for="name">Full name</label><input id="name" autocomplete="name" maxlength="100">
          <label for="phone">Phone</label><input id="phone" type="tel" autocomplete="tel" maxlength="20" placeholder="(555) 555-5555">
          <label for="email">Email</label><input id="email" type="email" autocomplete="email" maxlength="120" placeholder="you@example.com">
          <label class="consent"><input type="checkbox" id="consent"> <span>{e(CONSENT)}</span></label>
          <p class="err" id="err3" role="alert"></p>
          <div class="row"><button class="btn ghost" type="button" data-back="2">Back</button><button class="btn brass" type="submit" id="submitBtn">Request my quote</button></div>
        </div>
        <div id="done" class="hidden done" aria-live="polite">
          <span class="kicker">Request received</span>
          <h3>Thank you, <span id="doneName"></span>.</h3>
          <p>Here is what happens next:</p>
          <ol><li>Yemi has your request now.</li><li>She will call you <span id="doneTime"></span>, usually within one business day.</li><li>You get plain options to compare. Nothing is decided on the first call.</li></ol>
          <ul id="summary"></ul>
        </div>
      </form>
    </div>
  </section>
'''

def estimator(default='est-life', compact=False):
    tabs = [('est-life', 'Life insurance need'), ('est-fe', 'Final expense cost'), ('est-ann', 'Retirement income gap')]
    tb = ''.join(f'<button type="button" role="tab" data-panel="{i}" aria-selected="{str(i==default).lower()}" class="{"on" if i==default else ""}">{n}</button>' for i, n in tabs)
    on = lambda i: ' on' if i == default else ''
    return f'''
  <section id="estimate" class="shell section est-section">
    <div class="estimator reveal card-hover">
      <div class="est-intro">
        <span class="kicker">Coverage calculator</span>
        <h2>How much coverage do you actually need?</h2>
        <p style="margin-top:18px">Run your own numbers in under a minute. You get a general estimate right away, and you can ask for a personal quote when you are ready.</p>
        <div class="est-tabs" role="tablist">{tb}<span class="tab-ind" aria-hidden="true"></span></div>
      </div>
      <div class="est-body">
        <div class="est-panel{on('est-life')}" id="est-life" role="tabpanel">
          <div class="est-grid">
            <div><label for="e_income">Yearly income to replace</label><div class="money-in"><input id="e_income" inputmode="numeric" value="60000"></div></div>
            <div><label for="e_years">Years your family would need it</label><input id="e_years" inputmode="numeric" value="10"></div>
            <div><label for="e_debt">Mortgage and other debts</label><div class="money-in"><input id="e_debt" inputmode="numeric" value="150000"></div></div>
            <div><label for="e_final">Final expenses</label><div class="money-in"><input id="e_final" inputmode="numeric" value="10000"></div></div>
            <div><label for="e_kids">Children to put through school</label><input id="e_kids" inputmode="numeric" value="2"></div>
            <div><label for="e_edu">School cost per child</label><div class="money-in"><input id="e_edu" inputmode="numeric" value="40000"></div></div>
            <div><label for="e_have">Life insurance you already have</label><div class="money-in"><input id="e_have" inputmode="numeric" value="0"></div></div>
            <div><label for="e_savings">Savings your family could use</label><div class="money-in"><input id="e_savings" inputmode="numeric" value="20000"></div></div>
          </div>
          <div class="est-result"><div class="label">Estimated coverage need</div><div class="big" id="r_life">$0</div>
            <p>Income replacement plus debts, schooling and final costs, minus what you already have. A rule of thumb, not a quote.</p>
            <a class="btn brass" href="/quote?product=Indexed%20Universal%20Life" data-est-cta>Get a personal quote for this amount</a></div>
        </div>
        <div class="est-panel{on('est-fe')}" id="est-fe" role="tabpanel">
          <label>Your preference</label>
          <div class="radio-row"><label><input type="radio" name="fe_type" value="burial" checked><span>Burial</span></label><label><input type="radio" name="fe_type" value="cremation"><span>Cremation</span></label></div>
          <div class="est-grid">
            <div><label for="f_plot">Cemetery plot and headstone (burial)</label><div class="money-in"><input id="f_plot" inputmode="numeric" value="3000"></div></div>
            <div><label for="f_bills">Medical bills or debts to cover</label><div class="money-in"><input id="f_bills" inputmode="numeric" value="2000"></div></div>
          </div>
          <div class="est-result"><div class="label">Suggested final expense coverage</div><div class="big" id="r_fe">$0</div>
            <p>Starts from the national median funeral cost reported by the National Funeral Directors Association in 2023: $8,300 for a funeral with viewing and burial, $6,280 with cremation. Local prices vary.</p>
            <a class="btn brass" href="/quote?product=Final%20Expense" data-est-cta>See what this coverage could cost me</a></div>
        </div>
        <div class="est-panel{on('est-ann')}" id="est-ann" role="tabpanel">
          <div class="est-grid">
            <div><label for="a_want">Monthly income you want in retirement</label><div class="money-in"><input id="a_want" inputmode="numeric" value="5000"></div></div>
            <div><label for="a_ss">Expected Social Security per month</label><div class="money-in"><input id="a_ss" inputmode="numeric" value="2200"></div></div>
            <div><label for="a_pension">Pension or other income per month</label><div class="money-in"><input id="a_pension" inputmode="numeric" value="0"></div></div>
            <div><label for="a_years">Years of retirement to plan for</label><input id="a_years" inputmode="numeric" value="25"></div>
          </div>
          <div class="est-result"><div class="label">Your monthly income gap</div><div class="big" id="r_gap">$0</div>
            <p>That is about <strong id="r_gap_total">$0</strong> over your retirement before any growth or inflation. An annuity is one way to turn savings into income that covers a gap like this.</p>
            <a class="btn brass" href="/quote?product=Annuities" data-est-cta>Talk through income options</a></div>
        </div>
        <p class="est-note">General estimates for education only. They are not quotes, offers or financial advice, and actual coverage, eligibility and pricing depend on the insurance company and your situation.</p>
      </div>
    </div>
  </section>
'''

def faq_html(items, title='Common questions.'):
    det = ''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in items)
    return f'''
  <section id="faq" class="shell section faq">
    <div class="reveal"><span class="kicker">Questions</span><h2>{e(title)}</h2></div>
    <div class="faq-list stagger">{det}</div>
  </section>
'''

def faq_ld(items):
    return {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in items]}

def crumbs_ld(name, path):
    return {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': SITE_URL + '/'},
        {'@type': 'ListItem', 'position': 2, 'name': name, 'item': SITE_URL + path}]}

def about_block():
    return f'''
  <section id="about" class="shell section about">
    <figure class="about-photo"><img src="/images/yemi-about.jpg" alt="{AGENT}" width="800" height="1000" decoding="async"></figure>
    <div class="about-copy">
      <span class="kicker">About</span>
      <h2>Meet {AGENT}.</h2>
      <p>{AGENT} runs {BIZ}, helping individuals and families in North Carolina, Maryland and Texas protect the people they love and plan for the years ahead.</p>
      <p>Her approach is simple: listen first, explain each option in plain language, and let you decide at your own pace. Whether you are starting a family, thinking about final arrangements or planning retirement income, she will walk you through what makes sense for you and what does not.</p>
      <div class="award">
        <img src="/images/yemi-award.jpg" alt="{AGENT} holding a plaque recognizing outstanding performance and dedication" width="600" height="1067" decoding="async">
        <p><span class="kicker">Recognition</span>Honored for outstanding performance and dedication.</p>
      </div>
    </div>
  </section>
'''

def process_block():
    return '''
  <section id="process" class="process">
    <div class="shell process-grid">
      <div class="reveal"><span class="kicker light">How it works</span><h2>What happens after you reach out.</h2></div>
      <ol class="steps">
        <li class="reveal"><span>1</span><div><h3>You fill out the short form</h3><p>About two minutes. What you are interested in, your state, and when to call.</p></div></li>
        <li class="reveal"><span>2</span><div><h3>I call you</h3><p>Usually within one business day, at the time you picked. I ask a few questions about your family and your goals.</p></div></li>
        <li class="reveal"><span>3</span><div><h3>You get real options</h3><p>Plain numbers, side by side. If nothing fits, I will tell you. There is no obligation to buy.</p></div></li>
      </ol>
    </div>
  </section>
'''

# ------------------------------------------------------------------ products
PRODUCTS = [
 dict(slug='indexed-universal-life', name='Indexed Universal Life', short='IUL', og='og-iul.jpg', est='est-life',
  title='Indexed Universal Life Insurance (IUL) in NC, MD and TX | Financial Freedom Network',
  desc='Permanent life insurance with cash value tied to a market index and a floor against market losses. Get a free IUL review from Yemi Fasheun, licensed in NC, MD and TX.',
  h1='Indexed Universal Life, explained without the sales pitch.',
  lede='Permanent life insurance for your family, plus cash value that can grow with a market index. Here is how it works, who it fits, and what to watch for.',
  body=[('What an IUL policy is', ['An Indexed Universal Life policy is permanent life insurance. As long as the policy stays funded, it pays a death benefit to your family whenever you pass, not just during a set term.',
         'Part of each premium also goes into a cash value account. Instead of being invested directly in the stock market, that account earns interest based on how a market index, such as the S&P 500, performs over a period.']),
        ('The floor and the cap', ['Most IUL policies have a floor, often 0%, so a down year in the index does not reduce the cash value you have already built. In exchange, gains are limited by a cap or a participation rate. You give up some upside to get protection on the downside.']),
        ('Who it tends to fit', None, ['Parents and breadwinners who want coverage that lasts a lifetime', 'People who have already covered the basics and want long-term, tax-advantaged cash value', 'Business owners planning for buy-sell agreements or key person coverage']),
        ('What to watch for', ['IUL is not the right fit for everyone. Policy charges and the cost of insurance come out of the cash value, and if a policy is underfunded it can lapse. Loans and withdrawals reduce the death benefit. A good agent will show you illustrations at conservative rates, not just the best case. That is how I work.'])],
  faq=[('Is IUL the same as investing in the stock market?', 'No. Your cash value is not invested in the market directly. It earns interest based on an index, with a floor that protects against index losses and a cap that limits gains.'),
       ('Can I access the cash value?', 'Yes, usually through policy loans or withdrawals. Doing so reduces the cash value and death benefit, and can cause the policy to lapse if not managed, so it should be planned carefully.'),
       ('How is IUL different from term life?', 'Term life covers you for a set number of years and has no cash value, so it usually costs less. IUL is designed to last your whole life and build cash value, so premiums are higher.'),
       ('Do I need a medical exam?', 'Often, yes, especially for larger amounts. Some insurers offer simplified underwriting for smaller policies.')]),
 dict(slug='final-expense', name='Final Expense', short='FE', og='og-final-expense.jpg', est='est-fe',
  title='Final Expense Insurance in NC, MD and TX | Burial Insurance | Financial Freedom Network',
  desc='Simple whole life coverage for funeral and end of life costs, often with no medical exam. Free final expense quotes from Yemi Fasheun, licensed in NC, MD and TX.',
  h1='Final expense coverage, so your family is not left with the bill.',
  lede='A smaller, simpler life insurance policy meant to cover funeral costs, medical bills and other end of life expenses. Many plans need no medical exam.',
  body=[('What final expense insurance covers', ['Final expense insurance is usually a small whole life policy, often between about $5,000 and $25,000. The money goes to your beneficiary, who can use it for the funeral, burial or cremation, outstanding medical bills, or anything else that is left.',
         'Because it is whole life, the coverage does not expire as long as premiums are paid, and the premium is generally fixed for life.']),
        ('What a funeral costs today', ['The National Funeral Directors Association reported a national median of $8,300 for a funeral with viewing and burial in 2023, and $6,280 for a funeral with cremation. Those figures do not include a cemetery plot or headstone. Use the calculator below to estimate your own number.']),
        ('Who it tends to fit', None, ['Seniors who want to spare their children a surprise bill', 'People with health conditions who were turned down for other coverage', 'Anyone who wants a modest, simple policy with a fixed premium']),
        ('Two things to know before you buy', ['Plans with no health questions at all, called guaranteed issue, usually have a waiting period, often two years, before the full benefit is paid for natural causes. If you can answer a few health questions, a simplified issue plan may cover you fully from day one for less. I will check both for you.'])],
  faq=[('Do I need a medical exam for final expense insurance?', 'Usually not. Most plans ask a few health questions instead of requiring an exam, and some ask none at all.'),
       ('Can my premium go up?', 'With most final expense whole life policies, the premium is fixed and does not increase with age. Confirm this in the policy you choose.'),
       ('What ages can apply?', 'Many insurers accept applicants roughly between ages 50 and 85, but limits vary by insurer and state.'),
       ('Is there a waiting period?', 'Guaranteed issue plans often have a graded benefit period, commonly two years. Simplified issue plans may pay the full benefit right away if you qualify.')]),
 dict(slug='annuities', name='Annuities', short='ANN', og='og-annuities.jpg', est='est-ann',
  title='Annuities for Retirement Income in NC, MD and TX | Financial Freedom Network',
  desc='Turn savings into dependable retirement income. Compare fixed, fixed indexed and income annuities with Yemi Fasheun, licensed in NC, MD and TX. Free review.',
  h1='Retirement income you can count on every month.',
  lede='An annuity turns part of your savings into income from an insurance company, either now or later. Here is how the main types differ and when each one makes sense.',
  body=[('How an annuity works', ['You give an insurance company a lump sum or a series of payments. In return, the insurer grows that money tax deferred and pays it back to you as income, for a set number of years or for the rest of your life.']),
        ('The main types', None, ['Fixed annuity: a guaranteed interest rate for a set period, similar in feel to a CD.', 'Fixed indexed annuity: interest tied to a market index, with a floor that protects your principal from index losses and a cap on gains.', 'Income annuity: you start receiving income right away or at a date you choose, often for life.']),
        ('Who it tends to fit', None, ['People within about ten years of retirement who want predictable income', 'Retirees worried about outliving their savings', 'Savers who have maxed out other tax-advantaged accounts']),
        ('What to watch for', ['Annuities are long-term contracts. Most have surrender charges if you take out more than the allowed amount in the early years, and withdrawals before age 59 and a half may face a 10% IRS penalty on top of income tax. Guarantees depend on the strength of the insurer. I will walk you through all of it before you commit to anything.'])],
  faq=[('Is my money safe in an annuity?', 'Fixed and fixed indexed annuities protect your principal from market losses. Guarantees are backed by the claims-paying ability of the issuing insurance company.'),
       ('Can I get my money out early?', 'Most annuities allow a free withdrawal each year, often around 10%. Taking more during the surrender period usually triggers a surrender charge.'),
       ('How are annuities taxed?', 'Growth is tax deferred until you take it out. Withdrawals of earnings are taxed as ordinary income. A tax professional can advise on your situation.'),
       ('When should I buy an annuity?', 'Many people look at annuities in the ten years before retirement or at retirement. The right timing depends on your income needs and other savings.')]),
]
PRODUCTS_NAV = [(p['slug'], p['name']) for p in PRODUCTS]

STATE_INFO = {
 'North Carolina': dict(reg='North Carolina Department of Insurance', gua='North Carolina Life and Health Insurance Guaranty Association', places='Charlotte, Raleigh, Greensboro, Durham, Fayetteville and small towns across the state', og='og-nc.jpg'),
 'Maryland': dict(reg='Maryland Insurance Administration', gua='Maryland Life and Health Insurance Guaranty Corporation', places='Baltimore, Columbia, Silver Spring, Frederick, Annapolis and communities across the state', og='og-md.jpg'),
 'Texas': dict(reg='Texas Department of Insurance', gua='Texas Life and Health Insurance Guaranty Association', places='Houston, Dallas, San Antonio, Austin, Fort Worth and towns across the state', og='og-tx.jpg'),
}

def offer_list():
    items = [
        ('01', 'Indexed Universal Life', 'For parents and breadwinners who want permanent coverage.', 'A policy that lasts your whole life and builds cash value. Growth is tied to a market index, with a floor so a bad year in the market does not reduce what you have built.', 'indexed-universal-life'),
        ('02', 'Final Expense', 'For seniors who do not want to leave a bill behind.', 'A smaller, simpler policy for funeral costs, medical bills and other end of life expenses, so your family is not paying out of pocket. Many plans need no medical exam.', 'final-expense'),
        ('03', 'Annuities', 'For anyone turning savings into retirement income.', 'You put money in now, and the insurer pays you back as income later, on a schedule you choose. A way to know what is coming in each month after you stop working.', 'annuities')]
    lis = ''.join(f'<li class="reveal"><a class="row-link" href="/{s}"><span class="idx">{i}</span><div><h3>{n}</h3><p class="for">{f}</p></div><p>{t}</p><span class="go" aria-hidden="true">&rarr;</span></a></li>' for i, n, f, t, s in items)
    return f'<ol class="offer-list">{lis}</ol>'

COVERAGE_ITEMS = [
    ('01', 'Indexed Universal Life', 'For parents and breadwinners who want permanent coverage.', 'A policy that lasts your whole life and builds cash value. Growth is tied to a market index, with a floor so a bad year in the market does not reduce what you have built.', 'indexed-universal-life'),
    ('02', 'Final Expense', 'For seniors who do not want to leave a bill behind.', 'A smaller, simpler policy for funeral costs, medical bills and other end of life expenses, so your family is not paying out of pocket. Many plans need no medical exam.', 'final-expense'),
    ('03', 'Annuities', 'For anyone turning savings into retirement income.', 'You put money in now, and the insurer pays you back as income later, on a schedule you choose. A way to know what is coming in each month after you stop working.', 'annuities')]

def coverage_strip():
    # Home: short version, one line each, linking to the product pages
    cards = ''.join(f'<a class="cov-mini" href="/{s}"><span class="idx">{i}</span><h3>{n}</h3><p>{f}</p><span class="link-arrow">Learn more</span></a>' for i, n, f, t, s in COVERAGE_ITEMS)
    return f'''
  <section id="coverage" class="shell section">
    <div class="section-head split-head"><div><span class="kicker">Coverage</span><h2>Three ways I can help.</h2></div><a class="link-arrow" href="/coverage">Compare all coverage</a></div>
    <div class="cov-mini-grid">{cards}</div>
  </section>
'''

def coverage_cards():
    # /coverage: full card per product
    cards = ''.join(f'''<article class="cov-card card-hover"><span class="idx">{i}</span><h3>{n}</h3><p class="for">{f}</p><p>{t}</p><a class="link-arrow" href="/{s}">Read about {n}</a></article>''' for i, n, f, t, s in COVERAGE_ITEMS)
    return f'<div class="cov-cards">{cards}</div>'

def about_teaser():
    return f'''
  <section class="shell section about-teaser">
    <figure class="teaser-photo"><img src="/images/yemi-about.jpg" alt="{AGENT}" width="800" height="1000"></figure>
    <div>
      <span class="kicker">About</span>
      <h2>Meet {AGENT}.</h2>
      <p>{AGENT} runs {BIZ}, helping individuals and families in North Carolina, Maryland and Texas protect the people they love and plan for the years ahead.</p>
      <p>She listens first, explains each option in plain language, and lets you decide at your own pace.</p>
      <a class="link-arrow" href="/about">Meet Yemi</a>
    </div>
  </section>
'''

def cta_band(title='Ready for straight answers?', text='Tell me what you are looking for and when to call. It takes about two minutes, and there is no cost or obligation.'):
    return f'''
  <section class="cta-band">
    <div class="shell cta-row">
      <div><span class="kicker light">Free quote</span><h2>{e(title)}</h2><p>{e(text)}</p></div>
      <div class="cta-actions"><a class="btn brass" href="/quote">Get my free quote</a><a class="btn outline-light hidden" data-call href="#">Call <span data-phone-text></span></a></div>
    </div>
  </section>
'''

def states_block(title='Serving three states.'):
    return f'''
  <section class="shell section" style="padding-top:0">
    <div class="section-head"><span class="kicker">Where I work</span><h2>{e(title)}</h2></div>
    <div class="link-cols">{''.join(f'<a href="/{s}">{n}</a>' for s, n, _ in STATES)}<a href="/quote">Request a quote</a></div>
  </section>
'''

# ------------------------------------------------------------------ pages
def phone_fill(content):
    # When PHONE is set, render call links into the static HTML (works without JS)
    if not PHONE:
        return content
    content = re.sub(r'class="([^"]*?)\s*\bhidden\b"(\s+data-call\s+)href="#"',
                     lambda m: f'class="{m.group(1)}"{m.group(2)}href="tel:{TEL}"', content)
    content = content.replace('<span data-phone-text></span>', f'<span data-phone-text>{e(PHONE)}</span>')
    return content

def write(path, content, static=False):
    content = phone_fill(content)
    if path.endswith('.html'):
        # Pages without the on-page form or calculator send those buttons to their own pages
        if 'id="quote"' not in content:
            content = content.replace('href="#quote"', 'href="/quote"')
        if 'id="estimate"' not in content:
            content = content.replace('href="#estimate"', 'href="/estimate"')
        if static:
            # No scroll-triggered motion and no smooth scrolling (Victor, 2026-12-29)
            content = content.replace('<html lang="en" class="no-js">', '<html lang="en" class="no-js static-page">', 1)
    fp = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    open(fp, 'w').write(content)

HOME_FAQ = [('Does a quote cost anything?', 'No. The quote and the review are free, and you are under no obligation to buy.'),
    ('Will I need a medical exam?', 'It depends on the policy and the insurance company. Many final expense plans need no exam. I will tell you up front which options apply to you.'),
    ('How soon will I hear back?', 'Usually within one business day, at the time of day you choose on the form.'),
    ('I already have coverage. Is a review still worth it?', 'Often, yes. Needs change with a new job, a new home or new children. A quick review shows whether your current policy still fits.'),
    ('Which states do you serve?', 'North Carolina, Maryland and Texas.')]

def build():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    for f in ['app.js', 'site-config.js', 'favicon.svg']:
        shutil.copy(os.path.join(ROOT, f), OUT)
    open(os.path.join(OUT, 'styles.css'), 'w').write(open(os.path.join(ROOT, 'fonts', 'fonts.css')).read() + open(os.path.join(ROOT, 'styles.css')).read())
    os.makedirs(os.path.join(OUT, 'fonts'))
    for f in ['fraunces-latin.woff2', 'inter-latin.woff2']:
        shutil.copy(os.path.join(ROOT, 'fonts', f), os.path.join(OUT, 'fonts'))
    shutil.copytree(os.path.join(ROOT, 'images'), os.path.join(OUT, 'images'))
    pages = []

    # home: focused landing page (hero, coverage strip, how it works, about teaser, quote form)
    h = head(f'{BIZ} | {AGENT}, Life Insurance and Annuities in NC, MD and TX',
             f'{AGENT} helps families in North Carolina, Maryland and Texas with Indexed Universal Life, Final Expense and Annuities. Free coverage calculator and no-obligation quotes.',
             '/', current='home')
    h += f'''
  <section class="hero shell">
    <div class="hero-copy hero-seq">
      <span class="kicker">Life insurance &amp; annuities &middot; NC &middot; MD &middot; TX</span>
      <h1>Straight answers about life insurance and retirement income.</h1>
      <p class="lede">I'm {AGENT}. I help families sort out what coverage they actually need, what it costs, and which option fits their budget, without the sales pressure.</p>
      <div class="hero-actions"><a class="btn" href="#quote">Get my free quote</a><a class="link-arrow" href="/estimate">Estimate my coverage</a></div>
    </div>
    <figure class="hero-photo hero-media">
      <img src="/images/yemi-hero.jpg" alt="{AGENT}, {BIZ}" width="900" height="1126" fetchpriority="high">
      <figcaption><strong>{AGENT}</strong><span>Licensed Financial Professional</span></figcaption>
    </figure>
  </section>
  <div class="strip"><div class="shell strip-row"><span>Licensed in North Carolina, Maryland and Texas</span><span>Free, no-obligation review</span><span>You hear back from Yemi directly</span></div></div>
''' + coverage_strip() + process_block() + about_teaser() + quote_section() + foot()
    write('index.html', h, static=True); pages.append(('/', '1.0'))

    # about
    h = head(f'About {AGENT} | Licensed Insurance Agent in NC, MD and TX | {BIZ}',
             f'Meet {AGENT} of {BIZ}. She helps families in North Carolina, Maryland and Texas with life insurance, final expense coverage and annuities, explained in plain language.',
             '/about', current='about', extra_ld=[crumbs_ld('About', '/about')])
    h += f'''
  <section class="shell about about-page">
    <figure class="about-photo hero-media"><img src="/images/yemi-about.jpg" alt="{AGENT}" width="800" height="1000" fetchpriority="high"></figure>
    <div class="about-copy hero-seq">
      <p class="crumbs"><a href="/">Home</a> &nbsp;/&nbsp; About</p>
      <span class="kicker">About</span>
      <h1>Meet {AGENT}.</h1>
      <p>{AGENT} runs {BIZ}, helping individuals and families in North Carolina, Maryland and Texas protect the people they love and plan for the years ahead.</p>
      <p>Her approach is simple: listen first, explain each option in plain language, and let you decide at your own pace. Whether you are starting a family, thinking about final arrangements or planning retirement income, she will walk you through what makes sense for you and what does not.</p>
      <div class="hero-actions"><a class="btn" href="/quote">Get my free quote</a><a class="btn ghost hidden" data-call href="#">Call <span data-phone-text></span></a></div>
    </div>
  </section>
  <section class="shell section approach">
    <div class="section-head"><span class="kicker">Her approach</span><h2>How Yemi works with you.</h2></div>
    <div class="approach-grid">
      <div><span class="idx">01</span><h3>Listen first</h3><p>Every conversation starts with your family, your budget and your goals, not with a product.</p></div>
      <div><span class="idx">02</span><h3>Plain language</h3><p>Each option is explained clearly, including what it costs and what to watch for, so you can compare with confidence.</p></div>
      <div><span class="idx">03</span><h3>Your pace</h3><p>You get real options side by side and decide when you are ready. If nothing fits, she will tell you. There is no obligation to buy.</p></div>
    </div>
  </section>
  <section class="shell section recognition">
    <figure class="recog-photo"><img src="/images/yemi-award.jpg" alt="{AGENT} holding a plaque recognizing outstanding performance and dedication" width="600" height="1067"></figure>
    <div>
      <span class="kicker">Recognition</span>
      <h2>Honored for outstanding performance and dedication.</h2>
      <h3 class="states-title">Licensed in three states</h3>
      <ul class="aside-links">{''.join(f'<li><a href="/{s}">{n}</a></li>' for s, n, _ in STATES)}</ul>
    </div>
  </section>
''' + process_block() + cta_band() + foot()
    write('about.html', h, static=True); pages.append(('/about', '0.8'))

    # coverage overview
    h = head(f'Coverage Options: IUL, Final Expense and Annuities | {BIZ}',
             f'Compare Indexed Universal Life, Final Expense insurance and Annuities with {AGENT}, licensed in North Carolina, Maryland and Texas. Plain explanations and free quotes.',
             '/coverage', current='coverage', extra_ld=[crumbs_ld('Coverage', '/coverage')])
    h += f'''
  <section class="shell page-hero page-hero-single">
    <div class="hero-seq"><p class="crumbs"><a href="/">Home</a> &nbsp;/&nbsp; Coverage</p>
      <span class="kicker">Coverage</span><h1>Three kinds of coverage, explained plainly.</h1>
      <p class="lede">Whether you want lifelong protection for your family, a simple way to cover final costs, or dependable income in retirement, start here and pick the one that sounds like you.</p>
      <div class="hero-actions"><a class="btn" href="/quote">Get my free quote</a><a class="link-arrow" href="/estimate">Estimate my coverage</a></div></div>
  </section>
  <section class="shell section">
    {coverage_cards()}
    <p class="cov-note">Not sure which one fits? Use the <a href="/estimate">coverage calculator</a> or <a href="/quote">ask Yemi for a free review</a>.</p>
  </section>
''' + states_block('Coverage in three states.') + cta_band() + foot()
    write('coverage.html', h, static=True); pages.append(('/coverage', '0.9'))

    # faq
    groups = [('General questions', HOME_FAQ)] + [(f'{p["name"]}', p['faq']) for p in PRODUCTS]
    all_faq = [qa for _, items in groups for qa in items]
    h = head(f'Frequently Asked Questions | Life Insurance and Annuities | {BIZ}',
             f'Answers to common questions about quotes, medical exams, Indexed Universal Life, Final Expense insurance and Annuities from {AGENT} of {BIZ}.',
             '/faq', current='faq', extra_ld=[faq_ld(all_faq), crumbs_ld('FAQ', '/faq')])
    h += '''
  <section class="shell page-hero page-hero-single">
    <div class="hero-seq"><p class="crumbs"><a href="/">Home</a> &nbsp;/&nbsp; FAQ</p>
      <span class="kicker">Questions</span><h1>Common questions, straight answers.</h1>
      <p class="lede">If your question is not here, ask it on the quote form and Yemi will answer it on your call.</p></div>
  </section>
'''
    for gt, items in groups:
        det = ''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in items)
        h += f'''
  <section class="shell faq faq-group">
    <div><h2>{e(gt)}</h2></div>
    <div class="faq-list">{det}</div>
  </section>
'''
    h += cta_band('Still have a question?', 'Ask it on the quote form and Yemi will go through it on your call. No cost and no obligation.') + foot()
    write('faq.html', h, static=True); pages.append(('/faq', '0.7'))

    # product pages
    for p in PRODUCTS:
        path = '/' + p['slug']
        body = ''
        for sec in p['body']:
            t, paras = sec[0], sec[1]
            body += f'<h2>{e(t)}</h2>'
            if paras:
                body += ''.join(f'<p>{e(x)}</p>' for x in paras)
            if len(sec) > 2:
                body += '<ul>' + ''.join(f'<li>{e(x)}</li>' for x in sec[2]) + '</ul>'
        others = ''.join(f'<li><a href="/{q["slug"]}">{q["name"]}</a></li>' for q in PRODUCTS if q is not p)
        sts = ''.join(f'<li><a href="/{s}">{n}</a></li>' for s, n, _ in STATES)
        svc = {'@context': 'https://schema.org', '@type': 'Service', 'serviceType': p['name'] + ' insurance', 'name': p['name'],
               'provider': {'@type': 'InsuranceAgency', 'name': BIZ, 'url': SITE_URL + '/'},
               'areaServed': [{'@type': 'State', 'name': s[1]} for s in STATES], 'url': SITE_URL + path}
        h = head(p['title'], p['desc'], path, og=p['og'], extra_ld=[faq_ld(p['faq']), crumbs_ld(p['name'], path), svc], current='coverage-section')
        h += f'''
  <section class="shell page-hero">
    <div class="hero-seq">
      <p class="crumbs"><a href="/">Home</a> &nbsp;/&nbsp; {p['name']}</p>
      <span class="kicker">{p['name']} &middot; NC &middot; MD &middot; TX</span>
      <h1>{e(p['h1'])}</h1>
      <p class="lede">{e(p['lede'])}</p>
      <div class="hero-actions"><a class="btn" href="#quote">Get my {p['name']} quote</a><a class="link-arrow" href="#estimate">Run the numbers</a></div>
    </div>
    <div class="page-hero-photo hero-media"><img src="/images/yemi-about.jpg" alt="{AGENT}" width="800" height="1000"></div>
  </section>
  <section class="shell section">
    <div class="prose-grid">
      <div class="prose reveal">{body}</div>
      <aside class="reveal"><div class="aside-card card-hover">
        <h3>Get a straight answer</h3>
        <p>Tell me a little about your situation and I will show you real {p['name'].lower()} options, side by side.</p>
        <a class="btn" href="#quote">Start my quote</a>
        <a class="btn ghost hidden" data-call href="#" style="margin-top:10px">Call <span data-phone-text></span></a>
        <ul class="aside-links">{others}{sts}</ul>
      </div></aside>
    </div>
  </section>
''' + estimator(p['est']) + quote_section(f'Get your {p["name"]} quote.', 'Three short steps, about two minutes. Your details come straight to me and nowhere else.', product=p['name']) + faq_html(p['faq'], f'{p["name"]} questions.') + foot()
        write(p['slug'] + '.html', h); pages.append((path, '0.9'))

    # state pages
    for slug, name, ab in STATES:
        info = STATE_INFO[name]; path = '/' + slug
        faq = [(f'Is Yemi Fasheun licensed in {name}?', f'Yes. {AGENT} is licensed to sell life insurance and annuities in {name}. You can verify any agent\'s license through the {info["reg"]}.'),
               (f'Can you help me if I live in a small town in {name}?', f'Yes. Everything can be handled by phone and online, so it does not matter where in {name} you live.'),
               ('Is my policy protected if an insurance company fails?', f'{name} has the {info["gua"]}, which provides protection up to limits set by state law if a member insurer becomes insolvent. Limits and conditions apply.'),
               ('Do I get time to review my policy after it arrives?', 'Yes. Every state requires a free look period after the policy is delivered, so you can review it and cancel for a refund. The length depends on the state and the type of policy.')]
        h = head(f'Life Insurance and Annuities in {name} | {AGENT} | {BIZ}',
                 f'Licensed {name} insurance agent {AGENT} helps families with Indexed Universal Life, Final Expense and Annuities. Free calculator and no-obligation quotes, by phone and online.',
                 path, og=info['og'], extra_ld=[faq_ld(faq), crumbs_ld(name, path)], current='coverage-section')
        prods = ''.join(f'<li><a href="/{q["slug"]}">{q["name"]}</a></li>' for q in PRODUCTS)
        h += f'''
  <section class="shell page-hero">
    <div class="hero-seq">
      <p class="crumbs"><a href="/">Home</a> &nbsp;/&nbsp; {name}</p>
      <span class="kicker">Licensed in {name}</span>
      <h1>Life insurance and annuities for {name} families.</h1>
      <p class="lede">Whether you are in {info['places'].split(',')[0]} or anywhere else in {name}, I can review your options by phone and online, and show you plain numbers before you decide anything.</p>
      <div class="hero-actions"><a class="btn" href="#quote">Get my {ab} quote</a><a class="link-arrow" href="#estimate">Estimate my coverage</a></div>
    </div>
    <div class="page-hero-photo hero-media"><img src="/images/yemi-hero.jpg" alt="{AGENT}" width="900" height="1126"></div>
  </section>
  <section class="shell section">
    <div class="prose-grid">
      <div class="prose reveal">
        <h2>Coverage I offer in {name}</h2>
        <ul><li><a href="/indexed-universal-life">Indexed Universal Life</a>: permanent coverage with cash value tied to a market index.</li><li><a href="/final-expense">Final Expense</a>: simple whole life coverage for funeral and end of life costs.</li><li><a href="/annuities">Annuities</a>: turn savings into dependable retirement income.</li></ul>
        <h2>Working with a licensed {name} agent</h2>
        <p>I work with clients in {info['places']}. Most of the process happens by phone and online, so you do not need to take time off or sit through an office visit.</p>
        <p>Life insurance and annuities in {name} are regulated by the {info['reg']}. Before you buy from anyone, you can look up their license there. I encourage it.</p>
        <h2>Protections {name} residents have</h2>
        <p>If an insurance company ever becomes insolvent, the {info['gua']} provides a layer of protection for policyholders, up to limits set by state law. You also get a free look period after your policy arrives to review it and cancel for a refund if it is not what you expected.</p>
      </div>
      <aside class="reveal"><div class="aside-card card-hover">
        <h3>{name} quote in two minutes</h3>
        <p>Tell me what you are looking for and when to call. I will take it from there.</p>
        <a class="btn" href="#quote">Start my quote</a>
        <a class="btn ghost hidden" data-call href="#" style="margin-top:10px">Call <span data-phone-text></span></a>
        <ul class="aside-links">{prods}</ul>
      </div></aside>
    </div>
  </section>
''' + estimator() + quote_section(f'Request your {name} quote.', 'Three short steps, about two minutes. Your details come straight to me and nowhere else.', state=name) + faq_html(faq, f'{name} questions.') + foot()
        write(slug + '.html', h); pages.append((path, '0.9'))

    # estimate page
    h = head(f'How Much Life Insurance Do I Need? Free Calculator | {BIZ}',
             'Free calculators for life insurance need, final expense costs and your retirement income gap. General estimates in under a minute, then a personal quote if you want one.',
             '/estimate', og='og-estimate.jpg', current='estimate')
    h += f'''
  <section class="shell page-hero" style="grid-template-columns:1fr">
    <div class="hero-seq"><p class="crumbs"><a href="/">Home</a> &nbsp;/&nbsp; Coverage calculator</p>
      <span class="kicker">Free calculator</span><h1>Find your number in under a minute.</h1>
      <p class="lede">Three quick calculators: how much life insurance your family would need, what final expenses could cost, and how big your retirement income gap might be.</p></div>
  </section>
''' + estimator() + quote_section('Want a real quote for your number?') + foot()
    write('estimate.html', h); pages.append(('/estimate', '0.8'))

    # quote landing (for flyers, QR codes, bios)
    h = head(f'Get a Free Quote | {AGENT} | {BIZ}', f'Request a free, no-obligation life insurance, final expense or annuity quote from {AGENT}. Licensed in NC, MD and TX.', '/quote', og='og-default.jpg')
    h += f'''
  <section class="shell hero" style="padding-bottom:56px">
    <div class="hero-copy hero-seq">
      <span class="kicker">Free quote &middot; NC &middot; MD &middot; TX</span>
      <h1>Let's find the right coverage for you.</h1>
      <p class="lede">I'm {AGENT} of {BIZ}. Answer three short questions and I will call you at the time you choose with plain, side by side options. No cost and no obligation.</p>
      <div class="hero-actions"><a class="btn" href="#quote">Start my quote</a><a class="btn ghost hidden" data-call href="#">Call <span data-phone-text></span></a></div>
    </div>
    <figure class="hero-photo hero-media" style="max-width:420px;justify-self:end"><img src="/images/yemi-hero.jpg" alt="{AGENT}" width="900" height="1126" fetchpriority="high"><figcaption><strong>{AGENT}</strong><span>Licensed Financial Professional</span></figcaption></figure>
  </section>
''' + quote_section('Start here.') + foot()
    write('quote.html', h); pages.append(('/quote', '0.9'))

    # privacy
    pv = open(os.path.join(ROOT, 'privacy-body.html')).read()
    write('privacy.html', (head(f'Privacy Policy | {BIZ}', f'How {BIZ} collects and uses the information you share on this website.', '/privacy') + pv + foot()).replace('href="#quote"', 'href="/quote"'))
    pages.append(('/privacy', '0.3'))

    # sitemap + robots
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(
        f'  <url><loc>{SITE_URL}{p}</loc><lastmod>2026-12-29</lastmod><priority>{pr}</priority></url>\n' for p, pr in pages) + '</urlset>\n'
    write('sitemap.xml', sm)
    write('robots.txt', f'User-agent: *\nAllow: /\nDisallow: /api/\n\nSitemap: {SITE_URL}/sitemap.xml\n')
    print('built', len(pages), 'pages for', SITE_URL, '| phone set' if PHONE else '| phone empty (call buttons hidden)')

if __name__ == '__main__':
    build()
