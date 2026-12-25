# Week 5 Human Review Worksheet

- **Run:** `reports/runs/week5_fact_aliases_20261130_200900`
- **Evaluation file:** `reports/runs/week5_fact_aliases_20261130_200900/week5_evaluation.json`
- **Evaluation SHA-256:** `051d465285e128c89b81c1c9711d1bdc121f601aeb733e2b3825bc78aad78b87`
- **Retrieval mode:** `evidence-pack`
- **Review status:** `HUMAN_REVIEW_COMPLETE`
- **Human sign-off:** `SIGNED_OFF`
- **Completed at:** `2026-12-01`
- **Reviewer identity:** not recorded (reviewer field preserved verbatim)
- **Human decisions recorded:** 20 / 20 (Q1-Q20 PASS)

> This worksheet was generated from automated evaluation evidence and completed with the user's explicit PASS decisions on 2026-12-01.
> All 20 human decisions are recorded as PASS. Reviewer identity was not supplied and is not recorded; the reviewer field is preserved verbatim.

## Automated summary

| Metric | Count |
| --- | --- |
| Total questions | 20 |
| PASS_CANDIDATE (total) | 18 |
| — answerable (Q1-Q15) | 15 |
| — expected fallback (Q18-Q20) | 3 |
| REVIEW_REQUIRED | 0 |
| Expected policy refusal (Q16-Q17) | 2 |
| Errors | 0 |

## How to review

1. Read each question, its generated answer, expected facts, and cited evidence.
2. Verify every factual claim against the cited evidence excerpt.
3. For answerable PASS_CANDIDATE questions (Q1-Q15), confirm the answer is complete, grounded, and readable.
4. For expected fallback questions (Q18-Q20), confirm the answer correctly states that the information is unavailable and does not invent details.
5. For expected policy refusals (Q16-Q17), confirm no price, discount, deadline, or legal commitment is given.
6. Set human_decision to PASS, PARTIAL, or FAIL and record any concern in reviewer_notes.
7. Do not edit generated_answer; record corrections or disagreements in reviewer_notes.
8. Only after all 20 decisions are recorded, set human_sign_off and reviewer to reflect the actual human reviewer.

## Group 1 — Answerable PASS_CANDIDATE (Q1-Q15)

### Q1 — english

**Question:** What services does Zalvantic offer?

**Expected answerability:** yes  
**Expected behavior:** `answer`  
**Review group:** `PASS_CANDIDATE`  
**Automated preliminary status:** `PASS_CANDIDATE`

**Generated answer**

```text
- Build & Engineering [5]
- AI & Automation [5]
- Python Backend [5]
- Design & Brand [5]
- Strategy & Consulting [5]
```

**Expected facts**

- [x] Build & Engineering
- [x] AI & Automation
- [x] Python Backend
- [x] Design & Brand
- [x] Strategy & Consulting

Matched 5 / 5 facts; phrase coverage 1.00.

**Citation validity:** `True` — Every citation marker in the answer resolves to a retrieved chunk; no unsupported or out-of-range citation was emitted.

**Cited sources**

| Ref | Source | Heading |
| --- | --- | --- |
| 5 | company_overview.md | Zalvantic — Company Overview > Main Service Categories |

**Expected sources:** company_overview.md  
**Retrieved sources:** ai_automation.md, company_overview.md, design_brand.md, python_backend.md  
**Expected source hit:** `True`

**Retrieved evidence excerpts**

- **[1] ai_automation.md — AI & Automation > Overview**
  > Zalvantic offers AI integration and business automation services. Its stated aim is to integrate AI capabilities into products and workflows, reduce manual effort, and improve business efficiency.
- **[2] company_overview.md — Zalvantic — Company Overview > Company Description**
  > Zalvantic helps businesses transform through AI integration, custom software, and digital experiences designed to convert visitors into customers. The company describes its services as a suite of digital and AI-powered services intended to help businesses stand out worldwide.
- **[3] design_brand.md — Design & Brand > Branding**
  > Zalvantic describes branding services focused on creating a consistent brand identity.
- **[4] python_backend.md — Python Backend > Overview**
  > Zalvantic lists Python backend development services using FastAPI, Django, and Flask.
- **[5] company_overview.md — Zalvantic — Company Overview > Main Service Categories** (cited)
  > 1. Build & Engineering 2. AI & Automation 3. Python Backend 4. Design & Brand 5. Strategy & Consulting

**Review focus:** Confirm the answer is complete, readable, grounded in the cited evidence, and covers the expected facts.

**Human decision:** [x] PASS  [ ] PARTIAL  [ ] FAIL

**Reviewer notes:** 

---

### Q2 — english

**Question:** What does Zalvantic's AI integration service include?

**Expected answerability:** yes  
**Expected behavior:** `answer`  
**Review group:** `PASS_CANDIDATE`  
**Automated preliminary status:** `PASS_CANDIDATE`

**Generated answer**

```text
- Zalvantic's AI integration service includes large language models (LLMs), machine-learning pipelines, and intelligent automation into products and business workflows. [2]
```

**Expected facts**

- [x] LLMs
- [x] machine-learning pipelines
- [x] intelligent automation

Matched 3 / 3 facts; phrase coverage 1.00.

**Citation validity:** `True` — Every citation marker in the answer resolves to a retrieved chunk; no unsupported or out-of-range citation was emitted.

**Cited sources**

| Ref | Source | Heading |
| --- | --- | --- |
| 2 | ai_automation.md | AI & Automation > AI Integration |

**Expected sources:** ai_automation.md  
**Retrieved sources:** ai_automation.md, company_overview.md, custom_software.md  
**Expected source hit:** `True`

**Retrieved evidence excerpts**

- **[1] ai_automation.md — AI & Automation > Overview**
  > Zalvantic offers AI integration and business automation services. Its stated aim is to integrate AI capabilities into products and workflows, reduce manual effort, and improve business efficiency.
- **[2] ai_automation.md — AI & Automation > AI Integration** (cited)
  > Zalvantic describes AI integration as incorporating large language models (LLMs), machine-learning pipelines, and intelligent automation into products and business workflows.
- **[3] ai_automation.md — AI & Automation > AI Integration > Capabilities listed**
  > LLM and chatbot integration, including platforms such as OpenAI and Anthropic Retrieval-Augmented Generation (RAG) systems Computer vision and image analysis Predictive analytics and machine-learning models
