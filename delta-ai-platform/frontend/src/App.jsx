import { useEffect, useMemo, useRef, useState } from "react";
import {
  Activity, ArrowDown, ArrowUpLeft, BookOpen, Cpu, FileSearch, Globe2,
  Menu, MessageSquare, Plus, Search, Send, Shield, ShieldCheck, Sparkles,
  Terminal, X, Zap
} from "lucide-react";

const TEXT = {
  ar: {
    nav:"مساحة العمل", chat:"المساعد الأمني", knowledge:"قاعدة المعرفة", local:"يعمل محلياً", terminal:"طرفية التنفيذ", terminalOffline:"جسر الطرفية غير متصل", terminalInfo:"لن يتم عرض أو تنفيذ أوامر تجريبية. ستظهر هنا أوامر Ubuntu ومخرجاتها الفعلية بعد ربط جسر Delta Terminal الآمن.", terminalWaiting:"بانتظار ربط الطرفية", terminalConnected:"جسر الطرفية المحلي متصل", terminalCommandLabel:"أمر Ubuntu", terminalCommandPlaceholder:"اكتب أمر Ubuntu ثم اضغط Enter للتنفيذ...", terminalPropose:"تنفيذ الأمر", terminalApprove:"موافقة وتنفيذ", terminalReject:"رفض", terminalPending:"بانتظار موافقتك", terminalRunning:"قيد التنفيذ", terminalCompleted:"اكتمل التنفيذ", terminalFailed:"فشل التنفيذ", terminalRejected:"تم رفض الأمر", terminalTimedOut:"انتهت مهلة التنفيذ", terminalStop:"إيقاف", terminalOutput:"المخرجات الفعلية", terminalPlannerNote:"محرك اللغة غير مهيأ بعد؛ أدخل أمر Ubuntu مباشراً. اضغط Enter للتنفيذ أو Shift + Enter لسطر جديد.", terminalNoOutput:"لا توجد مخرجات بعد", terminalError:"تعذر الاتصال بجسر الطرفية المحلي.", terminalScreenReady:"الجلسة المحلية جاهزة", terminalScreenOffline:"جسر الطرفية غير متصل", terminalNoCommands:"لا توجد أوامر بعد.", terminalEnterHint:"اكتب أمراً في الأسفل وستظهر النتيجة هنا.", terminalRunningLine:"قيد التنفيذ · الأمر يعمل الآن", terminalCompletedLine:"اكتمل التنفيذ", terminalTimedOutLine:"انتهت مهلة التنفيذ", terminalFailedLine:"فشل التنفيذ", terminalWaitingOutput:"بانتظار مخرجات العملية...", terminalEmptyOutput:"انتهت العملية دون مخرجات.", terminalBridgeHelp:"الطرفية غير متصلة. حدّث المشروع وأعد تشغيل الخادم ثم حدّث الصفحة.",
    title:"مرحباً بك في Delta AI", subtitle:"مساحة عملك المحلية للمعرفة والتحليل الأمني.",
    ask:"ما الذي تريد استكشافه اليوم؟", placeholder:"اكتب سؤالك عن الأمن السيبراني...", send:"إرسال",
    suggestions:["ما هو حقن SQL وكيف أحمي تطبيقي؟","اشرح مثلث أمن المعلومات CIA","كيف أستخدم Nmap ضمن نطاق مصرح؟","ما أفضل طريقة لتخزين كلمات المرور؟"],
    status:"حالة النظام", backend:"النواة المحلية", database:"قاعدة البيانات", searchEngine:"محرك البحث",
    languageModel:"نموذج اللغة", connected:"متصل", notReady:"غير متصل", notConfigured:"لم يُربط بعد",
    localCore:"النواة تعمل على جهازك. لا حاجة إلى API خارجي للبحث المحلي.",
    responseNotice:"يعرض Delta AI حالياً نتائج من قاعدة المعرفة المحلية؛ لم يتم ربط نموذج لغوي توليدي بعد.",
    source:"مصدر المعرفة", results:"نتائج محلية", searchPlaceholder:"ابحث في قاعدة المعرفة...",
    knowledgeDesc:"ابحث في المواد الأمنية المخزنة محلياً على جهازك.", modelNote:"محرك اللغة المحلي قيد التطوير",
    footer:"Delta AI · مستقل ومحلي أولاً", install:"تثبيت التطبيق", menu:"القائمة", close:"إغلاق",
    newChat:"محادثة جديدة", thinking:"أبحث في قاعدة المعرفة المحلية...", sources:"المراجع المحلية",
    assistant:"Delta AI", you:"أنت", error:"تعذر الاتصال بالنواة المحلية. تأكد من تشغيل خدمة Delta AI.",
    security:"الأمن السيبراني", private:"بياناتك تبقى على جهازك", version:"الإصدار الأول",
    online:"واجهة التطبيق جاهزة", offline:"أنت غير متصل. البحث يحتاج إلى النواة المحلية.",
    noResults:"لم أجد معلومات مطابقة في قاعدة المعرفة المحلية بعد. جرّب كلمات أكثر تحديداً.",
    found:"وجدت مواد ذات صلة في قاعدة المعرفة المحلية. هذه نتائج استرجاع وليست إجابة مولّدة.",
    docs:"مادة", empty:"لا توجد نتائج لعرضها", 
  },
  en: {
    nav:"Workspace", chat:"Security assistant", knowledge:"Knowledge base", local:"Local mode", terminal:"Execution terminal", terminalOffline:"Terminal bridge disconnected", terminalInfo:"No simulated commands are shown or executed. Real Ubuntu commands and output will appear here after the secure Delta Terminal Bridge is connected.", terminalWaiting:"Waiting for terminal connection", terminalConnected:"Local terminal bridge connected", terminalCommandLabel:"Ubuntu command", terminalCommandPlaceholder:"Enter a Ubuntu command and press Enter to run...", terminalPropose:"Run command", terminalApprove:"Run", terminalReject:"Reject", terminalPending:"Queued to run", terminalRunning:"Running", terminalCompleted:"Execution completed", terminalFailed:"Execution failed", terminalRejected:"Command rejected", terminalTimedOut:"Execution timed out", terminalStop:"Stop", terminalOutput:"Real command output", terminalPlannerNote:"The language engine is not configured yet; enter a Ubuntu shell command. Press Enter to run or Shift + Enter for a new line.", terminalNoOutput:"No output yet", terminalError:"Could not connect to the local terminal bridge.", terminalScreenReady:"Local session ready", terminalScreenOffline:"Terminal bridge disconnected", terminalNoCommands:"No commands yet.", terminalEnterHint:"Enter a command below and its output will appear here.", terminalRunningLine:"RUNNING · command in progress", terminalCompletedLine:"COMPLETED", terminalTimedOutLine:"TIMED OUT", terminalFailedLine:"FAILED", terminalWaitingOutput:"Waiting for process output...", terminalEmptyOutput:"Process returned no output.", terminalBridgeHelp:"Terminal bridge is offline. Update the project, restart the backend, then reload this page.",
    title:"Welcome to Delta AI", subtitle:"Your local workspace for cybersecurity knowledge and analysis.",
    ask:"What would you like to explore today?", placeholder:"Ask a cybersecurity question...", send:"Send",
    suggestions:["What is SQL injection and how do I prevent it?","Explain the CIA triad","How do I use Nmap within an authorized scope?","What is the safest way to store passwords?"],
    status:"System status", backend:"Local core", database:"Database", searchEngine:"Search engine",
    languageModel:"Language model", connected:"Connected", notReady:"Not connected", notConfigured:"Not connected yet",
    localCore:"The core runs on your device. No external API is needed for local search.",
    responseNotice:"Delta AI currently retrieves local knowledge. No generative language model is connected yet.",
    source:"Knowledge source", results:"Local results", searchPlaceholder:"Search the knowledge base...",
    knowledgeDesc:"Search cybersecurity material stored locally on your device.", modelNote:"The local language engine is under development",
    footer:"Delta AI · Independent and local-first", install:"Install app", menu:"Menu", close:"Close",
    newChat:"New chat", thinking:"Searching local knowledge...", sources:"Local references",
    assistant:"Delta AI", you:"You", error:"Could not connect to the local core. Make sure the Delta AI service is running.",
    security:"Cybersecurity", private:"Your data stays on this device", version:"First release",
    online:"Application shell is ready", offline:"You are offline. Search needs the local core.",
    noResults:"No matching local knowledge was found. Try more specific terms.",
    found:"I found relevant material in the local knowledge base. These are retrieved results, not a generated answer.",
    docs:"documents", empty:"No results to display", 
  }
};

