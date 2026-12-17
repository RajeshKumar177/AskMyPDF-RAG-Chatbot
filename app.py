import re
from html import escape

import streamlit as st
from rag import pages, chunks, index, retrieve, whole_document, answer

st.set_page_config(page_title='AskMyPDF', page_icon='📚', layout='wide')

SUGGESTIONS = (
    'Summarize the main points.',
    'What are the key dates and deadlines?',
    'List the main conclusions or recommendations.',
)

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;0,6..72,600;1,6..72,400&display=swap');
:root { --ink:#1B2A4A; --text:#2B3550; --muted:#5B6578; --blue:#2D4BB8; --blue-deep:#22398F; --blue-tint:#EBEFFC;
        --paper:#F5F6F9; --surface:#FFFFFF; --rule:#DDE1EA; --mark:#FFE680; --mark-tint:#FFF7D1; }
html, body, .stApp { font-family:'IBM Plex Sans',system-ui,sans-serif; }
.stApp { background:var(--paper); color:var(--text); }
#MainMenu, footer, [data-testid="stDecoration"], [data-testid="stAppDeployButton"], [data-testid="stMainMenu"] { display:none !important; }
header[data-testid="stHeader"] { background:transparent; }
.block-container { max-width:980px; padding:2.5rem 2rem 7rem; }
[data-testid="stBottom"] > div { background:var(--paper); }
[data-testid="stBottomBlockContainer"] { max-width:980px; padding:0 2rem 1.5rem; }

/* Sidebar */
section[data-testid="stSidebar"] { background:var(--surface); border-right:1px solid var(--rule); color:var(--text); }
.brand { display:flex; align-items:center; gap:10px; margin:2px 0 20px; }
.brand-mark { position:relative; width:30px; height:30px; border-radius:8px; background:var(--ink); flex:none; }
.brand-mark::before { content:""; position:absolute; left:7px; top:7px; width:16px; height:2px; background:#fff; box-shadow:0 5px 0 rgba(255,255,255,.6); }
.brand-mark::after { content:""; position:absolute; left:6px; top:17px; width:18px; height:6px; background:var(--mark); border-radius:1px; }
.brand-name { font-family:'Newsreader',Georgia,serif; font-size:24px; font-weight:600; letter-spacing:-.01em; color:var(--ink); }
.side-label { font-size:13px; font-weight:600; color:var(--ink); margin:20px 0 8px; }
.notice { background:var(--mark-tint); border:1px solid #F1DF8A; border-radius:10px; padding:11px 13px; font-size:13px; line-height:1.5; color:#5A4A00; }
section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] { background:var(--paper); border:1.5px dashed #AEB8D6; border-radius:12px; }
section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] button { background:var(--surface); color:var(--blue); border:1px solid var(--blue); border-radius:8px; font-weight:500; }
[data-testid="stAlert"] { border-radius:10px; }
[data-testid="stSlider"] [role="slider"] { background:var(--blue); box-shadow:none; }

/* Buttons */
.stButton button { width:100%; justify-content:flex-start; text-align:left; border-radius:10px; border:1px solid var(--rule); background:var(--surface); color:var(--ink); font-weight:500; padding:.6rem .9rem; transition:border-color .15s, background .15s, color .15s; }
.stButton button p { color:inherit; }
.stButton button:hover { border-color:var(--blue); background:var(--blue-tint); color:var(--blue-deep); }
section.main .stButton button, [data-testid="stMain"] .stButton button { min-height:3.6rem; }
section[data-testid="stSidebar"] .stButton button { justify-content:center; text-align:center; min-height:0; }
section[data-testid="stSidebar"] .stButton button[kind="primary"], section[data-testid="stSidebar"] .stButton button[data-testid="stBaseButton-primary"] { background:var(--blue); border-color:var(--blue); color:#fff; font-weight:600; }
section[data-testid="stSidebar"] .stButton button[kind="primary"]:hover, section[data-testid="stSidebar"] .stButton button[data-testid="stBaseButton-primary"]:hover { background:var(--blue-deep); border-color:var(--blue-deep); color:#fff; }
.stButton button:disabled { background:#E7EAF1 !important; border-color:#E7EAF1 !important; color:#98A1B3 !important; }
.stApp button:focus-visible, .stApp textarea:focus-visible { outline:2px solid var(--blue); outline-offset:2px; }

/* Landing */
.stApp .landing { display:grid; grid-template-columns:minmax(0,1.05fr) minmax(0,.95fr); gap:56px; align-items:center; padding:24px 0 0; }
.stApp .landing h1 { font-family:'Newsreader',Georgia,serif; font-weight:500; font-size:54px; line-height:1.06; letter-spacing:-.025em; color:var(--ink); margin:0 0 18px; padding:0; }
.stApp .landing .lede { font-size:18px; line-height:1.6; color:var(--muted); max-width:30em; margin:0 0 24px; }
.start { display:inline-block; font-size:14px; font-weight:500; color:var(--blue-deep); background:var(--blue-tint); border-radius:10px; padding:10px 14px; }
.sheet { background:var(--surface); border:1px solid var(--rule); border-radius:16px; padding:22px; box-shadow:0 1px 2px rgba(27,42,74,.05), 0 14px 34px -14px rgba(27,42,74,.2); }
.sheet-tag { display:inline-block; font-size:12px; font-weight:600; color:var(--muted); border:1px solid var(--rule); border-radius:999px; padding:2px 10px; margin-bottom:14px; }
.sheet .q { font-size:13.5px; font-weight:600; color:var(--ink); margin-bottom:8px; }
.sheet .a { font-family:'Newsreader',Georgia,serif; font-size:19px; line-height:1.55; color:var(--text); margin-bottom:18px; }
.stApp .steps { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:32px; margin-top:56px; }
.step { border-top:1px solid #C3CAD8; padding-top:14px; }
.step-n { font-family:'Newsreader',Georgia,serif; font-size:26px; line-height:1; color:var(--blue); }
.step-title { font-size:16px; font-weight:600; color:var(--ink); margin:10px 0 4px; }
.step-text { font-size:14.5px; line-height:1.55; color:var(--muted); }

/* Document strip and prompts */
.strip { display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:12px 24px; padding:14px 18px; background:var(--surface); border:1px solid var(--rule); border-radius:12px; margin-bottom:24px; }
.strip-docs { display:flex; flex-wrap:wrap; align-items:center; gap:8px; }
.strip-label { font-size:13px; color:var(--muted); margin-right:4px; }
.doc-chip { font-size:13px; font-weight:500; color:var(--ink); background:var(--blue-tint); border-radius:999px; padding:4px 12px; max-width:260px; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }
.strip-stats { display:flex; gap:18px; font-size:13px; color:var(--muted); }
.strip-stats b { color:var(--ink); font-size:16px; font-weight:600; margin-right:5px; }
.ask-title { font-family:'Newsreader',Georgia,serif; font-size:32px; font-weight:500; letter-spacing:-.015em; color:var(--ink); margin:8px 0 4px; }
.ask-sub { font-size:15px; color:var(--muted); margin-bottom:16px; }

/* Chat */
div[data-testid="stChatMessage"] { background:var(--surface); border:1px solid var(--rule); border-radius:14px; padding:14px 18px; gap:14px; box-shadow:none; }
div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) { background:var(--blue-tint); border-color:#D3DBF6; }
[data-testid="stChatMessageAvatarUser"] { background:var(--ink); color:#fff; }
[data-testid="stChatMessageAvatarAssistant"] { background:var(--mark); color:var(--ink); }
div[data-testid="stChatMessage"] p, div[data-testid="stChatMessage"] li { font-family:'Newsreader',Georgia,serif; font-size:18px; line-height:1.65; color:var(--text); }
div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) p { font-family:'IBM Plex Sans',sans-serif; font-size:16px; line-height:1.55; color:var(--ink); }
[data-testid="stChatInput"] { background:var(--surface); border:1px solid #C4CBDB; border-radius:14px; box-shadow:0 10px 26px -14px rgba(27,42,74,.3); }
[data-testid="stChatInput"]:focus-within { border-color:var(--blue); box-shadow:0 0 0 3px rgba(45,75,184,.15); }
[data-testid="stChatInput"] > div, [data-testid="stChatInput"] [data-baseweb="textarea"], [data-testid="stChatInput"] [data-baseweb="base-input"] { background:transparent !important; border:0 !important; }
[data-testid="stChatInput"] textarea { color:var(--text); font-family:'IBM Plex Sans',sans-serif; }
[data-testid="stChatInputSubmitButton"] { background:var(--blue); color:#fff; border-radius:9px; }

/* Sources */
[data-testid="stExpander"] details { border:1px solid var(--rule); border-radius:10px; background:var(--paper); }
[data-testid="stExpander"] summary { padding:.5rem .9rem; }
div[data-testid="stChatMessage"] [data-testid="stExpander"] summary p { font-family:'IBM Plex Sans',sans-serif; font-size:14px; font-weight:600; line-height:1.4; color:var(--ink); }
div[data-testid="stChatMessage"] [data-testid="stExpander"] summary:hover p { color:var(--blue); }
.ev { border-left:3px solid var(--mark); background:var(--mark-tint); border-radius:0 10px 10px 0; padding:12px 16px; margin:0 0 10px; }
.ev-meta { display:flex; align-items:center; gap:8px; font-size:13px; font-weight:600; color:var(--ink); margin-bottom:6px; }
.ev-page { font-weight:500; color:var(--muted); }
.ev-text { font-family:'Newsreader',Georgia,serif; font-size:16px; line-height:1.6; color:var(--text); }
.cite { display:inline-flex; align-items:center; justify-content:center; min-width:18px; height:18px; padding:0 5px; border-radius:5px; background:var(--blue); color:#fff; font:600 11px 'IBM Plex Sans',sans-serif; vertical-align:2px; margin-left:3px; }
.ev-meta .cite { margin-left:0; vertical-align:0; }
mark.hl { background:linear-gradient(transparent 10%, var(--mark) 10%, var(--mark) 92%, transparent 92%); color:inherit; padding:0 2px; }

@media (max-width:860px) {
  .block-container { padding:1.5rem 1rem 7rem; }
  .stApp .landing { grid-template-columns:1fr; gap:32px; }
  .stApp .landing h1 { font-size:40px; }
  .stApp .steps { grid-template-columns:1fr; gap:24px; margin-top:40px; }
}
@media (prefers-reduced-motion:reduce) { .stApp * { transition:none !important; } }
</style>
"""

LANDING = """
<div class="landing">
  <div>
    <h1>Ask questions about your PDFs.</h1>
    <div class="lede">Every answer links back to the pages it came from, so you can check it yourself.</div>
    <div class="start">Upload your PDFs in the sidebar to begin.</div>
  </div>
  <div class="sheet">
    <span class="sheet-tag">Example</span>
    <div class="q">What drove revenue growth last quarter?</div>
    <div class="a">Revenue grew 14% year over year, led by subscription renewals.<span class="cite">1</span></div>
    <div class="ev">
      <div class="ev-meta"><span class="cite">1</span><span>annual-report.pdf</span><span class="ev-page">page 12</span></div>
      <div class="ev-text">Growth was <mark class="hl">driven by subscription renewals, which rose to 91% of eligible accounts</mark>, offsetting softer one-time sales.</div>
    </div>
  </div>
</div>
<div class="steps">
  <div class="step"><div class="step-n">1</div><div class="step-title">Add your PDFs</div><div class="step-text">Upload one or more text-based PDFs from the sidebar.</div></div>
  <div class="step"><div class="step-n">2</div><div class="step-title">Process them</div><div class="step-text">Each page is split into passages that can be searched.</div></div>
  <div class="step"><div class="step-n">3</div><div class="step-title">Ask and verify</div><div class="step-text">Read the answer, then open its sources to check the pages.</div></div>
</div>
"""


def render_html(block, target=st):
    target.markdown(' '.join(l.strip() for l in block.splitlines() if l.strip()), unsafe_allow_html=True)


def paragraphs(text):
    parts = (' '.join(p.split()) for p in re.split(r'\n\s*\n', text or ''))
    return '<br><br>'.join(escape(p) for p in parts if p)


def render_evidence(hits):
    cards = ''.join(
        f'<div class="ev"><div class="ev-meta"><span class="cite">{i}</span>'
        f'<span>{escape(str(h["source"]))}</span><span class="ev-page">page {escape(str(h["page"]))}</span></div>'
        f'<div class="ev-text">{paragraphs(h["text"])}</div></div>'
        for i, h in enumerate(hits, 1)
    )
    st.markdown(cards, unsafe_allow_html=True)


def render_sources(hits):
    with st.expander(f'View sources ({len(hits)})'):
        render_evidence(hits)


render_html(CSS)

# ---------- Sidebar ----------
build_error = None
with st.sidebar:
    render_html('<div class="brand"><div class="brand-mark"></div><div class="brand-name">AskMyPDF</div></div>')
    render_html('<div class="notice"><strong>Privacy.</strong> Retrieved passages are sent to the LLM provider. Use public or synthetic documents only.</div>')
    render_html('<div class="side-label">Documents</div>')
    files = st.file_uploader('PDF files', type=['pdf'], accept_multiple_files=True, label_visibility='collapsed')
    st.caption("Text-based PDFs only. Scanned pages can't be read.")

    if st.button('Process documents', type='primary', disabled=not files):
        for key in ('collection', 'stats', 'docs'):
            st.session_state.pop(key, None)
        st.session_state.messages = []
        try:
            with st.spinner('Reading your PDFs...'):
                page_records = [p for f in files for p in pages(f, f.name)]
                blank = sum(1 for p in page_records if len(p['text']) < 20)
                records = chunks(page_records)
                st.session_state.collection = index(records)
                st.session_state.stats = (len(page_records), len(records))
                st.session_state.docs = [f.name for f in files]
            st.success(f'Processed {len(page_records)} pages into {len(records)} passages.')
            if blank:
                st.warning(f'{blank} of {len(page_records)} pages have no readable text (scanned images?).')
        except Exception as e:
            build_error = e

    whole = None
    k = None
    if 'collection' in st.session_state:
        whole = whole_document(st.session_state.collection)
        render_html('<div class="side-label">Retrieval</div>')
        if whole:
            st.caption('Short document: each question reads the whole PDF.')
        else:
            k = st.slider('Passages per question', 1, 10, 5)
            st.caption('Long document: each question uses the most relevant passages.')
        if st.session_state.get('messages') and st.button('Clear conversation'):
            st.session_state.messages = []

# ---------- Main ----------
if build_error:
    st.error(str(build_error))

if 'collection' not in st.session_state:
    render_html(LANDING)
    st.stop()

kb = st.session_state.collection
messages = st.session_state.setdefault('messages', [])

docs = st.session_state.get('docs', [])
p_count, ch_count = st.session_state.get('stats', (0, 0))
chips = ''.join(f'<span class="doc-chip">{escape(d)}</span>' for d in docs)
render_html(f"""
<div class="strip">
  <div class="strip-docs"><span class="strip-label">Documents</span>{chips}</div>
  <div class="strip-stats"><span><b>{p_count}</b>pages</span><span><b>{ch_count}</b>passages</span></div>
</div>
""")

q = st.chat_input('Ask a question about your documents')

slot = st.empty()
if not messages and not q:
    with slot.container():
        render_html('<div class="ask-title">What would you like to know?</div><div class="ask-sub">Ask in plain language, or start with one of these.</div>')
        for col, text in zip(st.columns(len(SUGGESTIONS)), SUGGESTIONS):
            if col.button(text, key=f'suggest_{text}'):
                q = text
if q:
    slot.empty()

for role, content, sources in messages:
    with st.chat_message(role):
        st.markdown(content)
        if sources:
            render_sources(sources)

if q:
    messages.append(('user', q, []))
    with st.chat_message('user'):
        st.write(q)
    with st.chat_message('assistant'):
        try:
            with st.spinner('Searching your documents...'):
                hits = whole or retrieve(kb, q, k)
                result = answer(q, hits)
            st.markdown(result)
            render_sources(hits)
            messages.append(('assistant', result, hits))
        except Exception as e:
            st.error(str(e))