const translations = {
	ar: {
		workspace: 'مساحة العمل',
		assistant: 'مساعد قانون العمل',
		topics: 'موضوعات شائعة',
		sideTitle: 'اعرف حقوقك في العمل',
		sideText: 'إجابات مبسطة تساعدك على فهم حقوقك وخياراتك المهنية.',
		ready: 'المساعد جاهز',
		eyebrow: 'مساعدك الذكي لقانون العمل',
		heading: 'افهم حقوقك في العمل،',
		headingAccent: 'وابدأ بسؤالك.',
		intro: 'اسأل عن عقد العمل، الرواتب، الإجازات أو إنهاء الخدمة. إجابات واضحة بالعربية والإنجليزية، مع مراعاة اختلاف الأنظمة حسب البلد.',
		chatLabel: 'اسأل مساعد قانون العمل',
		askTitle: 'اسأل عديل',
		askSub: 'معلومات أولية حول حقوقك في العمل',
		questionLabel: 'سؤالك عن قانون العمل',
		placeholder: 'اكتب سؤالك عن عقد العمل أو الراتب أو الإجازات...',
		hint: 'اذكر بلدك للحصول على معلومات أنسب',
		send: 'اسأل عديل',
		suggestionTitle: 'ابدأ بأحد هذه الأسئلة',
		suggestionPay: 'ما حقوقي إذا تأخر راتبي؟',
		suggestionContract: 'ما الذي أراجعه في عقد العمل؟',
		suggestionLeave: 'كيف تُحتسب الإجازة السنوية؟',
		suggestionEnd: 'ما حقوقي عند إنهاء الخدمة؟',
		answerTitle: 'إرشادات أولية',
		infoOneTitle: 'معلومات واضحة ومبسطة',
		infoOneText: 'افهم المصطلحات والخطوات التي يمكنك اتخاذها.',
		infoTwoTitle: 'خصوصيتك وحقوقك أولاً',
		infoTwoText: 'إرشاد عام يساعدك على معرفة ما ينبغي التحقق منه.',
		disclaimer: 'معلومات توعوية عامة وليست استشارة قانونية. تختلف قوانين العمل حسب البلد؛ تحقّق من الجهة الرسمية أو مختص قانوني.',
		thinking: 'جارٍ التحضير...',
		emptyQuestion: 'اكتب سؤالك أولاً.',
		countryPrompt: 'تختلف أحكام قانون العمل من بلد إلى آخر. للحصول على معلومات مرتبطة بحالتك، اذكر بلدك أو منطقتك في السؤال. لا تشارك أسماء أو أرقام هوية أو معلومات شخصية حساسة.',
		checkLabel: 'خطوات عامة يمكنك التحقق منها:',
		legalNote: 'هذه معلومات عامة وليست تحديداً لحقوقك القانونية. راجع قانون العمل والجهة الرسمية في بلدك أو استشر مختصاً.',
		payTip: 'احتفظ بكشوف الرواتب، وتواريخ الاستحقاق، وأي مراسلات حول الأجر.',
		contractTip: 'راجع الأجر، وساعات العمل، والمهام، وفترة التجربة، وشروط الإنهاء في عقدك.',
		leaveTip: 'راجع رصيد الإجازات وسياسة جهة العمل، ثم قارنها بالقواعد الرسمية المعمول بها في بلدك.',
		endTip: 'احتفظ بإشعار الإنهاء والمراسلات، وتحقق من المستحقات النهائية ومواعيد الاعتراض الرسمية.',
		generalTip: 'احتفظ بنسخة من عقدك والمراسلات ذات الصلة، وحدد التواريخ والوقائع الأساسية لسؤالك.'
	},
	en: {
		workspace: 'Workspace',
		assistant: 'Labor law assistant',
		topics: 'Popular topics',
		sideTitle: 'Know your workplace rights',
		sideText: 'Clear guidance to help you understand your workplace rights and options.',
		ready: 'Assistant ready',
		eyebrow: 'YOUR LABOR LAW AI ASSISTANT',
		heading: 'Understand your rights at work,',
		headingAccent: 'starting with a question.',
		intro: 'Ask about employment contracts, wages, leave, or termination. Get clear answers in Arabic and English, with local laws in mind.',
		chatLabel: 'Ask the labor law assistant',
		askTitle: 'Ask Adeel',
		askSub: 'Initial information about your workplace rights',
		questionLabel: 'Your labor law question',
		placeholder: 'Ask about your employment contract, pay, or leave...',
		hint: 'Include your country for more relevant information',
		send: 'Ask Adeel',
		suggestionTitle: 'Start with one of these questions',
		suggestionPay: 'What if my salary is paid late?',
		suggestionContract: 'What should I check in my contract?',
		suggestionLeave: 'How is annual leave calculated?',
		suggestionEnd: 'What are my rights when employment ends?',
		answerTitle: 'Initial guidance',
		infoOneTitle: 'Clear, practical information',
		infoOneText: 'Understand key terms and steps you can take.',
		infoTwoTitle: 'Your privacy and rights come first',
		infoTwoText: 'General guidance to help you know what to check.',
		disclaimer: 'General educational information, not legal advice. Labor laws vary by country; check with an official authority or a qualified legal professional.',
		thinking: 'Preparing...',
		emptyQuestion: 'Please enter your question first.',
		countryPrompt: 'Labor laws differ from one country to another. For information relevant to your situation, include your country or region in your question. Do not share names, ID numbers, or sensitive personal information.',
		checkLabel: 'General steps you can check:',
		legalNote: 'This is general information, not a determination of your legal rights. Check your local labor law and official authority, or consult a qualified professional.',
		payTip: 'Keep your payslips, pay dates, and any messages about your wages.',
		contractTip: 'Review pay, working hours, duties, probation, and termination terms in your contract.',
		leaveTip: 'Check your leave balance and workplace policy against the official rules in your country.',
		endTip: 'Keep your termination notice and related messages, and check final pay and official deadlines.',
		generalTip: 'Keep a copy of your contract and relevant messages, and note the key dates and facts.'
	}
};