const INITIAL_HEALTH = {
  status:"checking", storage:"sqlite", knowledge_search:"checking",
  knowledge_documents:0, language_engine:"not-configured"
};

function Brand({ compact = false }) {
  return <div className={compact ? "brand brand-compact" : "brand"}>
    <span className="brand-mark"><Shield size={21}/><i/></span>
    {!compact && <span className="brand-name">DELTA<span>AI</span></span>}
  </div>;
}
function Dot({ ok }) { return <span className={ok ? "status-dot is-ok" : "status-dot"}/>; }

function TerminalPanel({ t }) {
  const [token, setToken] = useState("");
  const [items, setItems] = useState([]);
  const [command, setCommand] = useState("");
  const [connected, setConnected] = useState(false);
  const [busy, setBusy] = useState(false);
  const [connectionError, setConnectionError] = useState("");
  const [actionError, setActionError] = useState("");
  const screenRef = useRef(null);

  async function api(path, options = {}) {
    const response = await fetch("/api/v1/terminal" + path, {
      ...options,
      headers: {
        "X-Delta-Client": "delta-ai-ui",
        ...(token ? {Authorization: "Bearer " + token} : {}),
        ...(options.body ? {"Content-Type": "application/json"} : {}),
        ...(options.headers || {})
      }
    });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(data.detail || (t.terminalError + " (HTTP " + response.status + ")"));
    return data;
  }

  async function refresh() {
    if (!token) return;
    try {
      const data = await api("/state", {method: "POST"});
      setItems(data.items || []);
      setConnected(data.connected === true);
      setConnectionError("");
    } catch (err) {
      setConnected(false);
      setConnectionError(err.message || t.terminalError);
    }
  }

  useEffect(() => {
    let active = true;
    fetch("/api/v1/terminal/bootstrap", {
      method: "POST",
      headers: {"X-Delta-Client": "delta-ai-ui"}
    }).then(async (response) => {
      const data = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(data.detail || (t.terminalError + " (HTTP " + response.status + ")"));
      if (active) { setToken(data.token); setConnectionError(""); }
    }).catch((err) => {
      if (active) setConnectionError(err.message || t.terminalError);
    });
    return () => { active = false; };
  }, []);

  useEffect(() => {
    if (!token) return undefined;
    refresh();
    const timer = window.setInterval(refresh, 900);
    return () => window.clearInterval(timer);
  }, [token]);

  async function propose(event) {
    event.preventDefault();
    if (!command.trim() || busy || !connected) return;
    setBusy(true); setActionError("");
    try {
      const started = await api("/execute", {method: "POST", body: JSON.stringify({command})});
      setCommand("");
      setItems((current) => [...current.filter((item) => item.id !== started.id), started].slice(-20));
      await refresh();
    } catch (err) {
      setActionError("Execution request failed: " + (err.message || t.terminalError));
    } finally { setBusy(false); }
  }

  async function stop() {
    setBusy(true); setActionError("");
    try { await api("/stop", {method: "POST"}); await refresh(); }
    catch (err) { setActionError(err.message || t.terminalError); }
    finally { setBusy(false); }
  }

  const recent = items.slice(-3).reverse();
  const active = items.find((item) => ["starting", "running", "stopping"].includes(item.status));
  const statusText = !connected ? t.terminalWaiting : active ? t.terminalRunning : t.terminalConnected;
  const statusClass = !connected ? "offline" : active ? "running" : "online";

  useEffect(() => {
    const screen = screenRef.current;
    if (screen) screen.scrollTop = screen.scrollHeight;
  }, [items, connectionError, actionError]);

  return <section className="terminal-panel" aria-label={t.terminal}>
    <div className="terminal-panel-header">
      <div className="terminal-heading"><Terminal size={16}/><strong>{t.terminal}</strong></div>
      <span className={"terminal-connection " + statusClass}><i/>{statusText}</span>
    </div>
    <div ref={screenRef} className="terminal-screen" role="log" aria-live="polite" aria-relevant="additions text">
      <div className="terminal-line terminal-muted">DELTA TERMINAL · UBUNTU LOCAL SHELL</div>
      <div className={"terminal-line " + (connected ? "terminal-success" : "terminal-warning")}>{connected ? t.terminalScreenReady : t.terminalScreenOffline}</div>
      {recent.length === 0 && <div className="terminal-empty">
        <div className="terminal-line terminal-muted">{t.terminalNoCommands}</div>
        <div className="terminal-line terminal-muted">{t.terminalEnterHint}</div>
      </div>}
      {recent.map((item) => <div className="terminal-record" key={item.id}>
        <div className="terminal-record-command"><span className="terminal-dollar">$</span> {item.command}</div>
        <div className="terminal-record-status">{["running", "starting", "stopping"].includes(item.status) ? t.terminalRunningLine : item.status === "completed" ? t.terminalCompletedLine + " · exit " + item.exit_code : item.status === "timed_out" ? t.terminalTimedOutLine : t.terminalFailedLine + " · exit " + item.exit_code}</div>
        {["running", "starting"].includes(item.status) && <button type="button" className="terminal-stop" disabled={busy} onClick={stop}>{t.terminalStop}</button>}
        <pre className="terminal-output">{item.output || (["running", "starting"].includes(item.status) ? t.terminalWaitingOutput : t.terminalEmptyOutput)}</pre>
      </div>)}
      {connectionError && <div className="terminal-error-line"><span>!</span> {connectionError}</div>}{actionError && <div className="terminal-error-line"><span>!</span> {actionError}</div>}
      <div className="terminal-ready-prompt"><span>$</span><b aria-hidden="true">_</b></div>
    </div>
    <form className="terminal-command-form" onSubmit={propose}>
      <label htmlFor="delta-terminal-command">{t.terminalCommandLabel}</label>
      <div className="terminal-input-row">
        <span className="terminal-input-dollar" aria-hidden="true">$</span>
        <textarea id="delta-terminal-command" rows={2} value={command} onChange={(event) => setCommand(event.target.value)} onKeyDown={(event) => {if(event.key === "Enter" && !event.shiftKey){event.preventDefault();event.currentTarget.form?.requestSubmit();}}} placeholder={t.terminalCommandPlaceholder} disabled={busy} autoCapitalize="off" autoCorrect="off" spellCheck={false} enterKeyHint="send" aria-describedby="delta-terminal-input-help"/>
      </div>
      <p id="delta-terminal-input-help" className="terminal-input-help">{connected ? t.terminalPlannerNote : (connectionError || t.terminalBridgeHelp)}</p>
      <button type="submit" disabled={!connected || busy || !command.trim()}>{t.terminalPropose}</button>
    </form>
  </section>;
}