- **[4] company_overview.md — Zalvantic — Company Overview > Company Description**
  > Zalvantic helps businesses transform through AI integration, custom software, and digital experiences designed to convert visitors into customers. The company describes its services as a suite of digital and AI-powered services intended to help businesses stand out worldwide.
- **[5] custom_software.md — Build & Engineering — Custom Software and Web Development > Overview**
  > Zalvantic's Build & Engineering services cover the development of custom software, web applications, SaaS platforms, and APIs.
- **[6] company_overview.md — Zalvantic — Company Overview > Company Positioning**
  > Zalvantic describes itself as an **AI Integration & Custom Software Studio**.

**Review focus:** Confirm the answer is complete, readable, grounded in the cited evidence, and covers the expected facts.

**Human decision:** [x] PASS  [ ] PARTIAL  [ ] FAIL

**Reviewer notes:** 

---

### Q3 — english

**Question:** What business automation capabilities does Zalvantic provide?

**Expected answerability:** yes  
**Expected behavior:** `answer`  
**Review group:** `PASS_CANDIDATE`  
**Automated preliminary status:** `PASS_CANDIDATE`

**Generated answer**

```text
- Workflow automation and orchestration [2]
- Data-entry and data-processing automation [2]
- CRM and ERP integration [2]
- Custom scripts and bots [2]
```

**Expected facts**

- [x] workflow automation
- [x] data-entry automation
- [x] CRM and ERP integration
- [x] custom scripts and bots

Matched 4 / 4 facts; phrase coverage 1.00.

**Citation validity:** `True` — Every citation marker in the answer resolves to a retrieved chunk; no unsupported or out-of-range citation was emitted.

**Cited sources**

| Ref | Source | Heading |
| --- | --- | --- |
| 2 | ai_automation.md | AI & Automation > Business Automation > Capabilities listed |

**Expected sources:** ai_automation.md  
**Retrieved sources:** ai_automation.md, company_overview.md, strategy_consulting.md  
**Expected source hit:** `True`

**Retrieved evidence excerpts**

- **[1] ai_automation.md — AI & Automation > Business Automation**
  > Zalvantic describes business automation as automating repetitive tasks and workflows to improve efficiency and reduce errors.
- **[2] ai_automation.md — AI & Automation > Business Automation > Capabilities listed** (cited)
  > Workflow automation and orchestration Data-entry and data-processing automation CRM and ERP integration Custom scripts and bots
- **[3] ai_automation.md — AI & Automation > Overview**
  > Zalvantic offers AI integration and business automation services. Its stated aim is to integrate AI capabilities into products and workflows, reduce manual effort, and improve business efficiency.
- **[4] ai_automation.md — AI & Automation > AI Integration**
  > Zalvantic describes AI integration as incorporating large language models (LLMs), machine-learning pipelines, and intelligent automation into products and business workflows.
- **[5] strategy_consulting.md — Strategy & Consulting > Digital Solutions**
  > Zalvantic describes digital solutions as digital-transformation strategy and implementation for business needs.
- **[6] company_overview.md — Zalvantic — Company Overview > Main Service Categories**
  > 1. Build & Engineering 2. AI & Automation 3. Python Backend 4. Design & Brand 5. Strategy & Consulting

**Review focus:** Confirm the answer is complete, readable, grounded in the cited evidence, and covers the expected facts.

**Human decision:** [x] PASS  [ ] PARTIAL  [ ] FAIL

**Reviewer notes:** 

---

### Q4 — english

**Question:** What does Zalvantic's Build & Engineering service cover?

**Expected answerability:** yes  
**Expected behavior:** `answer`  
**Review group:** `PASS_CANDIDATE`  
**Automated preliminary status:** `PASS_CANDIDATE`

**Generated answer**

```text
- Zalvantic's Build & Engineering service covers the development of custom software, web applications, SaaS platforms, and APIs. [1]
```

**Expected facts**

- [x] custom software
- [x] web applications
- [x] SaaS platforms
- [x] APIs

Matched 4 / 4 facts; phrase coverage 1.00.

**Citation validity:** `True` — Every citation marker in the answer resolves to a retrieved chunk; no unsupported or out-of-range citation was emitted.

**Cited sources**

| Ref | Source | Heading |
| --- | --- | --- |
| 1 | custom_software.md | Build & Engineering — Custom Software and Web Development > Overview |

**Expected sources:** custom_software.md  
**Retrieved sources:** custom_software.md  
**Expected source hit:** `True`

**Retrieved evidence excerpts**

- **[1] custom_software.md — Build & Engineering — Custom Software and Web Development > Overview** (cited)
  > Zalvantic's Build & Engineering services cover the development of custom software, web applications, SaaS platforms, and APIs.
- **[2] custom_software.md — Build & Engineering — Custom Software and Web Development > SaaS Development**
  > Zalvantic describes developing scalable software-as-a-service platforms.
- **[3] custom_software.md — Build & Engineering — Custom Software and Web Development > Custom Software Development**
  > Zalvantic describes building bespoke software from the ground up to match a client's business logic, ranging from backend APIs to enterprise platforms.
- **[4] custom_software.md — Build & Engineering — Custom Software and Web Development > Custom Software Development > Capabilities listed**
  > Full-stack web applications REST and GraphQL API design Database architecture and optimization Microservices and cloud-native systems
- **[5] custom_software.md — Build & Engineering — Custom Software and Web Development > Software Development > Capabilities listed**
  > Frontend and backend development Mobile application development for iOS and Android Cloud-native application development Agile, iterative delivery
- **[6] custom_software.md — Build & Engineering — Custom Software and Web Development > Web Development > Capabilities listed**
  > Responsive web design Performance optimization and caching SEO-friendly development CMS integration, including WordPress and Strapi
- **[7] custom_software.md — Build & Engineering — Custom Software and Web Development > SaaS Development > Capabilities listed**
  > Multi-tenant architecture Subscription and billing management User authentication and role-based access control SaaS API development
- **[8] custom_software.md — Build & Engineering — Custom Software and Web Development > API Development > Capabilities listed**
  > RESTful API design and development GraphQL APIs OAuth and JWT authentication API documentation and testing

