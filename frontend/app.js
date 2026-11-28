const API_BASE = (window.API_BASE || "").replace(/\/$/, "");

// ---------- translations ----------
// The Arabic texts for everything written in the HTML are read from the page itself
// (see captureArabic), so the HTML stays the single source for Arabic.
// Below: the English texts, and the Arabic texts of messages that only JavaScript shows.
const EN = {
  title: "Adeel — your labor law assistant",
  workspace: "Workspace",
  assistant: "Labor law assistant",
  topics: "Common topics",
  sideTitle: "Know your rights at work",
  sideText: "Simple answers to help you understand your rights and options.",
  ready: "Assistant ready",
  offline: "Server offline",
  eyebrow: "Your smart labor law assistant",
  heading: "Understand your rights at work,",
  headingAccent: "start with your question.",
  intro: "Ask about your contract, salary, leave, or end of service. Answers are based on the text of the Saudi Labor Law, with the article number.",
  chatLabel: "Ask the labor law assistant",
  askTitle: "Ask Adeel",
  askSub: "Initial information about your rights at work",
  questionLabel: "Your question about labor law",
  placeholder: "Write your question about your contract, salary, or leave...",
  hint: "Write in your own words; we search the Saudi Labor Law",
  send: "Ask Adeel",
  suggestionTitle: "Start with one of these questions",
  suggestionPay: "What are my rights if my salary is late?",
  suggestionContract: "What should I check in my contract?",
  suggestionLeave: "How is annual leave calculated?",
  suggestionEnd: "What are my rights when my job ends?",
  answerTitle: "Initial guidance",
  relatedTitle: "Articles related to your question",
  sourcesTitle: "Referenced articles",
  noteNone: "These are the texts of the articles as they appear in the law, without a simplified explanation.",
  article: "Article",
  source: "Source",
  loading: "Searching the articles…",
  noMatch: "We couldn't find an article related to your question in the Labor Law. Try rephrasing it, or check the official text.",
  errRate: "Too many requests. Wait a minute and try again.",
  errModel: "Couldn't generate an answer right now. Please try again shortly.",
  errServer: "A server error occurred. Please try again.",
  errConn: "Couldn't reach the server. Make sure it is running and try again.",
  infoOneTitle: "Clear, simple information",
  infoOneText: "Understand the terms and the steps you can take.",
  infoTwoTitle: "Your privacy and rights first",
  infoTwoText: "General guidance to help you know what to check.",
  disclaimer: "General awareness information, not legal advice. Answers are based on the Saudi Labor Law; check the official text or a legal professional.",
};

const AR_EXTRA = {
  offline: "الخادم غير متصل",
  relatedTitle: "المواد المرتبطة بسؤالك",
  noteNone: "هذه نصوص المواد كما وردت في النظام، دون شرح مبسّط.",
  article: "المادة",
  source: "المصدر",
  loading: "جارٍ البحث في المواد…",
  noMatch: "لم نجد مادة مرتبطة بسؤالك في نظام العمل. جرّب صياغة أخرى أو راجع النص الرسمي للنظام.",
  errRate: "عدد الطلبات كبير. انتظر دقيقة ثم أعد المحاولة.",
  errModel: "تعذّر توليد الجواب حاليًا. حاول بعد قليل.",
  errServer: "حدث خطأ في الخادم. حاول مرة أخرى.",
  errConn: "تعذّر الاتصال بالخادم. تأكد من تشغيله ثم أعد المحاولة.",
};

const T = { ar: { ...AR_EXTRA }, en: EN };
let lang = "ar";
let lastData = null; // last answer, so it can be re-drawn when the language changes
let message = null; // { key, isError } shown under the form

// ---------- page elements ----------
const form = document.getElementById("question-form");
const input = document.getElementById("question");
const sendBtn = document.getElementById("send");
const msgEl = document.getElementById("form-msg");
const answerEl = document.getElementById("answer");
const answerTitle = document.getElementById("answer-title");
const answerText = document.getElementById("answer-text");
const sourcesBox = document.getElementById("sources");
const sourcesTitle = document.getElementById("sources-title");
const sourceList = document.getElementById("source-list");
const langToggle = document.getElementById("language-toggle");
const serverStatus = document.getElementById("server-status");
const serverStatusText = document.getElementById("server-status-text");

function t(key) {
  return T[lang][key] ?? T.ar[key] ?? key;
}

// Read the Arabic text that is written in the HTML, once, before anything is translated.
function captureArabic() {
  T.ar.title = document.title;
  document.querySelectorAll("[data-i18n]").forEach((el) => {
    T.ar[el.dataset.i18n] ??= el.textContent;
  });
  document.querySelectorAll("[data-i18n-aria]").forEach((el) => {
    T.ar[el.dataset.i18nAria] ??= el.getAttribute("aria-label");
  });
  document.querySelectorAll("[data-i18n-placeholder]").forEach((el) => {
    T.ar[el.dataset.i18nPlaceholder] ??= el.getAttribute("placeholder");
  });
}