function Message({ item, t, lang }) {
  return <article className={"message-row " + (item.role === "user" ? "message-user" : "message-assistant")}>
    <div className="message-avatar">{item.role === "user" ? "U" : <Shield size={17}/>}</div>
    <div className="message-content">
      <div className="message-meta"><strong>{item.role === "user" ? t.you : t.assistant}</strong><span>{new Date(item.time).toLocaleTimeString(lang, {hour:"2-digit",minute:"2-digit"})}</span></div>
      <div className="message-text">{item.text}</div>
      {item.sources && item.sources.length > 0 && <div className="source-list">
        <div className="source-heading"><BookOpen size={14}/>{t.sources}</div>
        {item.sources.map((source) => <div className="source-card" key={source.id}>
          <strong>{source.title}</strong><p>{source.content}</p><small>{source.source || t.source}</small>
        </div>)}
      </div>}
    </div>
  </article>;
}

export default function App() {
  const [lang, setLang] = useState(() => localStorage.getItem("delta-ai-language") || "ar");
  const [page, setPage] = useState("chat");
  const [health, setHealth] = useState(INITIAL_HEALTH);
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [mobileOpen, setMobileOpen] = useState(false);
  const [installEvent, setInstallEvent] = useState(null);
  const inputRef = useRef(null);
  const endRef = useRef(null);
  const t = TEXT[lang] || TEXT.ar;
  const dir = lang === "ar" ? "rtl" : "ltr";
  const documentCount = useMemo(() => Number(health.knowledge_documents || 0), [health.knowledge_documents]);

  useEffect(() => {
    document.documentElement.lang = lang;
    document.documentElement.dir = dir;
    localStorage.setItem("delta-ai-language", lang);
  }, [lang, dir]);

  useEffect(() => {
    let active = true;
    async function loadHealth() {
      try {
        const response = await fetch("/api/v1/health", {headers:{Accept:"application/json"}});
        if (!response.ok) throw new Error("health");
        const data = await response.json();
        if (active) setHealth({...INITIAL_HEALTH, ...data, status:"ok"});
      } catch {
        if (active) setHealth({...INITIAL_HEALTH, status:"offline"});
      }
    }
    loadHealth();
    const timer = window.setInterval(loadHealth, 30000);
    return () => { active = false; window.clearInterval(timer); };
  }, []);

  useEffect(() => {
    const onPrompt = (event) => { event.preventDefault(); setInstallEvent(event); };
    window.addEventListener("beforeinstallprompt", onPrompt);
    return () => window.removeEventListener("beforeinstallprompt", onPrompt);
  }, []);

  useEffect(() => { endRef.current?.scrollIntoView({behavior:"smooth",block:"end"}); }, [messages,busy]);

  async function installApp() {
    if (!installEvent) return;
    await installEvent.prompt();
    setInstallEvent(null);
  }

  function startNewChat() {
    setMessages([]); setInput(""); setError(""); setPage("chat"); setMobileOpen(false);
    inputRef.current?.focus();
  }

  async function sendMessage(value = input) {
    const message = value.trim();
    if (!message || busy) return;
    setMessages((items) => [...items,{role:"user",text:message,time:Date.now()}]);
    setInput(""); setError(""); setBusy(true);
    try {
      const response = await fetch("/api/v1/chat", {
        method:"POST", headers:{"Content-Type":"application/json",Accept:"application/json"},
        body:JSON.stringify({message})
      });
      if (!response.ok) throw new Error("chat");
      const data = await response.json();
      setMessages((items) => [...items,{
        role:"assistant",text:data.reply,sources:data.sources || [],time:Date.now()
      }]);
    } catch {
      setError(t.error);
    } finally { setBusy(false); }
  }

  function searchKnowledge(value) {
    const query = value.trim();
    if (!query) return;
    setPage("knowledge"); setMobileOpen(false); sendMessage(query);
  }

  const navItems = [
    {id:"chat",label:t.chat,Icon:MessageSquare},
    {id:"knowledge",label:t.knowledge,Icon:BookOpen}
  ];

  return <div className="app-shell" dir={dir}>
    {mobileOpen && <button className="drawer-backdrop" onClick={() => setMobileOpen(false)} aria-label={t.close}/>}
    <aside className={"sidebar" + (mobileOpen ? " sidebar-open" : "")}>
      <div className="sidebar-top"><Brand/><button className="icon-button mobile-close" onClick={() => setMobileOpen(false)} aria-label={t.close}><X size={19}/></button></div>
      <div className="workspace-label">{t.nav}</div>
      <button className="new-chat-button" onClick={startNewChat}><Plus size={17}/>{t.newChat}</button>
      <nav className="nav-list" aria-label={t.nav}>
        {navItems.map(({id,label,Icon}) => <button key={id} className={"nav-item" + (page === id ? " active" : "")} onClick={() => {setPage(id);setMobileOpen(false);}}>
          <Icon size={18}/><span>{label}</span>{id === "knowledge" && <span className="nav-count">{documentCount}</span>}
        </button>)}
      </nav>
      <div className="sidebar-spacer"/>
      <div className="sidebar-status">
        <div className="sidebar-status-title"><span>{t.status}</span><Dot ok={health.status === "ok"}/></div>
        <div className="sidebar-status-row"><span>{t.backend}</span><strong>{health.status === "ok" ? t.connected : t.notReady}</strong></div>
        <div className="sidebar-status-row"><span>{t.database}</span><strong>{health.storage === "sqlite" ? "SQLite" : "—"}</strong></div>
        <div className="sidebar-status-row"><span>{t.searchEngine}</span><strong>{health.knowledge_search === "fts5" ? "FTS5" : health.knowledge_search}</strong></div>
        <div className="sidebar-status-row"><span>{t.languageModel}</span><strong>{t.notConfigured}</strong></div>
      </div>
      <div className="sidebar-bottom"><span><ShieldCheck size={15}/>{t.private}</span><small>{t.version}</small></div>
    </aside>

    <main className="main-panel">
      <header className="topbar">
        <div className="topbar-leading">
          <button className="icon-button menu-toggle" onClick={() => setMobileOpen(true)} aria-label={t.menu}><Menu size={20}/></button>
          <div className="breadcrumb"><span>{t.nav}</span><ArrowUpLeft size={13}/><strong>{page === "chat" ? t.chat : t.knowledge}</strong></div>
        </div>
        <div className="topbar-actions">
          <div className={"connection-pill" + (health.status === "ok" ? " connected" : "")}><Dot ok={health.status === "ok"}/><span>{health.status === "ok" ? t.local : t.notReady}</span></div>
          <button className="language-button" onClick={() => setLang(lang === "ar" ? "en" : "ar")} aria-label={lang === "ar" ? "Switch to English" : "التبديل للعربية"}><Globe2 size={16}/><span>{lang === "ar" ? "EN" : "ع"}</span></button>
          {installEvent && <button className="install-button" onClick={installApp}><ArrowDown size={15}/>{t.install}</button>}
        </div>
      </header>

      <TerminalPanel t={t}/>      <section className="content-scroll">
        {page === "chat" ? <div className="chat-page">
          {messages.length === 0 ? <div className="welcome-panel">
            <div className="welcome-eyebrow"><Sparkles size={15}/>{t.security}<span className="eyebrow-line"/></div>
            <div className="welcome-symbol"><Brand compact/></div>
            <h1>{t.title}</h1><p>{t.subtitle}</p>
            <div className="welcome-prompt">{t.ask}</div>
            <div className="suggestion-grid">{t.suggestions.map((suggestion,index) => <button className="suggestion-card" key={suggestion} onClick={() => sendMessage(suggestion)}>
              <span className="suggestion-icon">{index === 0 ? <ShieldCheck/> : index === 1 ? <Activity/> : index === 2 ? <Terminal/> : <Cpu/>}</span>
              <span>{suggestion}</span><ArrowUpLeft size={15} className="suggestion-arrow"/>
            </button>)}</div>
            <div className="welcome-footnote"><span><Zap size={14}/>{t.localCore}</span><span><Cpu size={14}/>{t.modelNote}</span></div>
          </div> : <div className="conversation-view">
            <div className="conversation-header"><div><span className="eyebrow">{t.security}</span><h1>{t.chat}</h1></div><button className="subtle-button" onClick={startNewChat}><Plus size={15}/>{t.newChat}</button></div>
            {messages.map((item,index) => <Message key={index} item={item} t={t} lang={lang}/>)}
            {busy && <div className="typing-row"><span/><span/><span/>{t.thinking}</div>}
            {error && <div className="error-banner" role="alert">{error}</div>}
            <div ref={endRef}/>
          </div>}
          {messages.length === 0 && error && <div className="error-banner" role="alert">{error}</div>}
          <div className="composer-wrap">
            <form className="composer" onSubmit={(event) => {event.preventDefault();sendMessage();}}>
              <textarea ref={inputRef} value={input} onChange={(event) => setInput(event.target.value)} onKeyDown={(event) => {if(event.key === "Enter" && !event.shiftKey){event.preventDefault();sendMessage();}}} placeholder={t.placeholder} rows={1} aria-label={t.placeholder}/>
              <button className="send-button" type="submit" disabled={!input.trim() || busy} aria-label={t.send}><Send size={18}/></button>
            </form>
            <div className="composer-caption"><span>{t.responseNotice}</span><span>Shift + Enter</span></div>
          </div>
        </div> : <div className="knowledge-page">
          <div className="page-heading"><span className="eyebrow">{t.security}</span><h1>{t.knowledge}</h1><p>{t.knowledgeDesc}</p></div>
          <form className="knowledge-search" onSubmit={(event) => {event.preventDefault();searchKnowledge(input);}}>
            <Search size={19}/><input value={input} onChange={(event) => setInput(event.target.value)} placeholder={t.searchPlaceholder}/><button type="submit"><Search size={16}/>{t.send}</button>
          </form>
          <div className="knowledge-metrics">
            <div><BookOpen/><strong>{documentCount}</strong><span>{t.database}</span></div>
            <div><FileSearch/><strong>{health.knowledge_search === "fts5" ? "FTS5" : "LIKE"}</strong><span>{t.searchEngine}</span></div>
            <div><Cpu/><strong>Local</strong><span>{t.languageModel}</span></div>
          </div>
          <div className="knowledge-note"><ShieldCheck size={18}/><span>{t.localCore}</span></div>
          {messages.filter((item) => item.role === "assistant" && item.sources && item.sources.length).slice(-1).map((item,index) => <div className="knowledge-results" key={index}>
            <h2>{t.results}</h2>{item.sources.map((source) => <article className="knowledge-result" key={source.id}><div><BookOpen size={16}/><strong>{source.title}</strong></div><p>{source.content}</p><small>{source.source || t.source}</small></article>)}
          </div>)}
          {messages.length > 0 && messages[messages.length-1].role === "assistant" && (!messages[messages.length-1].sources || !messages[messages.length-1].sources.length) && <div className="knowledge-note">{t.noResults}</div>}
        </div>}
      </section>
      <footer className="app-footer"><span>{t.footer}</span><span><Dot ok={health.status === "ok"}/>{health.status === "ok" ? t.online : t.offline}</span></footer>
    </main>
  </div>;
}