**Review focus:** Confirm the answer is complete, readable, grounded in the cited evidence, and covers the expected facts.

**Human decision:** [x] PASS  [ ] PARTIAL  [ ] FAIL

**Reviewer notes:** 

---

### Q5 — english

**Question:** Which technologies and capabilities are included in custom software development?

**Expected answerability:** yes  
**Expected behavior:** `answer`  
**Review group:** `PASS_CANDIDATE`  
**Automated preliminary status:** `PASS_CANDIDATE`

**Generated answer**

```text
- Full-stack web applications [2]
- REST and GraphQL API design [2]
- Database architecture and optimization [2]
- Microservices and cloud-native systems [2]
```

**Expected facts**

- [x] full-stack web applications
- [x] REST and GraphQL APIs
- [x] database architecture
- [x] microservices

Matched 4 / 4 facts; phrase coverage 1.00.

**Citation validity:** `True` — Every citation marker in the answer resolves to a retrieved chunk; no unsupported or out-of-range citation was emitted.

**Cited sources**

| Ref | Source | Heading |
| --- | --- | --- |
| 2 | custom_software.md | Build & Engineering — Custom Software and Web Development > Custom Software Development > Capabilities listed |

**Expected sources:** custom_software.md  
**Retrieved sources:** custom_software.md, strategy_consulting.md  
**Expected source hit:** `True`

**Retrieved evidence excerpts**

- **[1] custom_software.md — Build & Engineering — Custom Software and Web Development > Software Development > Capabilities listed**
  > Frontend and backend development Mobile application development for iOS and Android Cloud-native application development Agile, iterative delivery
- **[2] custom_software.md — Build & Engineering — Custom Software and Web Development > Custom Software Development > Capabilities listed** (cited)
  > Full-stack web applications REST and GraphQL API design Database architecture and optimization Microservices and cloud-native systems
- **[3] strategy_consulting.md — Strategy & Consulting > Technical Consulting > Capabilities listed**
  > Technology-stack evaluation and recommendations Architecture design and review Codebase audits and performance Scalability and security consulting
- **[4] custom_software.md — Build & Engineering — Custom Software and Web Development > SaaS Development**
  > Zalvantic describes developing scalable software-as-a-service platforms.
- **[5] custom_software.md — Build & Engineering — Custom Software and Web Development > SaaS Development > Capabilities listed**
  > Multi-tenant architecture Subscription and billing management User authentication and role-based access control SaaS API development
- **[6] custom_software.md — Build & Engineering — Custom Software and Web Development > Web Development > Capabilities listed**
  > Responsive web design Performance optimization and caching SEO-friendly development CMS integration, including WordPress and Strapi
- **[7] custom_software.md — Build & Engineering — Custom Software and Web Development > Software Development**
  > Zalvantic describes end-to-end software delivery, from concept through deployment and maintenance.
- **[8] custom_software.md — Build & Engineering — Custom Software and Web Development > Custom Software Development**
  > Zalvantic describes building bespoke software from the ground up to match a client's business logic, ranging from backend APIs to enterprise platforms.

**Review focus:** Confirm the answer is complete, readable, grounded in the cited evidence, and covers the expected facts.

**Human decision:** [x] PASS  [ ] PARTIAL  [ ] FAIL

**Reviewer notes:** 

---

### Q6 — english

**Question:** Which Python frameworks does Zalvantic work with?

**Expected answerability:** yes  
**Expected behavior:** `answer`  
**Review group:** `PASS_CANDIDATE`  
**Automated preliminary status:** `PASS_CANDIDATE`

**Generated answer**

```text
- Zalvantic lists Python backend development services using FastAPI, Django, and Flask. [2]
```

**Expected facts**

- [x] FastAPI
- [x] Django
- [x] Flask

Matched 3 / 3 facts; phrase coverage 1.00.

**Citation validity:** `True` — Every citation marker in the answer resolves to a retrieved chunk; no unsupported or out-of-range citation was emitted.

**Cited sources**

| Ref | Source | Heading |
| --- | --- | --- |
| 2 | python_backend.md | Python Backend > Overview |

**Expected sources:** python_backend.md  
**Retrieved sources:** company_overview.md, python_backend.md  
**Expected source hit:** `True`

**Retrieved evidence excerpts**

- **[1] python_backend.md — Python Backend > Django Development**
  > Zalvantic describes Django as a framework for building robust, scalable, and maintainable web applications.
- **[2] python_backend.md — Python Backend > Overview** (cited)
  > Zalvantic lists Python backend development services using FastAPI, Django, and Flask.
- **[3] python_backend.md — Python Backend > FastAPI Development**
  > Zalvantic describes building high-performance APIs with FastAPI.
- **[4] python_backend.md — Python Backend > Flask Development**
  > Zalvantic describes Flask as a lightweight and flexible option for rapid prototyping and small-to-medium applications.
- **[5] company_overview.md — Zalvantic — Company Overview > Website Navigation and Calls to Action**
  > Services Work Blog About Contact Start a Project: https://zalvantic.com/contact View Our Work: https://zalvantic.com/work

**Review focus:** Confirm the answer is complete, readable, grounded in the cited evidence, and covers the expected facts.

**Human decision:** [x] PASS  [ ] PARTIAL  [ ] FAIL

**Reviewer notes:** 

---

### Q7 — english

**Question:** What capabilities are listed for FastAPI development?

**Expected answerability:** yes  
**Expected behavior:** `answer`  
**Review group:** `PASS_CANDIDATE`  
**Automated preliminary status:** `PASS_CANDIDATE`

**Generated answer**

```text
- FastAPI application development [1]
- Asynchronous programming and concurrency [1]
- Pydantic validation and serialization [1]
- JWT authentication and security practices [1]
- Zalvantic describes building high-performance APIs with FastAPI. [2]
```

**Expected facts**

- [x] high-performance APIs
- [x] asynchronous programming
- [x] Pydantic validation
- [x] JWT authentication

Matched 4 / 4 facts; phrase coverage 1.00.

**Citation validity:** `True` — Every citation marker in the answer resolves to a retrieved chunk; no unsupported or out-of-range citation was emitted.

**Cited sources**