function applyLanguage() {
  document.documentElement.lang = lang;
  document.documentElement.dir = lang === "ar" ? "rtl" : "ltr";
  document.title = t("title");

  document.querySelectorAll("[data-i18n]").forEach((el) => {
    el.textContent = t(el.dataset.i18n);
  });
  document.querySelectorAll("[data-i18n-aria]").forEach((el) => {
    el.setAttribute("aria-label", t(el.dataset.i18nAria));
  });
  document.querySelectorAll("[data-i18n-placeholder]").forEach((el) => {
    el.setAttribute("placeholder", t(el.dataset.i18nPlaceholder));
  });

  // the button always offers the OTHER language
  if (lang === "ar") {
    langToggle.textContent = "English";
    langToggle.lang = "en";
    langToggle.setAttribute("aria-label", "Switch to English");
  } else {
    langToggle.textContent = "العربية";
    langToggle.lang = "ar";
    langToggle.setAttribute("aria-label", "التبديل إلى العربية");
  }

  renderMessage();
  if (lastData) render(lastData);
}

// ---------- messages under the form ----------
function setMessage(key, isError = false) {
  message = key ? { key, isError } : null;
  renderMessage();
}

function renderMessage() {
  msgEl.textContent = message ? t(message.key) : "";
  msgEl.classList.toggle("error", Boolean(message && message.isError));
}

// ---------- drawing the answer ----------
function addText(parent, tag, className, text) {
  const el = document.createElement(tag);
  if (className) el.className = className;
  el.textContent = text; // textContent, never innerHTML: server text is not run as HTML
  parent.appendChild(el);
  return el;
}

function render(data) {
  lastData = data;
  sourceList.replaceChildren();

  if (!data.matched) {
    answerEl.classList.remove("visible");
    setMessage("noMatch", true);
    return;
  }
  setMessage(null);

  // mode "none": no language model, so the server sent the articles themselves.
  // Show them once, as the main content, with a short note instead of an answer.
  const retrievalOnly = data.mode === "none";
  answerTitle.dataset.i18n = retrievalOnly ? "relatedTitle" : "answerTitle";
  answerTitle.textContent = t(answerTitle.dataset.i18n);
  answerText.textContent = retrievalOnly ? t("noteNone") : data.answer;
  sourcesTitle.hidden = retrievalOnly;

  data.articles.forEach((article) => {
    const box = document.createElement("div");
    box.className = "source";

    addText(box, "div", "source-head", `${t("article")} ${article.article_number}`);

    const where = [article.bab, article.fasl].filter(Boolean).join(" / ");
    if (where) addText(box, "div", "source-where", where);

    addText(box, "div", "source-text", article.text);

    if (article.url && article.url.startsWith("https://")) {
      const link = addText(box, "a", "source-link", t("source"));
      link.href = article.url;
      link.target = "_blank";
      link.rel = "noopener noreferrer";
    }
    sourceList.appendChild(box);
  });

  sourcesBox.hidden = data.articles.length === 0;
  answerEl.classList.add("visible");
}

// ---------- talking to the server ----------
async function ask(text) {
  lastData = null;
  answerEl.classList.remove("visible");
  setMessage("loading");
  sendBtn.disabled = true;

  try {
    const res = await fetch(`${API_BASE}/ask`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text }),
    });
    if (res.status === 429) return setMessage("errRate", true);
    if (res.status === 503) return setMessage("errModel", true);
    if (!res.ok) return setMessage("errServer", true);

    render(await res.json());
    answerEl.scrollIntoView({ block: "nearest" });
  } catch (err) {
    setMessage("errConn", true);
    checkServer();
  } finally {
    sendBtn.disabled = false;
  }
}

async function checkServer() {
  let ok = false;
  try {
    ok = (await fetch(`${API_BASE}/health`)).ok;
  } catch (err) {
    ok = false;
  }
  serverStatus.classList.toggle("offline", !ok);
  serverStatusText.dataset.i18n = ok ? "ready" : "offline";
  serverStatusText.textContent = t(serverStatusText.dataset.i18n);
}

// ---------- events ----------
form.addEventListener("submit", (event) => {
  event.preventDefault();
  const text = input.value.trim();
  if (text.length >= 3) ask(text);
});

// Enter sends the question, Shift+Enter adds a new line
input.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.shiftKey && !event.isComposing) {
    event.preventDefault();
    form.requestSubmit();
  }
});

document.querySelectorAll(".suggestion").forEach((btn) => {
  btn.addEventListener("click", () => {
    input.value = lang === "ar" ? btn.dataset.questionAr : btn.dataset.questionEn;
    form.requestSubmit();
  });
});

langToggle.addEventListener("click", () => {
  lang = lang === "ar" ? "en" : "ar";
  try {
    localStorage.setItem("lang", lang);
  } catch (err) {
    /* storage can be blocked: the language just won't be remembered */
  }
  applyLanguage();
});

// ---------- start ----------
captureArabic();
try {
  if (localStorage.getItem("lang") === "en") lang = "en";
} catch (err) {
  /* ignore */
}
applyLanguage();
checkServer();
setInterval(checkServer, 30000);