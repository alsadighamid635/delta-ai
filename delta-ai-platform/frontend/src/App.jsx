import { useEffect, useMemo, useRef, useState } from "react";
import TerminalPanel from "./TerminalPanel.jsx";
import {
  Activity, ArrowDown, ArrowUpLeft, BookOpen, Cpu, FileSearch, Globe2,
  Menu, MessageSquare, Plus, Search, Send, Shield, ShieldCheck, Sparkles,
  Terminal, X, Zap
} from "lucide-react";

const TEXT = {
  ar: {
    nav:"مساحة العمل", chat:"المساعد الأمني", knowledge:"قاعدة المعرفة", local:"يعمل محلياً", terminal:"طرفية التنفيذ", terminalOffline:"جسر الطرفية غير متصل", terminalInfo:"لن يتم عرض أو تنفيذ أوامر تجريبية. ستظهر هنا أوامر Ubuntu ومخرجاتها الفعلية بعد ربط جسر Delta Terminal الآمن.", terminalWaiting:"بانتظار ربط الطرفية", terminalConnected:"جسر الطرفية المحلي متصل", terminalCommandLabel:"أمر Ubuntu", terminalCommandPlaceholder:"اكتب أمر Ubuntu ثم اضغط Enter للتنفيذ...", terminalPropose:"تنفيذ الأمر", terminalApprove:"موافقة وتنفيذ", terminalReject:"رفض", terminalPending:"بانتظار موافقتك", terminalRunning:"قيد التنفيذ", terminalCompleted:"اكتمل التنفيذ", terminalFailed:"فشل التنفيذ", terminalRejected:"تم رفض الأمر", terminalTimedOut:"انتهت مهلة التنفيذ", terminalStop:"إيقاف", terminalOutput:"المخرجات الفعلية", terminalPlannerNote:"محرك اللغة غير مهيأ بعد؛ أدخل أمر Ubuntu مباشراً. اضغط Enter للتنفيذ أو Shift + Enter لسطر جديد.", terminalNoOutput:"لا توجد مخرجات بعد", terminalError:"تعذر الاتصال بجسر الطرفية المحلي.", terminalScreenReady:"الجلسة المحلية جاهزة", terminalScreenOffline:"جسر الطرفية غير متصل", terminalNoCommands:"لا توجد أوامر بعد.", terminalEnterHint:"اكتب أمراً في الأسفل وستظهر النتيجة هنا.", terminalRunningLine:"قيد التنفيذ · الأمر يعمل الآن", terminalCompletedLine:"اكتمل التنفيذ", terminalTimedOutLine:"انتهت مهلة التنفيذ", terminalFailedLine:"فشل التنفيذ", terminalWaitingOutput:"بانتظار مخرجات العملية...", terminalEmptyOutput:"انتهت العملية دون مخرجات.", terminalBridgeHelp:"الطرفية غير متصلة. حدّث المشروع وأعد تشغيل الخادم ثم حدّث الصفحة.",
    title:"مرحباً بك في Delta AI", subtitle:"مساحة عملك المحلية للمعرفة والتحليل الأمني.",
    ask:"كيف يمكنني مساعدتك؟", placeholder:"اكتب رسالة...", send:"إرسال",
    suggestions:["ما هو حقن SQL وكيف أحمي تطبيقي؟","اشرح مثلث أمن المعلومات CIA","كيف أستخدم Nmap ضمن نطاق مصرح؟","ما أفضل طريقة لتخزين كلمات المرور؟"],
    status:"حالة النظام", backend:"النواة المحلية", database:"قاعدة البيانات", searchEngine:"محرك البحث",
    languageModel:"نموذج اللغة", connected:"متصل", notReady:"غير متصل", notConfigured:"لم يُربط بعد",
    localCore:"النواة تعمل على جهازك. لا حاجة إلى API خارجي للبحث المحلي.",
    responseNotice:"يعرض Delta AI حالياً نتائج من قاعدة المعرفة المحلية؛ لم يتم ربط نموذج لغوي توليدي بعد.",
    source:"مصدر المعرفة", results:"نتائج محلية", searchPlaceholder:"ابحث في قاعدة المعرفة...",
    knowledgeDesc:"ابحث في المواد الأمنية المخزنة محلياً على جهازك.", modelNote:"محرك اللغة المحلي قيد التطوير",
    footer:"Delta AI · مستقل ومحلي أولاً", install:"تثبيت التطبيق", menu:"القائمة", close:"إغلاق",
    newChat:"محادثة جديدة", thinking:"أبحث في قاعدة المعرفة المحلية...", sources:"المراجع المحلية",
    commandProposalTitle:"الأمر المقترح من النموذج",
    commandProposalHint:"لن يتم تنفيذ هذا الأمر إلا بعد موافقتك الصريحة.",
    commandApprove:"موافقة وتنفيذ",
    commandReject:"رفض الأمر",
    commandApproved:"تمت الموافقة وإرسال الأمر إلى الطرفية. ستظهر المخرجات في شاشة الطرفية.",
    commandRejected:"تم رفض الاقتراح ولم يُنفذ الأمر.",
    commandTerminalConnecting:"الطرفية غير جاهزة بعد. افتح تبويب الطرفية وانتظر اكتمال الاتصال.",
    commandPending:"بانتظار موافقتك",
    commandApproving:"جارٍ إرسال الأمر إلى الطرفية...",
    commandFailed:"تعذر تنفيذ الموافقة. يمكنك المحاولة مجدداً.",
    commandTerminalReady:"الطرفية متصلة وجاهزة.",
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
    ask:"How can I help?", placeholder:"Message Delta AI...", send:"Send",
    suggestions:["What is SQL injection and how do I prevent it?","Explain the CIA triad","How do I use Nmap within an authorized scope?","What is the safest way to store passwords?"],
    status:"System status", backend:"Local core", database:"Database", searchEngine:"Search engine",
    languageModel:"Language model", connected:"Connected", notReady:"Not connected", notConfigured:"Not connected yet",
    localCore:"The core runs on your device. No external API is needed for local search.",
    responseNotice:"Delta AI currently retrieves local knowledge. No generative language model is connected yet.",
    source:"Knowledge source", results:"Local results", searchPlaceholder:"Search the knowledge base...",
    knowledgeDesc:"Search cybersecurity material stored locally on your device.", modelNote:"The local language engine is under development",
    footer:"Delta AI · Independent and local-first", install:"Install app", menu:"Menu", close:"Close",
    newChat:"New chat", thinking:"Searching local knowledge...", sources:"Local references",
    commandProposalTitle:"Model command proposal",
    commandProposalHint:"This command will not run until you explicitly approve it.",
    commandApprove:"Approve and run",
    commandReject:"Reject command",
    commandApproved:"Approved. The command was sent to the terminal; its output is visible in the terminal panel.",
    commandRejected:"The proposal was rejected. Nothing was executed.",
    commandTerminalConnecting:"The terminal is not ready. Open the terminal tab and wait for it to connect.",
    commandPending:"Awaiting your approval",
    commandApproving:"Sending command to terminal...",
    commandFailed:"Approval failed. You can try again.",
    commandTerminalReady:"Terminal connected and ready.",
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

function Message({ item, t, lang, onApprove, onReject, terminalReady }) {
  const proposal = item.commandProposal;
  const status = proposal?.status || "pending";
  return <article className={"message-row " + (item.role === "user" ? "message-user" : "message-assistant")}>
    <div className="message-avatar">{item.role === "user" ? "U" : <Shield size={17}/>}</div>
    <div className="message-content">
      <div className="message-meta"><strong>{item.role === "user" ? t.you : t.assistant}</strong><span>{new Date(item.time).toLocaleTimeString(lang, {hour:"2-digit",minute:"2-digit"})}</span></div>
      <div className="message-text">{item.text}</div>
      {proposal && <section className={"command-proposal command-proposal-" + status} aria-label={t.commandProposalTitle}>
        <div className="command-proposal-heading"><strong>{t.commandProposalTitle}</strong><span>{Math.round(proposal.confidence * 100)}%</span></div>
        <p>{proposal.description}</p>
        <pre dir="ltr"><code>{proposal.command}</code></pre>
        <div className="command-proposal-hint">{t.commandProposalHint}</div>
        {status === "pending" && <div className="command-proposal-actions">
          <button type="button" onClick={() => onApprove(proposal.id)} disabled={!terminalReady}>{terminalReady ? t.commandApprove : t.terminalWaiting}</button>
          <button type="button" className="command-reject-button" onClick={() => onReject(proposal.id)}>{t.commandReject}</button>
        </div>}
        {status === "approving" && <div className="command-proposal-status">{t.commandApproving}</div>}
        {status === "approved" && <div className="command-proposal-status">{t.commandApproved}</div>}
        {status === "rejected" && <div className="command-proposal-status">{t.commandRejected}</div>}
        {status === "failed" && <div className="command-proposal-status command-proposal-error">{t.commandFailed}</div>}
      </section>}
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
  const [terminalSession, setTerminalSession] = useState(null);
  const [activeExecution, setActiveExecution] = useState(null);
  const [lastTaskReport, setLastTaskReport] = useState(null);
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
        role:"assistant",text:data.reply,sources:data.sources || [],commandProposal:data.command_proposal ? {...data.command_proposal,status:"pending"} : null,time:Date.now()
      }]);
    } catch {
      setError(t.error);
    } finally { setBusy(false); }
  }

  function handleTerminalSessionChange(connection) {
    setTerminalSession(connection);
  }

  function handleTaskComplete(report) {
    setLastTaskReport(report);
    setActiveExecution(null);
  }

  function updateProposalStatus(proposalId, status) {
    setMessages((items) => items.map((item) => item.commandProposal?.id === proposalId
      ? {...item, commandProposal:{...item.commandProposal,status}}
      : item));
  }

  async function approveCommand(proposalId) {
    if (!terminalSession?.connected || !terminalSession?.token || !terminalSession?.sessionId) {
      setError(t.commandTerminalConnecting);
      setPage("terminal");
      return;
    }
    setError("");
    updateProposalStatus(proposalId, "approving");
    const selectedProposal = messages.find((item) => item.commandProposal?.id === proposalId)?.commandProposal;
    if (selectedProposal) {
      setLastTaskReport(null);
      setActiveExecution({id:proposalId,command:selectedProposal.command,intent:selectedProposal.intent,description:selectedProposal.description});
    }
    try {
      const response = await fetch("/api/v1/agent/approve", {
        method:"POST",
        headers:{
          "Content-Type":"application/json",
          "X-Delta-Client":"delta-ai-ui",
          Authorization:"Bearer " + terminalSession.token
        },
        body:JSON.stringify({proposal_id:proposalId,session_id:terminalSession.sessionId})
      });
      const data = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(data.detail || t.commandFailed);
      setMessages((items) => [...items.map((item) => item.commandProposal?.id === proposalId
        ? {...item, commandProposal:{...item.commandProposal,status:"approved"}}
        : item), {role:"assistant",text:t.commandApproved + "\n" + data.command,time:Date.now()}]);
      setPage("terminal");
    } catch (err) {
      setActiveExecution(null);
      updateProposalStatus(proposalId, "failed");
      setError(err.message || t.commandFailed);
    }
  }

  async function rejectCommand(proposalId) {
    updateProposalStatus(proposalId, "rejected");
    if (!terminalSession?.token) return;
    try {
      await fetch("/api/v1/agent/reject", {
        method:"POST",
        headers:{
          "Content-Type":"application/json",
          "X-Delta-Client":"delta-ai-ui",
          Authorization:"Bearer " + terminalSession.token
        },
        body:JSON.stringify({proposal_id:proposalId})
      });
    } catch {
      // Rejection remains local in the UI; server-side proposals expire automatically.
    }
  }

  function searchKnowledge(value) {
    const query = value.trim();
    if (!query) return;
    setPage("knowledge"); setMobileOpen(false); sendMessage(query);
  }

  const navItems = [
    {id:"chat",label:t.chat,Icon:MessageSquare},
    {id:"knowledge",label:t.knowledge,Icon:BookOpen},
    {id:"terminal",label:t.terminal,Icon:Terminal}
  ];

  return <div className="app-shell" dir={dir}>
    {mobileOpen && <button className="drawer-backdrop" onClick={() => setMobileOpen(false)} aria-label={t.close}/>}
    <aside className={"sidebar" + (mobileOpen ? " sidebar-open" : "")}>
      <div className="sidebar-top"><Brand/><button className="icon-button mobile-close" onClick={() => setMobileOpen(false)} aria-label={t.close}><X size={19}/></button></div>
      <button className="new-chat-button" onClick={startNewChat}><Plus size={17}/>{t.newChat}</button>
      <nav className="nav-list" aria-label={t.nav}>
        {navItems.map(({id,label,Icon}) => <button key={id} className={"nav-item" + (page === id ? " active" : "")} onClick={() => {setPage(id);setMobileOpen(false);}}>
          <Icon size={18}/><span>{label}</span>{id === "knowledge" && <span className="nav-count">{documentCount}</span>}
        </button>)}
      </nav>
      <div className="sidebar-spacer"/>
      <div className="sidebar-bottom"><span><ShieldCheck size={15}/>{t.private}</span></div>
    </aside>

    <main className="main-panel">
      <header className="topbar">
        <div className="topbar-leading">
          <button className="icon-button menu-toggle" onClick={() => setMobileOpen(true)} aria-label={t.menu}><Menu size={20}/></button>
          <div className="topbar-brand"><strong>delta-ai</strong></div>
        </div>
        <div className="topbar-actions">
          <div className={"connection-pill" + (health.status === "ok" ? " connected" : "")}><Dot ok={health.status === "ok"}/><span>{health.status === "ok" ? t.local : t.notReady}</span></div>
          <button className="language-button" onClick={() => setLang(lang === "ar" ? "en" : "ar")} aria-label={lang === "ar" ? "Switch to English" : "التبديل للعربية"}><Globe2 size={16}/><span>{lang === "ar" ? "EN" : "ع"}</span></button>
          {installEvent && <button className="install-button" onClick={installApp}><ArrowDown size={15}/>{t.install}</button>}
        </div>
      </header>

      <section className="content-scroll">
        {page === "chat" ? <div className="chat-page">
          {messages.length === 0 ? <div className="welcome-panel">
            <h1>{t.ask}</h1>

          </div> : <div className="conversation-view">
            <div className="conversation-header"><div><span className="eyebrow">{t.security}</span><h1>{t.chat}</h1></div><button className="subtle-button" onClick={startNewChat}><Plus size={15}/>{t.newChat}</button></div>
            {messages.map((item,index) => <Message key={index} item={item} t={t} lang={lang} onApprove={approveCommand} onReject={rejectCommand} terminalReady={Boolean(terminalSession?.connected)}/>)}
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
            
          </div>
        </div> : page === "knowledge" ? <div className="knowledge-page">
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
        </div> : null}
        <div className="terminal-page terminal-runtime" hidden={page !== "terminal"}>
          <TerminalPanel t={t} lang={lang} onSessionChange={handleTerminalSessionChange} executionTask={activeExecution} onTaskComplete={handleTaskComplete} taskReport={lastTaskReport}/>
        </div>
      </section>
    </main>
  </div>;
}