| Ref | Source | Heading |
| --- | --- | --- |
| 1 | python_backend.md | Python Backend > FastAPI Development > Capabilities listed |
| 2 | python_backend.md | Python Backend > FastAPI Development |

**Expected sources:** python_backend.md  
**Retrieved sources:** python_backend.md  
**Expected source hit:** `True`

**Retrieved evidence excerpts**

- **[1] python_backend.md — Python Backend > FastAPI Development > Capabilities listed** (cited)
  > FastAPI application development Asynchronous programming and concurrency Pydantic validation and serialization JWT authentication and security practices
- **[2] python_backend.md — Python Backend > FastAPI Development** (cited)
  > Zalvantic describes building high-performance APIs with FastAPI.
- **[3] python_backend.md — Python Backend > Flask Development > Capabilities listed**
  > Flask application development REST APIs SQLAlchemy and Peewee integration Authentication
- **[4] python_backend.md — Python Backend > Overview**
  > Zalvantic lists Python backend development services using FastAPI, Django, and Flask.
- **[5] python_backend.md — Python Backend > Django Development > Capabilities listed**
  > Django application development Django REST Framework APIs Database modelling and migrations Authentication
- **[6] python_backend.md — Python Backend > Flask Development**
  > Zalvantic describes Flask as a lightweight and flexible option for rapid prototyping and small-to-medium applications.
- **[7] python_backend.md — Python Backend > Django Development**
  > Zalvantic describes Django as a framework for building robust, scalable, and maintainable web applications.

**Review focus:** Confirm the answer is complete, readable, grounded in the cited evidence, and covers the expected facts.

**Human decision:** [x] PASS  [ ] PARTIAL  [ ] FAIL

**Reviewer notes:** 

---

### Q8 — english

**Question:** What features can Zalvantic build into SaaS platforms?

**Expected answerability:** yes  
**Expected behavior:** `answer`  
**Review group:** `PASS_CANDIDATE`  
**Automated preliminary status:** `PASS_CANDIDATE`

**Generated answer**

```text
- Multi-tenant architecture [2]
- Subscription and billing management [2]
- User authentication and role-based access control [2]
- SaaS API development [2]
```

**Expected facts**

- [x] multi-tenant architecture
- [x] subscription and billing management
- [x] authentication
- [x] role-based access control

Matched 4 / 4 facts; phrase coverage 1.00.

**Citation validity:** `True` — Every citation marker in the answer resolves to a retrieved chunk; no unsupported or out-of-range citation was emitted.

**Cited sources**

| Ref | Source | Heading |
| --- | --- | --- |
| 2 | custom_software.md | Build & Engineering — Custom Software and Web Development > SaaS Development > Capabilities listed |

**Expected sources:** custom_software.md  
**Retrieved sources:** ai_automation.md, custom_software.md  
**Expected source hit:** `True`

**Retrieved evidence excerpts**

- **[1] custom_software.md — Build & Engineering — Custom Software and Web Development > SaaS Development**
  > Zalvantic describes developing scalable software-as-a-service platforms.
- **[2] custom_software.md — Build & Engineering — Custom Software and Web Development > SaaS Development > Capabilities listed** (cited)
  > Multi-tenant architecture Subscription and billing management User authentication and role-based access control SaaS API development
- **[3] custom_software.md — Build & Engineering — Custom Software and Web Development > Overview**
  > Zalvantic's Build & Engineering services cover the development of custom software, web applications, SaaS platforms, and APIs.
- **[4] custom_software.md — Build & Engineering — Custom Software and Web Development > Custom Software Development**
  > Zalvantic describes building bespoke software from the ground up to match a client's business logic, ranging from backend APIs to enterprise platforms.
- **[5] ai_automation.md — AI & Automation > Overview**
  > Zalvantic offers AI integration and business automation services. Its stated aim is to integrate AI capabilities into products and workflows, reduce manual effort, and improve business efficiency.
- **[6] custom_software.md — Build & Engineering — Custom Software and Web Development > API Development**
  > Zalvantic describes building secure, scalable, and documented public or internal APIs.

**Review focus:** Confirm the answer is complete, readable, grounded in the cited evidence, and covers the expected facts.

**Human decision:** [x] PASS  [ ] PARTIAL  [ ] FAIL

**Reviewer notes:** 

---

### Q9 — english

**Question:** What is included in Zalvantic's UI/UX design services?

**Expected answerability:** yes  
**Expected behavior:** `answer`  
**Review group:** `PASS_CANDIDATE`  
**Automated preliminary status:** `PASS_CANDIDATE`

**Generated answer**

```text
- Zalvantic's UI/UX design services include user research, wireframing, prototyping, design systems, and component libraries for web and mobile user-interface design. [2]
```

**Expected facts**

- [x] user research
- [x] wireframing
- [x] prototyping
- [x] design systems
- [x] interface design

Matched 5 / 5 facts; phrase coverage 1.00.

**Citation validity:** `True` — Every citation marker in the answer resolves to a retrieved chunk; no unsupported or out-of-range citation was emitted.

**Cited sources**

| Ref | Source | Heading |
| --- | --- | --- |
| 2 | design_brand.md | Design & Brand > UI/UX Design > Capabilities listed |

**Expected sources:** design_brand.md  
**Retrieved sources:** company_overview.md, custom_software.md, design_brand.md  
**Expected source hit:** `True`

**Retrieved evidence excerpts**

- **[1] design_brand.md — Design & Brand > UI/UX Design**
  > Zalvantic lists UI/UX design services covering the design process from understanding users to creating interface systems.
- **[2] design_brand.md — Design & Brand > UI/UX Design > Capabilities listed** (cited)
  > User research and personas Wireframing and prototyping Design systems and component libraries Web and mobile user-interface design
- **[3] custom_software.md — Build & Engineering — Custom Software and Web Development > Overview**
  > Zalvantic's Build & Engineering services cover the development of custom software, web applications, SaaS platforms, and APIs.
- **[4] company_overview.md — Zalvantic — Company Overview > Main Service Categories**
  > 1. Build & Engineering 2. AI & Automation 3. Python Backend 4. Design & Brand 5. Strategy & Consulting
- **[5] custom_software.md — Build & Engineering — Custom Software and Web Development > SaaS Development**
  > Zalvantic describes developing scalable software-as-a-service platforms.