const form = document.getElementById('question-form');
const input = document.getElementById('question');
const answer = document.getElementById('answer');
const answerText = document.getElementById('answer-text');
const send = document.getElementById('send');
const languageToggle = document.getElementById('language-toggle');
let language = 'ar';
let isThinking = false;

function setLanguage(nextLanguage) {
	language = nextLanguage;
	const isArabic = language === 'ar';
	document.documentElement.lang = language;
	document.documentElement.dir = isArabic ? 'rtl' : 'ltr';
	document.title = isArabic
		? 'Adeel — مساعدك في قانون العمل'
		: 'Adeel — Your labor law assistant';

	document.querySelectorAll('[data-i18n]').forEach((element) => {
		const translation = translations[language][element.dataset.i18n];
		if (translation) {
			element.textContent = translation;
		}
	});
	document.querySelectorAll('[data-i18n-placeholder]').forEach((element) => {
		element.placeholder = translations[language][element.dataset.i18nPlaceholder];
	});
	document.querySelectorAll('[data-i18n-aria]').forEach((element) => {
		element.setAttribute('aria-label', translations[language][element.dataset.i18nAria]);
	});

	languageToggle.textContent = isArabic ? 'English' : 'العربية';
	languageToggle.setAttribute('aria-label', isArabic ? 'Switch to English' : 'التبديل إلى العربية');
	languageToggle.lang = isArabic ? 'en' : 'ar';
	input.dir = isArabic ? 'auto' : 'ltr';
	send.querySelector('span').textContent = isThinking
		? translations[language].thinking
		: translations[language].send;
	if (answer.classList.contains('visible')) {
		answerText.textContent = guidanceFor(input.value.trim());
	}
}

function guidanceFor(question) {
	const text = question.toLowerCase();
	const copy = translations[language];
	let topicTip = copy.generalTip;

	if (/راتب|أجر|رواتب|salary|wage|pay|paid late/.test(text)) {
		topicTip = copy.payTip;
	} else if (/عقد|contract|probation/.test(text)) {
		topicTip = copy.contractTip;
	} else if (/إجاز|اجاز|leave|holiday|vacation/.test(text)) {
		topicTip = copy.leaveTip;
	} else if (/إنهاء|انهاء|فصل|استقال|termination|dismiss|resign|employment ends/.test(text)) {
		topicTip = copy.endTip;
	}

	return `${copy.countryPrompt}\n\n${copy.checkLabel}\n${topicTip}\n\n${copy.legalNote}`;
}

document.querySelectorAll('.suggestion').forEach((button) => {
	button.addEventListener('click', () => {
		input.value = button.dataset[`question${language === 'ar' ? 'Ar' : 'En'}`];
		input.focus();
	});
});

languageToggle.addEventListener('click', () => {
	setLanguage(language === 'ar' ? 'en' : 'ar');
});

form.addEventListener('submit', (event) => {
	event.preventDefault();
	const question = input.value.trim();
	if (!question) {
		input.focus();
		input.setCustomValidity(translations[language].emptyQuestion);
		input.reportValidity();
		input.setCustomValidity('');
		return;
	}

	send.disabled = true;
	isThinking = true;
	send.querySelector('span').textContent = translations[language].thinking;
	answer.classList.remove('visible');
	window.setTimeout(() => {
		answerText.textContent = guidanceFor(question);
		answer.classList.add('visible');
		send.disabled = false;
		isThinking = false;
		send.querySelector('span').textContent = translations[language].send;
	}, 300);
});

setLanguage(language);