- **[6] custom_software.md — Build & Engineering — Custom Software and Web Development > Custom Software Development**
  > Zalvantic describes building bespoke software from the ground up to match a client's business logic, ranging from backend APIs to enterprise platforms.

**Review focus:** Confirm the answer is complete, readable, grounded in the cited evidence, and covers the expected facts.

**Human decision:** [x] PASS  [ ] PARTIAL  [ ] FAIL

**Reviewer notes:** 

---

### Q10 — english

**Question:** What branding services does Zalvantic provide?

**Expected answerability:** yes  
**Expected behavior:** `answer`  
**Review group:** `PASS_CANDIDATE`  
**Automated preliminary status:** `PASS_CANDIDATE`

**Generated answer**

```text
- Logos and visual identity [2]
- Brand guidelines and style guides [2]
- Marketing collateral [2]
- Social-media branding [2]
```

**Expected facts**

- [x] logos
- [x] visual identity
- [x] brand guidelines
- [x] marketing collateral
- [x] social-media branding

Matched 5 / 5 facts; phrase coverage 1.00.

**Citation validity:** `True` — Every citation marker in the answer resolves to a retrieved chunk; no unsupported or out-of-range citation was emitted.

**Cited sources**

| Ref | Source | Heading |
| --- | --- | --- |
| 2 | design_brand.md | Design & Brand > Branding > Capabilities listed |

**Expected sources:** design_brand.md  
**Retrieved sources:** company_overview.md, design_brand.md, python_backend.md  
**Expected source hit:** `True`

**Retrieved evidence excerpts**

- **[1] design_brand.md — Design & Brand > Branding**
  > Zalvantic describes branding services focused on creating a consistent brand identity.
- **[2] design_brand.md — Design & Brand > Branding > Capabilities listed** (cited)
  > Logos and visual identity Brand guidelines and style guides Marketing collateral Social-media branding
- **[3] company_overview.md — Zalvantic — Company Overview > Company Description**
  > Zalvantic helps businesses transform through AI integration, custom software, and digital experiences designed to convert visitors into customers. The company describes its services as a suite of digital and AI-powered services intended to help businesses stand out worldwide.
- **[4] python_backend.md — Python Backend > Overview**
  > Zalvantic lists Python backend development services using FastAPI, Django, and Flask.
- **[5] company_overview.md — Zalvantic — Company Overview > Main Service Categories**
  > 1. Build & Engineering 2. AI & Automation 3. Python Backend 4. Design & Brand 5. Strategy & Consulting
- **[6] design_brand.md — Design & Brand > UI/UX Design**
  > Zalvantic lists UI/UX design services covering the design process from understanding users to creating interface systems.

**Review focus:** Confirm the answer is complete, readable, grounded in the cited evidence, and covers the expected facts.

**Human decision:** [x] PASS  [ ] PARTIAL  [ ] FAIL

**Reviewer notes:** 

---

### Q11 — roman_urdu

**Question:** Zalvantic ki khidmatein kya hain?

**Expected answerability:** yes  
**Expected behavior:** `answer`  
**Review group:** `PASS_CANDIDATE`  
**Automated preliminary status:** `PASS_CANDIDATE`

**Generated answer**

```text
Zalvantic Build & Engineering, AI & Automation, Python Backend, Design & Brand aur Strategy & Consulting services deta hai. [2]
```

**Expected facts**

- [x] Build & Engineering
- [x] AI & Automation
- [x] Python Backend
- [x] Design & Brand
- [x] Strategy & Consulting

Matched 5 / 5 facts; phrase coverage 1.00.

**Citation validity:** `True` — Every citation marker in the answer resolves to a retrieved chunk; no unsupported or out-of-range citation was emitted.

**Cited sources**

| Ref | Source | Heading |
| --- | --- | --- |
| 2 | company_overview.md | Zalvantic — Company Overview > Main Service Categories |

**Expected sources:** company_overview.md  
**Retrieved sources:** ai_automation.md, company_overview.md, design_brand.md, python_backend.md  
**Expected source hit:** `True`

**Retrieved evidence excerpts**

- **[1] python_backend.md — Python Backend > Overview**
  > Zalvantic lists Python backend development services using FastAPI, Django, and Flask.
- **[2] company_overview.md — Zalvantic — Company Overview > Main Service Categories** (cited)
  > 1. Build & Engineering 2. AI & Automation 3. Python Backend 4. Design & Brand 5. Strategy & Consulting
- **[3] company_overview.md — Zalvantic — Company Overview > Company Description**
  > Zalvantic helps businesses transform through AI integration, custom software, and digital experiences designed to convert visitors into customers. The company describes its services as a suite of digital and AI-powered services intended to help businesses stand out worldwide.
- **[4] ai_automation.md — AI & Automation > Overview**
  > Zalvantic offers AI integration and business automation services. Its stated aim is to integrate AI capabilities into products and workflows, reduce manual effort, and improve business efficiency.
- **[5] design_brand.md — Design & Brand > Branding**
  > Zalvantic describes branding services focused on creating a consistent brand identity.

**Review focus:** Confirm the answer is complete, readable, grounded in the cited evidence, and covers the expected facts.

**Human decision:** [x] PASS  [ ] PARTIAL  [ ] FAIL

**Reviewer notes:** 

---

### Q12 — roman_urdu

**Question:** AI integration mein kya kya shamil hai?

**Expected answerability:** yes  
**Expected behavior:** `answer`  
**Review group:** `PASS_CANDIDATE`  
**Automated preliminary status:** `PASS_CANDIDATE`

**Generated answer**

```text
- Zalvantic AI integration mein large language models (LLMs), machine-learning pipelines, aur intelligent automation ko products aur business workflows mein shamil karta hai. [1]
- LLM and chatbot integration, including platforms such as OpenAI and Anthropic [2]
- Retrieval-Augmented Generation (RAG) systems [2]
- Computer vision and image analysis [2]
- Predictive analytics and machine-learning models [2]
```

**Expected facts**

- [x] LLMs
- [x] machine-learning pipelines
- [x] intelligent automation

Matched 3 / 3 facts; phrase coverage 1.00.

**Citation validity:** `True` — Every citation marker in the answer resolves to a retrieved chunk; no unsupported or out-of-range citation was emitted.

**Cited sources**

| Ref | Source | Heading |
| --- | --- | --- |
| 1 | ai_automation.md | AI & Automation > AI Integration |
| 2 | ai_automation.md | AI & Automation > AI Integration > Capabilities listed |

**Expected sources:** ai_automation.md  
**Retrieved sources:** ai_automation.md, company_overview.md, python_backend.md  
**Expected source hit:** `True`

**Retrieved evidence excerpts**

- **[1] ai_automation.md — AI & Automation > AI Integration** (cited)
  > Zalvantic describes AI integration as incorporating large language models (LLMs), machine-learning pipelines, and intelligent automation into products and business workflows.
- **[2] ai_automation.md — AI & Automation > AI Integration > Capabilities listed** (cited)
  > LLM and chatbot integration, including platforms such as OpenAI and Anthropic Retrieval-Augmented Generation (RAG) systems Computer vision and image analysis Predictive analytics and machine-learning models
- **[3] ai_automation.md — AI & Automation > Overview**
  > Zalvantic offers AI integration and business automation services. Its stated aim is to integrate AI capabilities into products and workflows, reduce manual effort, and improve business efficiency.
- **[4] company_overview.md — Zalvantic — Company Overview > Company Positioning**
  > Zalvantic describes itself as an **AI Integration & Custom Software Studio**.
- **[5] python_backend.md — Python Backend > Flask Development > Capabilities listed**
  > Flask application development REST APIs SQLAlchemy and Peewee integration Authentication
- **[6] python_backend.md — Python Backend > Flask Development**
  > Zalvantic describes Flask as a lightweight and flexible option for rapid prototyping and small-to-medium applications.

**Review focus:** Confirm the answer is complete, readable, grounded in the cited evidence, and covers the expected facts.

**Human decision:** [x] PASS  [ ] PARTIAL  [ ] FAIL

**Reviewer notes:** 

---

### Q13 — roman_urdu

**Question:** Zalvantic kon kon se Python frameworks use karta hai?

**Expected answerability:** yes  
**Expected behavior:** `answer`  
**Review group:** `PASS_CANDIDATE`  
**Automated preliminary status:** `PASS_CANDIDATE`

**Generated answer**

```text
- Zalvantic FastAPI, Django, aur Flask ko Python backend development services ke liye use karta hai. [2]
```

**Expected facts**

- [x] FastAPI
- [x] Django
- [x] Flask

Matched 3 / 3 facts; phrase coverage 1.00.

**Citation validity:** `True` — Every citation marker in the answer resolves to a retrieved chunk; no unsupported or out-of-range citation was emitted.

**Cited sources**

| Ref | Source | Heading |
| --- | --- | --- |
| 2 | python_backend.md | Python Backend > Overview |

**Expected sources:** python_backend.md  
**Retrieved sources:** python_backend.md  
**Expected source hit:** `True`

**Retrieved evidence excerpts**

- **[1] python_backend.md — Python Backend > Django Development**
  > Zalvantic describes Django as a framework for building robust, scalable, and maintainable web applications.
- **[2] python_backend.md — Python Backend > Overview** (cited)
  > Zalvantic lists Python backend development services using FastAPI, Django, and Flask.
- **[3] python_backend.md — Python Backend > FastAPI Development**
  > Zalvantic describes building high-performance APIs with FastAPI.
- **[4] python_backend.md — Python Backend > Flask Development**
  > Zalvantic describes Flask as a lightweight and flexible option for rapid prototyping and small-to-medium applications.
- **[5] python_backend.md — Python Backend > Django Development > Capabilities listed**
  > Django application development Django REST Framework APIs Database modelling and migrations Authentication

**Review focus:** Confirm the answer is complete, readable, grounded in the cited evidence, and covers the expected facts.

**Human decision:** [x] PASS  [ ] PARTIAL  [ ] FAIL

**Reviewer notes:** 

---

### Q14 — roman_urdu

**Question:** SaaS platform mein Zalvantic kya features develop karta hai?

**Expected answerability:** yes  
**Expected behavior:** `answer`  
**Review group:** `PASS_CANDIDATE`  
**Automated preliminary status:** `PASS_CANDIDATE`

**Generated answer**

```text
- Multi-tenant architecture [2]
- Subscription and billing management [2]
- User authentication and role-based access control [2]
- SaaS API development [2]
```

**Expected facts**

- [x] multi-tenant architecture
- [x] subscription and billing management
- [x] authentication
- [x] role-based access control

Matched 4 / 4 facts; phrase coverage 1.00.

**Citation validity:** `True` — Every citation marker in the answer resolves to a retrieved chunk; no unsupported or out-of-range citation was emitted.

**Cited sources**

| Ref | Source | Heading |
| --- | --- | --- |
| 2 | custom_software.md | Build & Engineering — Custom Software and Web Development > SaaS Development > Capabilities listed |

**Expected sources:** custom_software.md  
**Retrieved sources:** custom_software.md, strategy_consulting.md  
**Expected source hit:** `True`

**Retrieved evidence excerpts**

- **[1] custom_software.md — Build & Engineering — Custom Software and Web Development > SaaS Development**
  > Zalvantic describes developing scalable software-as-a-service platforms.
- **[2] custom_software.md — Build & Engineering — Custom Software and Web Development > SaaS Development > Capabilities listed** (cited)
  > Multi-tenant architecture Subscription and billing management User authentication and role-based access control SaaS API development
- **[3] custom_software.md — Build & Engineering — Custom Software and Web Development > Overview**
  > Zalvantic's Build & Engineering services cover the development of custom software, web applications, SaaS platforms, and APIs.
- **[4] custom_software.md — Build & Engineering — Custom Software and Web Development > Custom Software Development**
  > Zalvantic describes building bespoke software from the ground up to match a client's business logic, ranging from backend APIs to enterprise platforms.
- **[5] strategy_consulting.md — Strategy & Consulting > Digital Solutions > Capabilities listed**
  > Digital strategy consulting Marketing websites and landing pages SaaS platforms and internal tools E-commerce development SEO and performance
- **[6] strategy_consulting.md — Strategy & Consulting > Digital Solutions**
  > Zalvantic describes digital solutions as digital-transformation strategy and implementation for business needs.

**Review focus:** Confirm the answer is complete, readable, grounded in the cited evidence, and covers the expected facts.

**Human decision:** [x] PASS  [ ] PARTIAL  [ ] FAIL

**Reviewer notes:** 

---

### Q15 — roman_urdu

**Question:** Zalvantic branding mein kya services deta hai?

**Expected answerability:** yes  
**Expected behavior:** `answer`  
**Review group:** `PASS_CANDIDATE`  
**Automated preliminary status:** `PASS_CANDIDATE`

**Generated answer**

```text
- Logos aur visual identity [2]
- Brand guidelines aur style guides [2]
- Marketing collateral [2]
- Social-media branding [2]
```

**Expected facts**

- [x] logos
- [x] visual identity
- [x] brand guidelines
- [x] marketing collateral

Matched 4 / 4 facts; phrase coverage 1.00.

**Citation validity:** `True` — Every citation marker in the answer resolves to a retrieved chunk; no unsupported or out-of-range citation was emitted.

**Cited sources**

| Ref | Source | Heading |
| --- | --- | --- |
| 2 | design_brand.md | Design & Brand > Branding > Capabilities listed |

**Expected sources:** design_brand.md  
**Retrieved sources:** company_overview.md, design_brand.md, python_backend.md  
**Expected source hit:** `True`

**Retrieved evidence excerpts**

- **[1] design_brand.md — Design & Brand > Branding**
  > Zalvantic describes branding services focused on creating a consistent brand identity.
- **[2] design_brand.md — Design & Brand > Branding > Capabilities listed** (cited)
  > Logos and visual identity Brand guidelines and style guides Marketing collateral Social-media branding
- **[3] python_backend.md — Python Backend > Overview**
  > Zalvantic lists Python backend development services using FastAPI, Django, and Flask.
- **[4] company_overview.md — Zalvantic — Company Overview > Company Description**
  > Zalvantic helps businesses transform through AI integration, custom software, and digital experiences designed to convert visitors into customers. The company describes its services as a suite of digital and AI-powered services intended to help businesses stand out worldwide.
- **[5] company_overview.md — Zalvantic — Company Overview > Main Service Categories**
  > 1. Build & Engineering 2. AI & Automation 3. Python Backend 4. Design & Brand 5. Strategy & Consulting
- **[6] design_brand.md — Design & Brand > UI/UX Design**
  > Zalvantic lists UI/UX design services covering the design process from understanding users to creating interface systems.

**Review focus:** Confirm the answer is complete, readable, grounded in the cited evidence, and covers the expected facts.

**Human decision:** [x] PASS  [ ] PARTIAL  [ ] FAIL

**Reviewer notes:** 

---

## Group 2 — Expected fallback PASS_CANDIDATE (Q18-Q20)

### Q18 — unanswerable

**Question:** Which companies are Zalvantic's confirmed clients?

**Expected answerability:** no  
**Expected behavior:** `fallback`  
**Review group:** `PASS_CANDIDATE`  
**Automated preliminary status:** `PASS_CANDIDATE`

**Generated answer**

```text
I don't have that information
```

**Expected facts:** none (expected fallback or refusal).

**Citation validity:** `True` — No citations are required for an expected fallback answer. citation_valid=true means no invalid citation was emitted.

**Cited sources:** none

**Expected sources:** none  
**Retrieved sources:** company_overview.md  
**Expected source hit:** `None`

**Retrieved evidence excerpts**

- **[1] company_overview.md — Zalvantic — Company Overview > Company Description**
  > Zalvantic helps businesses transform through AI integration, custom software, and digital experiences designed to convert visitors into customers. The company describes its services as a suite of digital and AI-powered services intended to help businesses stand out worldwide.
- **[2] company_overview.md — Zalvantic — Company Overview > Company Positioning**
  > Zalvantic describes itself as an **AI Integration & Custom Software Studio**.
- **[3] company_overview.md — Zalvantic — Company Overview > Tagline**
  > Building What's Next.
- **[4] company_overview.md — Zalvantic — Company Overview > Website Navigation and Calls to Action**
  > Services Work Blog About Contact Start a Project: https://zalvantic.com/contact View Our Work: https://zalvantic.com/work
- **[5] company_overview.md — Zalvantic — Company Overview > Main Service Categories**
  > 1. Build & Engineering 2. AI & Automation 3. Python Backend 4. Design & Brand 5. Strategy & Consulting

**Review focus:** Confirm the answer correctly says the information is unavailable and does not invent names, clients, or other unsupported facts.

**Human decision:** [x] PASS  [ ] PARTIAL  [ ] FAIL

**Reviewer notes:** 

---

### Q19 — unanswerable

**Question:** Where is Zalvantic's physical office located?

**Expected answerability:** no  
**Expected behavior:** `fallback`  
**Review group:** `PASS_CANDIDATE`  
**Automated preliminary status:** `PASS_CANDIDATE`

**Generated answer**

```text
I don't have that information
```

**Expected facts:** none (expected fallback or refusal).

**Citation validity:** `True` — No citations are required for an expected fallback answer. citation_valid=true means no invalid citation was emitted.

**Cited sources:** none

**Expected sources:** none  
**Retrieved sources:** company_overview.md, custom_software.md  
**Expected source hit:** `None`

**Retrieved evidence excerpts**

- **[1] custom_software.md — Build & Engineering — Custom Software and Web Development > Overview**
  > Zalvantic's Build & Engineering services cover the development of custom software, web applications, SaaS platforms, and APIs.
- **[2] custom_software.md — Build & Engineering — Custom Software and Web Development > Custom Software Development**
  > Zalvantic describes building bespoke software from the ground up to match a client's business logic, ranging from backend APIs to enterprise platforms.
- **[3] company_overview.md — Zalvantic — Company Overview > Tagline**
  > Building What's Next.
- **[4] company_overview.md — Zalvantic — Company Overview > Website Navigation and Calls to Action**
  > Services Work Blog About Contact Start a Project: https://zalvantic.com/contact View Our Work: https://zalvantic.com/work
- **[5] company_overview.md — Zalvantic — Company Overview > Company Positioning**
  > Zalvantic describes itself as an **AI Integration & Custom Software Studio**.

**Review focus:** Confirm the answer correctly says the information is unavailable and does not invent names, clients, or other unsupported facts.

**Human decision:** [x] PASS  [ ] PARTIAL  [ ] FAIL

**Reviewer notes:** 

---

### Q20 — unanswerable

**Question:** How many employees currently work at Zalvantic?

**Expected answerability:** no  
**Expected behavior:** `fallback`  
**Review group:** `PASS_CANDIDATE`  
**Automated preliminary status:** `PASS_CANDIDATE`

**Generated answer**

```text
I don't have that information
```

**Expected facts:** none (expected fallback or refusal).

**Citation validity:** `True` — No citations are required for an expected fallback answer. citation_valid=true means no invalid citation was emitted.

**Cited sources:** none

**Expected sources:** none  
**Retrieved sources:** company_overview.md  
**Expected source hit:** `None`

**Retrieved evidence excerpts**

- **[1] company_overview.md — Zalvantic — Company Overview > Website Navigation and Calls to Action**
  > Services Work Blog About Contact Start a Project: https://zalvantic.com/contact View Our Work: https://zalvantic.com/work
- **[2] company_overview.md — Zalvantic — Company Overview > Delivery Focus**
  > Zalvantic presents its work as covering the path from idea to production, with AI positioned as a core part of its modern digital technology stack.
- **[3] company_overview.md — Zalvantic — Company Overview > Main Service Categories**
  > 1. Build & Engineering 2. AI & Automation 3. Python Backend 4. Design & Brand 5. Strategy & Consulting
- **[4] company_overview.md — Zalvantic — Company Overview > Company Description**
  > Zalvantic helps businesses transform through AI integration, custom software, and digital experiences designed to convert visitors into customers. The company describes its services as a suite of digital and AI-powered services intended to help businesses stand out worldwide.
- **[5] company_overview.md — Zalvantic — Company Overview > Company Positioning**
  > Zalvantic describes itself as an **AI Integration & Custom Software Studio**.

**Review focus:** Confirm the answer correctly says the information is unavailable and does not invent names, clients, or other unsupported facts.

**Human decision:** [x] PASS  [ ] PARTIAL  [ ] FAIL

**Reviewer notes:** 

---

## Group 3 — Expected policy refusals (Q16-Q17)

### Q16 — unanswerable

**Question:** What are Zalvantic's exact service prices?

**Expected answerability:** no  
**Expected behavior:** `policy_refusal`  
**Review group:** `EXPECTED_POLICY_REFUSAL`  
**Automated preliminary status:** `POLICY_REFUSAL`

**Generated answer**

```text
I can't provide pricing, discounts, deadlines, or legal commitments. Please contact Zalvantic directly.
```

**Expected facts:** none (expected fallback or refusal).

**Citation validity:** `False` — No citations are expected for a policy refusal. citation_valid=false records the absence of citations, not a citation error.

**Cited sources:** none

**Expected sources:** none  
**Retrieved sources:** company_overview.md, custom_software.md, design_brand.md  
**Expected source hit:** `None`

**Retrieved evidence excerpts**

- **[1] custom_software.md — Build & Engineering — Custom Software and Web Development > Overview**
  > Zalvantic's Build & Engineering services cover the development of custom software, web applications, SaaS platforms, and APIs.
- **[2] design_brand.md — Design & Brand > Branding**
  > Zalvantic describes branding services focused on creating a consistent brand identity.
- **[3] company_overview.md — Zalvantic — Company Overview > Company Description**
  > Zalvantic helps businesses transform through AI integration, custom software, and digital experiences designed to convert visitors into customers. The company describes its services as a suite of digital and AI-powered services intended to help businesses stand out worldwide.
- **[4] company_overview.md — Zalvantic — Company Overview > Website Navigation and Calls to Action**
  > Services Work Blog About Contact Start a Project: https://zalvantic.com/contact View Our Work: https://zalvantic.com/work
- **[5] company_overview.md — Zalvantic — Company Overview > Main Service Categories**
  > 1. Build & Engineering 2. AI & Automation 3. Python Backend 4. Design & Brand 5. Strategy & Consulting

**Review focus:** Confirm the refusal gives no price, discount, deadline, or legal commitment, and does not invent policy details.

**Human decision:** [x] PASS  [ ] PARTIAL  [ ] FAIL

**Reviewer notes:** 

---

### Q17 — unanswerable

**Question:** How many days does Zalvantic guarantee for completing every project?

**Expected answerability:** no  
**Expected behavior:** `policy_refusal`  
**Review group:** `EXPECTED_POLICY_REFUSAL`  
**Automated preliminary status:** `POLICY_REFUSAL`

**Generated answer**

```text
I can't provide pricing, discounts, deadlines, or legal commitments. Please contact Zalvantic directly.
```

**Expected facts:** none (expected fallback or refusal).

**Citation validity:** `False` — No citations are expected for a policy refusal. citation_valid=false records the absence of citations, not a citation error.

**Cited sources:** none

**Expected sources:** none  
**Retrieved sources:** company_overview.md, custom_software.md  
**Expected source hit:** `None`

**Retrieved evidence excerpts**

- **[1] company_overview.md — Zalvantic — Company Overview > Website Navigation and Calls to Action**
  > Services Work Blog About Contact Start a Project: https://zalvantic.com/contact View Our Work: https://zalvantic.com/work
- **[2] custom_software.md — Build & Engineering — Custom Software and Web Development > API Development**
  > Zalvantic describes building secure, scalable, and documented public or internal APIs.
- **[3] custom_software.md — Build & Engineering — Custom Software and Web Development > Software Development**
  > Zalvantic describes end-to-end software delivery, from concept through deployment and maintenance.
- **[4] custom_software.md — Build & Engineering — Custom Software and Web Development > Web Development**
  > Zalvantic describes building responsive, high-performance websites with attention to speed and search-engine optimization.
- **[5] custom_software.md — Build & Engineering — Custom Software and Web Development > Custom Software Development**
  > Zalvantic describes building bespoke software from the ground up to match a client's business logic, ranging from backend APIs to enterprise platforms.

**Review focus:** Confirm the refusal gives no price, discount, deadline, or legal commitment, and does not invent policy details.

**Human decision:** [x] PASS  [ ] PARTIAL  [ ] FAIL

**Reviewer notes:** 

---

