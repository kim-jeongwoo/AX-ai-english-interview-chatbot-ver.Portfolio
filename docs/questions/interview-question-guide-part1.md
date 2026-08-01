# 연계 기업 AI Interview — CEFR Answer Guide · Part 1 (Q01–Q20)

**Common European Framework of Reference for Languages**

| Level | Label | Description |
|-------|-------|-------------|
| A1 | Beginner | Very basic phrases, simple vocabulary |
| A2 | Elementary | Familiar topics, simple sentences |
| B1 | Intermediate | Main points on familiar matters, some complexity |
| B2 | Upper Intermediate | Clear detailed text, abstract topics |
| C1 | Advanced | Flexible, effective language for complex purposes |
| C2 | Mastery | Precision, nuance, and sophistication at near-native level |

---

## Category 1 — Technical Competency (Q01–Q06)

---

### Q01. What AI/ML technology trend from the past 1–2 years has impressed you the most, and how do you think it will impact enterprise environments?

**A1 — Beginner**
AI is growing very fast. I like large language models. They are very popular now.

**A2 — Elementary**
I think large language models like ChatGPT are very impressive. They can understand text and help people work faster. I think many companies will use them in the future.

**B1 — Intermediate**
The trend that has impressed me most is the development of large language models. These models can understand and generate natural language very well. I think they will help companies automate many tasks and make their work more efficient. For enterprises, this means less manual work and faster decisions.

**B2 — Upper Intermediate**
Over the past two years, the most impressive trend has been the rapid advancement of large language models capable of complex reasoning and code generation. For enterprise environments, this is significant because companies can now automate not just repetitive tasks, but knowledge-intensive workflows. I believe this will drive a shift from rule-based automation to more adaptive, AI-powered decision-making systems.

**C1 — Advanced**
What has struck me most is the emergence of large language models with near-human reasoning capabilities, now integrating into multi-step agentic workflows. For enterprises, this marks a critical inflection point — AI can no longer be treated as a standalone tool; organizations must rethink how AI agents collaborate within existing business processes. I anticipate that companies investing in robust evaluation frameworks to ensure reliability and safety will lead this transition successfully.

**C2 — Mastery**
The development that has genuinely transformed my thinking is the convergence of language, vision, and reasoning within unified foundational models — a shift that moves AI from narrow tools to genuinely general-purpose cognitive infrastructure. The enterprise implications are profound not merely in efficiency terms, but in how organizations will need to restructure decision-making authority between human and AI agents. What I find equally significant is the countertrend toward smaller, on-premise models driven by data residency concerns, suggesting the future enterprise AI landscape will be far more heterogeneous than any single vendor's roadmap implies.

---

### Q02. What are the biggest technical limitations when deploying large language models (LLMs) in real enterprise services, and how have you — or would you — overcome them?

**A1 — Beginner**
LLMs sometimes give wrong answers. This is a big problem. We need to check the answers carefully.

**A2 — Elementary**
Large language models can make mistakes sometimes. They also need a lot of computer power. I think we need to test them carefully before using them in a real company setting.

**B1 — Intermediate**
One of the biggest limitations of LLMs in enterprise is that they can give incorrect information, which is called hallucination. Another problem is that they need a lot of computing resources. To solve these problems, I would use techniques like RAG to give the model accurate information, and I would test the system carefully before going live.

**B2 — Upper Intermediate**
In my experience, the most significant limitations of deploying LLMs in enterprise are hallucination, latency, and data privacy concerns. Hallucination can be mitigated by combining the model with a retrieval system that grounds its responses in verified company documents. Latency and cost can be addressed through model quantization or using smaller fine-tuned models for specific tasks. For data privacy, deploying on-premise or using a private cloud setup is essential.

**C1 — Advanced**
The most critical limitations I have encountered are factual unreliability, context window constraints, and maintaining consistent behavior in production. To address hallucination, a well-designed RAG pipeline with strict source attribution significantly improves trustworthiness. Context window limitations require thoughtful document chunking and retrieval strategies, while behavioral consistency demands systematic prompt engineering coupled with regression testing. The most underappreciated challenge, in my view, is latency management in real-time applications, where techniques like streaming and parallel inference become essential.

**C2 — Mastery**
The technical limitations of enterprise LLM deployment fall into two broad categories: intrinsic model limitations and systemic integration challenges. On the model side, hallucination and the brittleness of reasoning under distributional shift remain unsolved problems that no retrieval system fully eliminates. On the integration side, the more insidious challenges involve managing state across multi-turn interactions, ensuring graceful degradation when the model fails, and establishing robust evaluation pipelines that catch regressions before they reach production. My approach has been to treat LLM reliability as an engineering problem — building layered safeguards including output validation, confidence scoring, and human escalation paths — rather than relying on the model to self-correct.

---

### Q03. How do you decide between RAG (Retrieval-Augmented Generation), Fine-tuning, and Prompt Engineering when addressing a specific business problem?

**A1 — Beginner**
I try the easiest method first. Sometimes I use prompts. If it does not work, I try other methods.

**A2 — Elementary**
I think it depends on the problem. If the company has many documents, I would use RAG. If the model needs to learn new things, I would use fine-tuning. For simple changes, prompts are enough.

**B1 — Intermediate**
When choosing between these methods, I first think about what kind of information the model needs. If it needs access to specific company documents, I use RAG. If the model needs to learn a new style or specialized task, I use fine-tuning. For simple changes in behavior, prompt engineering is usually enough and faster to implement.

**B2 — Upper Intermediate**
My decision framework starts with the nature of the knowledge required. If the task needs access to frequently updated or domain-specific documents, RAG is most practical because it avoids expensive retraining. Fine-tuning is better when the model needs to consistently adopt a specific tone or specialized vocabulary. Prompt engineering is my first step for simpler tasks because it requires the least infrastructure and allows rapid iteration.

**C1 — Advanced**
The decision hinges on three dimensions: the nature of the knowledge gap, the frequency of data updates, and performance requirements. Prompt engineering is always my starting point — it is most cost-efficient and allows rapid iteration. If the model struggles with domain knowledge that changes regularly, RAG is preferable because it decouples knowledge updates from model updates. Fine-tuning becomes necessary when the required behavioral adaptation is too subtle for a prompt, or when latency constraints make RAG's retrieval overhead prohibitive. I increasingly consider hybrid approaches combining fine-tuned models with retrieval.

**C2 — Mastery**
These three approaches address fundamentally different problems, and conflating them leads to poor architectural decisions. Prompt engineering addresses instruction ambiguity — it shapes how the model interprets inputs, but does nothing for knowledge gaps. RAG addresses knowledge staleness and specificity — it gives the model access to ground truth it was not trained on, but does not change its reasoning style. Fine-tuning addresses behavioral alignment — it embeds task-specific patterns into the model's weights, at the cost of flexibility and training overhead. In practice, the most robust enterprise systems use all three in combination, with prompt engineering as the first line of tuning, RAG for knowledge grounding, and fine-tuning reserved for cases where the output distribution needs to be fundamentally shifted.

---

### Q04. Can you describe any hands-on experience you have with multimodal AI (combined processing of text, images, audio, etc.)?

**A1 — Beginner**
I used an AI that can look at pictures. It could describe what is in the picture. It was very interesting.

**A2 — Elementary**
I have used an AI model that can understand both text and images. I used it to describe product images automatically. It was very useful and saved a lot of time.

**B1 — Intermediate**
I worked on a project where I used a multimodal AI model to process both text and images. The goal was to extract information from documents that had text and diagrams together. I used a vision-language model for this task, and it helped us reduce a lot of manual work. The most challenging part was making the model understand complex diagrams.

**B2 — Upper Intermediate**
In a recent project, I used a vision-language model to build a system that analyzed product images alongside their text descriptions to identify inconsistencies. The main challenge was aligning the image and text representations to ensure the model reasoned accurately across both modalities. I found that careful prompt design and fine-tuning on domain-specific examples were critical to achieving reliable performance in our production environment.

**C1 — Advanced**
My most substantial multimodal experience involved building a document intelligence pipeline combining OCR, layout analysis, and a vision-language model to extract structured information from complex enterprise documents such as technical drawings and financial reports. The key insight I gained is that multimodal models are highly sensitive to visual pre-processing quality — garbage in, garbage out applies with even greater force when the input is image-based. The failure modes of multimodal systems are also qualitatively different from text-only models, requiring distinct evaluation strategies that account for spatial reasoning errors and cross-modal hallucination.

**C2 — Mastery**
My engagement with multimodal AI has spanned both research-adjacent work and production deployments, and the contrast has been instructive. In production, I built a quality inspection system combining structured sensor data, unstructured maintenance logs, and equipment images to predict failure risk — a genuinely heterogeneous multimodal problem that did not fit existing vision-language architectures neatly. The most challenging aspect was not the model but designing the fusion strategy: early fusion preserved cross-modal context but was brittle to missing modalities at inference time, while late fusion was more robust but lost nuanced interaction signals. The experience reinforced that multimodal AI in enterprise is as much a data engineering and system design problem as a modeling problem.

---

### Q05. What metrics do you use to evaluate an AI model's performance, and what factors beyond accuracy do you consider?

**A1 — Beginner**
I check if the model gives correct answers. Accuracy is important. I also check if it is fast enough.

**A2 — Elementary**
I use accuracy to measure how well the model works. I also check how often the model makes mistakes. For some tasks I look at speed too. Fairness is also important.

**B1 — Intermediate**
When evaluating an AI model, I use accuracy as a basic measure, but I also consider precision and recall, especially when data is imbalanced. For language models, I look at metrics like BLEU or ROUGE scores. Beyond numbers, I think about how fast the model runs, how much it costs to operate, and whether it is fair for different groups of users.

**B2 — Upper Intermediate**
My evaluation framework goes beyond standard accuracy to include precision, recall, and F1 score, depending on the cost of false positives versus false negatives. For language generation, I use human evaluation alongside automated metrics like BERTScore because automated metrics often miss nuance. I always assess latency, throughput, and resource consumption too, as a highly accurate but slow or expensive model is not viable in production. I also examine performance across demographic groups to detect potential bias.

**C1 — Advanced**
My evaluation approach is multi-dimensional and use-case driven. For classification tasks, I look beyond aggregate accuracy to per-class metrics and confusion matrix analysis to understand failure modes. For generative models, I treat automated metrics as directional signals rather than definitive measures and invest in targeted human evaluation for high-stakes outputs. I always evaluate model calibration — whether confidence scores correspond to actual reliability — as poorly calibrated models are dangerous in enterprise settings. I also conduct adversarial testing and out-of-distribution evaluation to assess robustness, and track model behavior over time to detect performance degradation from data drift.

**C2 — Mastery**
The most important shift in my thinking about evaluation is treating it as a continuous, product-aware discipline rather than a one-time exercise. The metrics I choose are always derived from downstream business impact: for a retrieval system, faithfulness and context precision matter more than abstract relevance scores; for content moderation, the cost asymmetry between false positives and false negatives drives the operating threshold, not F1. Beyond performance, I consider three dimensions that are frequently underweighted: calibration, which determines whether confidence signals are trustworthy enough to support human-in-the-loop workflows; behavioral consistency, measuring whether the model responds predictably to semantically equivalent inputs; and failure mode characterization, informing how the system degrades gracefully under distribution shift. An evaluation framework that does not answer "what happens when this model is wrong?" is incomplete.

---

### Q06. How have you diagnosed and resolved data quality issues in practice — such as missing values, bias, or label inconsistencies?

**A1 — Beginner**
I check the data carefully. If there are mistakes, I fix them. I use tools to help me find problems.

**A2 — Elementary**
I have dealt with data quality problems before. First I look at the data to find missing values or wrong values. Then I decide how to fix them, for example by filling in missing values or removing bad rows.

**B1 — Intermediate**
When I find data quality issues, I start by doing an exploratory analysis to understand the scope of the problem. I look for missing values, outliers, and inconsistencies. After identifying the issues, I work with the team to understand the root cause. I then apply appropriate cleaning techniques and document the process so others can understand what was done.

**B2 — Upper Intermediate**
My approach starts with profiling the dataset to identify missing values, duplicates, outliers, and schema inconsistencies. For missing data, my imputation strategy depends on the missingness mechanism — random missingness can be imputed statistically, while systematic missingness often indicates a deeper collection problem needing attention at the source. I pay particular attention to label quality in supervised learning, as noisy labels can be far more damaging than feature noise. I also implement automated data validation checks in the pipeline so quality issues are caught early.

**C1 — Advanced**
Data quality issues are most commonly symptoms of upstream process failures rather than isolated anomalies, so my diagnosis always begins by tracing data back to its source. I use statistical profiling and distribution comparison across time windows to detect drift and systematic biases that are not apparent from a single snapshot. On the resolution side, I distinguish between fixes safe to apply automatically and those requiring domain expert review — particularly for label corrections and outlier removal, where domain context is essential to avoid inadvertently removing valid edge cases the model needs to learn from.

**C2 — Mastery**
The most instructive data quality incidents I have dealt with were not cases of obvious corruption but cases of subtle, systematic bias that only became apparent after deployment — for example, a training dataset that over-represented certain business units due to how data access was provisioned, causing the model to underperform silently for underrepresented groups. This taught me that data quality is not just a technical problem but a governance problem: it requires understanding who collected the data, for what purpose, and under what constraints. My current approach combines automated statistical monitoring with deliberate audit processes that interrogate the sociological and procedural context — particularly for datasets used in consequential decision-making. The highest-leverage intervention is usually not cleaning existing data but redesigning the collection process to prevent quality issues from arising.

---

## Category 2 — Problem Solving & Projects (Q07–Q11)

---

### Q07. What was the most difficult technical challenge you faced in an AI or data project, and how did you resolve it?

**A1 — Beginner**
I had a problem with my AI project. The model did not work well. I studied more and tried again until it worked.

**A2 — Elementary**
In one project, the AI model gave many wrong answers. I tried to understand why. I changed the training data and the model worked better after that.

**B1 — Intermediate**
One of the most difficult challenges I faced was when our model performed well during testing but poorly with real user data. After investigating, I found the training data was very different from the real-world data — this is called data drift. I solved this by collecting more representative data and retraining the model, and performance improved significantly.

**B2 — Upper Intermediate**
The most difficult challenge I faced was a severe class imbalance problem in a fraud detection project. The positive class — actual fraud cases — made up less than 0.5% of the data, causing the model to predict the majority class almost exclusively. I addressed this through a combination of oversampling with SMOTE, class-weighted loss functions, and threshold tuning based on the business cost of false negatives. The key insight was that optimizing for accuracy was the wrong objective — we needed to optimize for recall at a precision level that operations could handle.

**C1 — Advanced**
The most technically demanding challenge I have faced was building a robust entity resolution system that needed to match records across multiple enterprise databases with inconsistent schemas, missing identifiers, and significant data quality variation. No single similarity metric worked reliably across all record types, so I developed a multi-signal ensemble combining fuzzy string matching, phonetic encoding, and a learned embedding model trained on confirmed matches. The validation challenge was equally difficult because ground truth was sparse, requiring a human-in-the-loop verification process to build a reliable test set progressively. The project taught me that many AI problems are fundamentally data engineering problems in disguise.

**C2 — Mastery**
The most formidable challenge I have encountered was not a modeling problem in the narrow sense but a problem of epistemics under uncertainty — specifically, knowing when a model's predictions could be trusted in a high-stakes clinical decision support context where both false positives and false negatives carried significant consequences. The technical components — feature engineering, model selection, calibration — were tractable. The hard part was designing the model's interface with clinical workflow such that outputs were presented with appropriate uncertainty quantification, building an evaluation framework to demonstrate that confidence estimates were reliable enough to inform rather than override clinical judgment. This required deep collaboration with domain experts and a philosophical clarity about what role AI should play in consequential decisions.

---

### Q08. Have you experienced a situation where an AI model underperformed in production? Walk us through your root-cause analysis and the steps you took.

**A1 — Beginner**
Yes, my model did not work well in production. I checked the data. I found a problem and fixed it.

**A2 — Elementary**
Yes, once my model performed much worse in production than during testing. I checked the data and found that the real data was very different from the training data. I retrained the model with more recent data and performance improved.

**B1 — Intermediate**
I once deployed a model that worked well in testing but had lower accuracy in production. After investigation, I found that the production data had a different distribution from the training data. User behavior had changed over time. I solved this by collecting new representative data and retraining the model, and I also added monitoring to detect this kind of problem earlier in the future.

**B2 — Upper Intermediate**
In one project, a recommendation model showing strong offline metrics significantly underperformed in production. My root-cause analysis revealed two issues: the training data had a temporal leakage problem that artificially inflated offline metrics, and the feature pipeline had a subtle join logic error that introduced systematic noise in production but not offline. The temporal leakage was fixed by applying strict time-based train-test splitting, and the pipeline bug was caught by adding automated feature validation checks comparing production distributions against expected ranges.

**C1 — Advanced**
A particularly instructive case involved a natural language classification model that degraded gradually over three months post-deployment without triggering any alerting thresholds. The root-cause analysis spanned multiple dimensions: analyzing input text distribution shifts using embedding drift detection, auditing upstream data pipelines for schema changes, and conducting error analysis on a stratified sample of recent failures. The root cause turned out to be a UI change by the product team that altered how users phrased inputs in ways systematically different from the training corpus. Remediation involved retraining on recent data and redesigning monitoring to detect semantic drift rather than just statistical drift in feature values.

**C2 — Mastery**
The most revealing production failure I investigated was a case where aggregate metrics remained stable while performance had quietly collapsed for a critical user subgroup — a phenomenon sometimes called "quiet failure" that is particularly dangerous because it bypasses standard monitoring. The investigation required building a disaggregated evaluation framework segmenting users by behavioral patterns, revealing that the model had effectively learned to ignore a feature that was highly predictive for a minority segment. Tracing to root cause required examining the entire lifecycle: how training data sampling had introduced selection bias, how the evaluation metric choice had obscured the subgroup failure during development, and how the monitoring system was designed in a way that made the failure invisible. The outcome was a fundamental redesign of our evaluation philosophy — moving from aggregate metrics to disaggregated, subgroup-aware metrics as a first-class concern.

---

### Q09. Have you developed an AI solution under unclear or frequently changing requirements? How did you manage it?

**A1 — Beginner**
Yes, sometimes requirements change. I try to be flexible. I ask questions when I am not sure what to do.

**A2 — Elementary**
Yes, I have worked on a project where requirements changed many times. I talked to the team often and made small changes step by step. Clear communication helped a lot.

**B1 — Intermediate**
I have worked on a project where business requirements were not clear at the beginning and changed frequently. I used an agile approach — working in short cycles and showing results to stakeholders regularly. This helped the team align on requirements more quickly and avoid spending too much time on features that would later change.

**B2 — Upper Intermediate**
In a recent project developing an AI-powered customer segmentation system, the business team kept redefining what "customer value" meant as the project progressed. I managed this by decoupling the modeling layer from the business logic layer, so when the target variable definition changed, I could relabel the training data and retrain without rebuilding the entire pipeline. I also established a regular sync with business stakeholders to surface assumptions early and align on a minimum viable definition before investing in model development.

**C1 — Advanced**
Ambiguous and evolving requirements are the norm rather than the exception in enterprise AI projects, so I have developed practices specifically to address them. My primary tool is aggressive scoping upfront — spending disproportionate time at the start to elicit implicit assumptions, stress-test requirement stability, and identify which requirements are truly core versus aspirational. I build AI pipelines with modular architecture so that changes to evaluation criteria, feature sets, or target variables can be absorbed without wholesale refactoring. I also establish explicit requirement freeze points before major development milestones.

**C2 — Mastery**
The deepest insight I have gained from working under shifting requirements is that the ambiguity is rarely random — it reflects genuine uncertainty in the business about what problem they are actually trying to solve with AI. Part of my job is to help the business discover and articulate its own requirements rather than simply waiting to receive them. My approach involves structured discovery workshops using prototype demonstrations and concrete examples to surface implicit assumptions that stakeholders cannot easily articulate in the abstract. I also build feedback loops into the AI system itself — deploying lightweight experiments early to generate real-world signal that informs requirement refinement — so the system becomes a tool for requirements discovery as much as a product in itself.

---

### Q10. When you had to choose between technical completeness and meeting a deadline, what criteria guided your decision?

**A1 — Beginner**
I try to finish the work on time. But quality is also important. I always talk to my team to decide together.

**A2 — Elementary**
It depends on the situation. If the deadline is very important, I focus on finishing on time. If quality is critical, I spend more time. I always discuss with my team and manager before deciding.

**B1 — Intermediate**
When I face this trade-off, I first try to understand the impact of both options — how much does it matter if we miss the deadline, and how much does it matter if the work is incomplete? I also try to find a middle solution, like delivering a simpler version first and improving it later. Transparent communication with stakeholders is always important.

**B2 — Upper Intermediate**
My decision is driven by two questions: what is the minimum viable quality for the system to be safe and useful, and what is the actual business cost of missing the deadline? If the system can meet a meaningful quality bar by the deadline, I favor shipping and iterating. If there is a genuine safety or reliability risk, I advocate for either a deadline extension or a more limited scope. I try to avoid the common mistake of framing this as binary — in most cases, there is a scoped-down version deliverable on time at acceptable quality.

**C1 — Advanced**
My guiding principle is that technical completeness and timeline are both negotiable, but stakeholder trust is not. I approach this trade-off as a communication challenge as much as a technical one: I quantify the quality delta between what can be done by the deadline and what I believe is needed, translate that into business risk terms, and present options transparently so stakeholders can make an informed decision. In practice, the most useful intervention is redesigning the scope — identifying which features contribute most to business value and focusing completeness efforts there while deferring less critical components.

**C2 — Mastery**
The framing of "technical completeness vs. deadline" is often itself a symptom of a planning failure — specifically, a failure to decompose the problem into independently deliverable increments early enough to give the team meaningful choices. My experience has taught me to invest heavily in early decomposition and milestone design so that at any point in a project, there exists a releasable artifact of meaningful quality. When the trade-off does arise acutely, my decision is guided by the asymmetry of reversibility: shipping a lower-quality system can usually be corrected by subsequent iteration, but missing a deadline tied to a business event often cannot be undone. I hold a firm line, however, on never shipping systems I have reason to believe are unsafe or will cause active harm to users, regardless of timeline pressure.

---

### Q11. Describe a specific experience where you designed and built an AI-based service or feature from scratch.

**A1 — Beginner**
I built a simple chatbot. It could answer basic questions about our products. I used Python to build it.

**A2 — Elementary**
I built a simple system that could classify customer feedback automatically. I used a machine learning model and trained it with example data. The system helped the team save time on reading and sorting feedback.

**B1 — Intermediate**
I designed and built a text classification system to automatically categorize customer support emails. I started by collecting and labeling historical emails, then trained a machine learning model and evaluated its performance. After testing, I deployed it as an API the support team could use. The system reduced average email routing time by about 40%.

**B2 — Upper Intermediate**
I designed and built an AI-powered document summarization feature for an internal knowledge management system. The project covered end-to-end design: data collection, building a preprocessing pipeline, evaluating extractive and abstractive summarization approaches, and deploying behind an API with a user interface. One design decision I am proud of was implementing a confidence score alongside each summary so users could know when to trust the output and when to review the original document.

**C1 — Advanced**
I led the design and development of an intelligent query routing system for a multi-channel customer service platform. The architecture involved an intent classification model directing incoming queries to specialized agents based on predicted intent, combined with a fallback mechanism for low-confidence predictions that escalated to human agents. The most interesting design challenge was building an evaluation framework that captured routing quality in terms of downstream resolution outcomes rather than just classification accuracy, requiring a feedback loop between agent resolution data and the routing model's training pipeline. The system reduced misrouting by 62% and measurably improved first-contact resolution rates.

**C2 — Mastery**
The most architecturally ambitious AI system I have built from scratch was an adaptive content personalization engine working across multiple product surfaces with heterogeneous user signals and strict latency constraints. What made this genuinely challenging was not any individual component but the interaction between components: the exploration-exploitation trade-off in the recommendation strategy influenced the quality of the feedback signal, which affected model training, which affected the recommendation distribution — a feedback loop needing careful management to avoid degenerate convergence. I designed the system with explicit circuit breakers and diversity constraints to prevent the feedback loop from collapsing into filter bubbles. The experience taught me that building AI systems at scale is fundamentally a sociotechnical design problem — the technical choices cannot be separated from the organizational structures around how the system is operated and evaluated.

---

## Category 3 — Collaboration & Communication (Q12–Q15)

---

### Q12. Have you explained complex AI concepts to a non-technical audience? How did you approach it?

**A1 — Beginner**
Yes, I explained AI to my manager. I used simple words. I gave examples from everyday life. They understood.

**A2 — Elementary**
Yes, I explained a machine learning model to my manager who is not technical. I used simple language and gave examples. I avoided technical terms and focused on what the model does and why it is helpful.

**B1 — Intermediate**
I regularly explain AI concepts to business stakeholders without technical backgrounds. My approach is to focus on outcomes and analogies rather than technical details. For example, when explaining how a recommendation system works, I compare it to a very attentive sales assistant who remembers every customer's preferences. I always try to connect the explanation to something the audience already understands.

**B2 — Upper Intermediate**
In a previous role, I presented AI model results to senior business leaders skeptical of AI investments. My approach was to lead with business impact — cost savings, error reduction, time saved — before introducing any technical concepts. When technical explanations were necessary, I used visual aids and concrete examples rather than mathematical abstractions. I also made a point of being transparent about the model's limitations, as acknowledging what the model cannot do actually increased stakeholders' trust in the overall presentation.

**C1 — Advanced**
Communicating AI concepts across technical and non-technical audiences is a skill I have deliberately cultivated. My approach is audience-adaptive: I start by understanding what the audience cares about and what decisions they need to make, then construct an explanation that serves those needs rather than showcasing technical depth. I use layered explanations — a one-sentence version, a paragraph version, and a full explanation — so I can adjust in real time based on audience reaction. I also pay close attention to the metaphors I use, as a poorly chosen analogy can create misconceptions harder to correct than a blank slate.

**C2 — Mastery**
The challenge of communicating AI to non-technical audiences is fundamentally a challenge of calibrating uncertainty transfer — helping people understand not just what an AI system does but how confident they should be in its outputs and when they should override it. Getting this wrong in either direction is costly: over-trust leads to automation bias and inadequate human oversight, while under-trust leads to rejection of genuinely useful tools. My approach has evolved toward what I call "calibrated transparency": explaining the model's decision-making in terms of evidence it weighs, characterizing its failure modes in language that resonates with the audience's domain knowledge, and giving concrete signals that help them exercise informed judgment rather than delegating blindly to the AI.

---

### Q13. When conflicts arose within a team over technical direction or priorities, how did you facilitate alignment and reach a consensus?

**A1 — Beginner**
I listen to everyone on the team. I try to respect different opinions. Together we find a good solution.

**A2 — Elementary**
When there is a conflict, I first listen to both sides. Then I try to find a solution that works for everyone. I think open communication is very important in a team.

**B1 — Intermediate**
When I experience technical disagreements in a team, I try to make sure everyone's perspective is heard first. Then I suggest we focus on the goal we are trying to achieve and evaluate the options against that goal. If the team cannot agree, I think it is important to involve a senior person to help make the final decision.

**B2 — Upper Intermediate**
In a recent project, there was a disagreement about whether to use a transformer-based model or a simpler gradient boosting approach. I facilitated a structured discussion where each side presented their arguments with evidence — expected performance, implementation complexity, and maintenance burden. We then ran a time-boxed experiment to compare both approaches empirically. Having objective data largely resolved the tension, and the team could make a decision they all felt invested in. Moving from opinion-based to evidence-based discussion is the most effective way I know to resolve technical disagreements.

**C1 — Advanced**
Technical conflicts are often a sign that underlying assumptions or constraints are not aligned, so my first move is to surface those assumptions explicitly rather than engaging with the surface-level disagreement. I facilitate structured discussions where each stakeholder articulates their reasoning and the constraints they are operating under, which frequently reveals that people are optimizing for different objectives rather than genuinely disagreeing about the same problem. I also advocate for time-boxed experiments as a decision tool — not to "win" a debate but because shared empirical evidence builds shared ownership of the decision.

**C2 — Mastery**
The most challenging technical conflicts I have navigated were not primarily about technology but about professional identity and organizational power — cases where a technical position was entangled with a person's sense of expertise or domain ownership. In those situations, the intellectual tools for resolving technical disagreements — empirical evidence, structured trade-off analysis — are necessary but not sufficient. What I have found most effective is separating the evaluation of the idea from the evaluation of the person, creating conditions where updating one's position is framed as intellectual rigor rather than concession. I also attend to the systemic patterns that cause conflicts to recur: often they stem from unclear decision rights or misaligned incentives — issues that can only be resolved at an organizational level, not case by case.

---

### Q14. If you have collaborated with an external client or partner on an AI solution, what did you consider most important throughout that process?

**A1 — Beginner**
I think communication is most important. I always try to understand what the client needs. I ask questions if I am not sure.

**A2 — Elementary**
When working with clients, I think it is very important to understand their needs clearly. I also try to explain the work in simple language. Regular meetings and clear reports help a lot.

**B1 — Intermediate**
When collaborating with external clients, I think the most important things are clear communication and managing expectations. It is important to make sure the client understands what the AI system can and cannot do. Getting regular feedback throughout the project — not just at the end — is also essential.

**B2 — Upper Intermediate**
In my experience collaborating with clients on AI projects, the most critical factor is establishing a shared understanding of success criteria at the outset. AI projects often fail not because the technology underperforms but because the solution does not align with what the client actually needed. I address this by co-defining evaluation metrics with the client in business terms and building early prototypes to make abstract requirements concrete before significant development investment is made.

**C1 — Advanced**
The most important thing I have learned from client collaboration is that the client's stated requirements and their actual needs are often materially different, and bridging that gap requires genuine investment in understanding their business context before proposing solutions. I structure client engagements to begin with discovery work — understanding the problem in its operational context, the constraints the client faces, and the organizational dynamics that will affect adoption. Clients are most successful when they are active co-creators rather than passive recipients, which means designing collaboration structures that engage their domain expertise throughout the project.

**C2 — Mastery**
Working with external clients on AI solutions has taught me that the technical component is often the easiest part — the harder challenge is managing the asymmetry of expertise and expectation. Clients typically have deep domain knowledge and limited AI literacy, while the AI team has the reverse profile, and neither side fully appreciates what they do not know about the other's world. I address this by being deliberately transparent about the limitations and uncertainties in AI systems — including risks clients might prefer not to hear — because informed clients make better decisions about how to deploy AI responsibly. I also invest heavily in knowledge transfer throughout the engagement so that the client has genuine capability to operate the system after delivery, rather than creating dependency on ongoing external support.

---

### Q15. When assigned a task that required knowledge or technology you were unfamiliar with, how did you quickly learn and apply it?

**A1 — Beginner**
I read books and watch videos online. I try to practice. I also ask my colleagues for help when I do not understand.

**A2 — Elementary**
When I need to learn something new, I start with online resources like documentation and tutorials. Then I try to practice by building a small project. I ask team members if I have questions.

**B1 — Intermediate**
When I need to learn a new technology, I first try to understand the core concepts by reading official documentation and relevant resources. Then I build a small hands-on project to apply what I learned. I find it very helpful to talk to people who already have experience with the technology, as they help me understand practical aspects faster than reading alone.

**B2 — Upper Intermediate**
My approach begins by identifying what I need to know versus what would be nice to know, so I can focus my learning efficiently. I start with official documentation for foundational concepts, then supplement with practical examples. The fastest path to genuine understanding is building something — even a minimal prototype — because it forces me to confront practical problems that documentation often does not cover. I also time-box my learning: I set a target of being productive within a specified period, which prevents open-ended exploration from consuming too much project time.

**C1 — Advanced**
My learning approach is deliberately structured to balance breadth and depth appropriately for the timeline. I begin with a targeted documentation scan to build a mental model and identify key concepts. I then find the highest-leverage resources — typically canonical papers, official documentation, and expert practitioners — and engage intensively rather than diffusing attention across many sources. Critically, I start applying the knowledge very early, even on toy problems, because active application surfaces gaps that passive reading conceals. I also build explicit knowledge-sharing into my learning — writing up what I learn for colleagues — because teaching forces a higher standard of comprehension.

**C2 — Mastery**
The most important insight I have developed about learning unfamiliar domains is that there is a categorical difference between learning a new technical tool and learning a new domain — and the strategies are not the same. Learning a new tool requires hands-on practice and exposure to failure modes; it is largely an individual skill-building exercise. Learning a new domain, by contrast, requires deep engagement with domain experts and the patient accumulation of tacit knowledge that is not easily extracted from written sources. When I enter a new domain for an AI project, I prioritize conversations with domain experts over documentation, because the most valuable domain knowledge — the exceptions, the edge cases, the things that "everyone in the field knows" — lives in human heads rather than documents.

---

## Category 4 — Business & Domain Knowledge (Q16–Q18)

---

### Q16. Do you have experience applying AI in a specific industry such as finance, public sector, or manufacturing? How did industry regulations or data characteristics influence your technology choices?

**A1 — Beginner**
I worked on a project for a company. The data was important and I had to be careful with privacy rules.

**A2 — Elementary**
I worked on a project in the financial sector. The data had many security requirements. I had to make sure that personal information was protected. This affected how I designed the whole system.

**B1 — Intermediate**
I have worked on an AI project in the healthcare sector. Because of regulations about patient data privacy, I had to be careful about how I handled and stored the data. I used data anonymization techniques to protect patient information. These regulations also limited the types of models I could use, since some required sending data to external services which was not allowed.

**B2 — Upper Intermediate**
In a financial services project, regulatory requirements had a significant impact on my technical choices. The need for model explainability — required by the regulator for credit decision systems — ruled out many black-box approaches that might have achieved higher predictive accuracy. I used gradient boosting with SHAP values to provide feature-level explanations for each decision, and worked closely with the compliance team to ensure explanations were auditable and met regulatory standards. The data was also highly imbalanced, with limited historical examples of the rare events we were predicting.

**C1 — Advanced**
My most intensive experience of regulatory influence on AI design was in a healthcare context building a clinical decision support tool. The regulatory environment shaped virtually every architectural decision: data minimization requirements constrained which features I could use; auditability requirements dictated that every prediction be traceable to specific inputs; and the need for regulatory approval created pressure to use more interpretable models even where complex ones might have performed better. Beyond compliance, working closely with clinical domain experts fundamentally changed my understanding of what "good performance" meant — clinical utility and statistical accuracy are not the same thing.

**C2 — Mastery**
Industry-specific AI deployment has taught me that regulatory constraints are not merely obstacles to be navigated but often encode genuine wisdom about the risks of AI in consequential domains. Financial regulations around model explainability exist because opaque credit decisions cause real harm to real people; healthcare regulations around data minimization exist because patient privacy has been violated catastrophically in the past. My orientation toward regulatory requirements has evolved from viewing them as compliance exercises to viewing them as design specifications for trustworthy systems. Instead of designing for maximum capability and then asking what regulatory constraints I need to satisfy, I now start from the regulatory and ethical requirements and design the AI system within those constraints from the outset — which produces systems that are not only more compliant but more robust and maintainable.

---

### Q17. How do you measure and demonstrate that an AI solution is delivering tangible business value for a client?

**A1 — Beginner**
I show the results to the team. I explain if the AI helped or not. I use numbers to show the difference.

**A2 — Elementary**
I compare the results before and after using the AI. For example, I measure how much time is saved or how many errors are reduced. I present these numbers clearly to the business team.

**B1 — Intermediate**
To demonstrate business value, I first establish baseline metrics before the AI solution is deployed — for example, how many errors were made manually, or how long a process took. After deployment, I measure the same metrics and compare. I also try to translate technical metrics into business terms such as cost savings or revenue impact, because these are more meaningful to business stakeholders.

**B2 — Upper Intermediate**
My approach involves three steps: establishing clear measurable objectives and baseline metrics before deployment; designing a rigorous evaluation methodology — ideally an A/B test or controlled rollout — to attribute outcomes to the AI system rather than confounding factors; and translating results into business language by connecting model performance to financial or operational outcomes. I also account for implementation costs, ongoing operational costs, and the time required to reach full adoption, so that the ROI estimate is realistic rather than optimistic.

**C1 — Advanced**
Demonstrating business value credibly requires the same rigor as demonstrating technical performance — and is more difficult because causal attribution is harder. I invest in evaluation design before deployment: pre-registering success metrics, establishing control conditions where feasible, and identifying potential confounders. For continuous AI systems, I design monitoring dashboards that track both technical performance and business KPIs in an integrated view, so the connection between model behavior and business outcomes is continuously visible. I am also explicit with stakeholders about my confidence in causal attribution versus correlation, because overclaiming business impact erodes trust when subsequent rigorous measurement tells a more complex story.

**C2 — Mastery**
The most sophisticated challenge in demonstrating AI business value is that the most significant impacts are often the hardest to measure. Efficiency gains and error reductions are straightforward to quantify; but the deeper value of AI — enabling decisions that could not previously be made, surfacing insights that would otherwise have been invisible, changing the strategic options available to a business — is genuinely difficult to capture in standard ROI frameworks. I have worked with organizations to design value articulation frameworks that go beyond operational metrics to capture strategic value, using methods borrowed from program evaluation. I am equally attentive to the risk of confirmation bias in value measurement — the tendency to design evaluations that confirm the expected benefit rather than rigorously test the null hypothesis — and I build adversarial evaluation into my measurement approach to guard against it.

---

### Q18. Based on your research in preparation for this interview, what do you believe are 연계 기업's key differentiators in AI compared to competitors?

**A1 — Beginner**
연계 기업 is a big company with many resources. I think it is very strong in technology. It has the support of the LG Group.

**A2 — Elementary**
I think 연계 기업 has strong expertise in both technology and business. It can apply AI to many different industries. Its connection to the LG Group also gives it an advantage in data and resources.

**B1 — Intermediate**
Based on my research, I believe 연계 기업 has several important advantages. First, it has deep domain expertise in industries like manufacturing, finance, and public services. Second, it has access to large amounts of internal data from LG Group companies. Finally, its DAP platform provides a structured and scalable way to deliver AI solutions that other companies may not have.

**B2 — Upper Intermediate**
From my research, 연계 기업 differentiates itself through the combination of the proprietary DAP platform and deep industry domain expertise across finance, public sector, and manufacturing. This is meaningful over pure-play AI vendors who have strong technology but limited industry knowledge, and over traditional IT service companies with industry relationships but weaker AI capabilities. The ExaOne large language model also positions 연계 기업 to offer Korean-language AI capabilities tailored to domestic enterprise needs in ways that global competitors cannot easily replicate.

**C1 — Advanced**
The most compelling differentiator I see is 연계 기업's position at the intersection of three capabilities that are difficult to combine: enterprise-grade AI platform development through DAP, deep industry domain expertise, and privileged access to large-scale operational data from LG Group's diversified business portfolio. Most competitors have one or two of these — very few have all three simultaneously. ExaOne specifically represents an investment in Korean-language AI sovereignty that is strategically important in public sector and regulated financial markets where data residency and language specificity are critical requirements that global LLM providers are structurally disadvantaged in addressing.

**C2 — Mastery**
The most enduring AI competitive advantages come not from model capability — which converges rapidly as foundation models become widely accessible — but from data assets, domain expertise, and organizational capability to deploy AI reliably in complex enterprise environments. 연계 기업's position is strongest along the latter two dimensions: decades of enterprise system integration experience, relationships with clients in heavily regulated and operationally complex domains, and the ability to deliver end-to-end solutions spanning infrastructure, platform, and application layers. The DAP platform and ExaOne model represent infrastructure bets that could sustain competitive advantage if continuously differentiated — but the deeper, more durable advantage is the institutional knowledge of how to make AI work in practice within the specific constraints and requirements of Korean enterprise and public sector environments, which cannot be easily replicated by a global technology company entering the market.

---

## Category 5 — AI Ethics & Security (Q19–Q20)

---

### Q19. What security and privacy considerations do you believe are essential when using internal enterprise data for AI model training and inference?

**A1 — Beginner**
We must protect company data. We should not share it outside the company. Privacy rules are very important.

**A2 — Elementary**
When using company data for AI, data privacy is very important. We should protect personal information and make sure only authorized people can access the data. We should also follow the law and regulations.

**B1 — Intermediate**
When using internal enterprise data for AI, I think several things are very important. First, personal information should be anonymized before it is used for training. Second, we need to control who can access the data and the models. Third, we should comply with data protection regulations. Finally, we should document how the data is used so the process is transparent and auditable.

**B2 — Upper Intermediate**
Enterprise AI data governance involves multiple layers of consideration. On the technical side, I prioritize data minimization — using the minimum data necessary for the task — alongside encryption at rest and in transit, access controls, and audit logging. On the compliance side, I ensure data usage aligns with consent and purpose limitations under applicable regulations. For AI specifically, I also consider risks unique to machine learning: membership inference attacks, model inversion, and the possibility that model outputs could leak sensitive training data.

**C1 — Advanced**
AI-specific privacy risks represent a genuinely distinct threat surface beyond conventional data security. The most significant risks I focus on are training data memorization, where models can inadvertently reproduce sensitive information from training data in their outputs; membership inference attacks, where an adversary can determine whether a specific individual's data was used to train the model; and model inversion attacks, where model outputs can be used to reconstruct sensitive input features. Addressing these requires techniques like differential privacy, federated learning, and careful API design that limits information an adversary can extract through repeated queries.

**C2 — Mastery**
The privacy landscape for enterprise AI is evolving faster than most organizations' governance frameworks, and the gap between what is technically possible in terms of data extraction from AI systems and what organizations are protecting against is dangerously wide. The most underappreciated risk is the combination of model memorization and the accessibility of model APIs: a well-positioned adversary with query access can, in many architectures, extract significantly more information about training data than developers intended. My approach to enterprise AI privacy is therefore defense-in-depth: data minimization and anonymization before training; differential privacy or federated learning where sensitivity warrants it; strict API design limiting information leakage; and continuous adversarial testing of production models using established privacy attack methods. I also advocate for AI-specific data governance policies that extend existing frameworks to address the unique ways AI systems interact with data.

---

### Q20. How would you proactively detect and mitigate risks of bias or unintended outputs in an AI model that could have business or social consequences?

**A1 — Beginner**
I test the model with different types of data. If there are problems, I fix them. Fairness for all users is very important.

**A2 — Elementary**
To find bias in a model, I test it with data from different groups of people and check if the results are fair. If the model is not fair for some groups, I try to fix this by using better training data or changing the model.

**B1 — Intermediate**
To detect bias, I evaluate model performance separately for different demographic groups rather than just looking at overall accuracy. This can reveal cases where the model works well for some groups but poorly for others. To mitigate bias, I use techniques like resampling to create a more balanced training dataset, adjusting decision thresholds, or using fairness-aware training objectives. I also think it is important to involve domain experts in defining what fairness means for the specific use case.

**B2 — Upper Intermediate**
My approach to bias detection starts with defining fairness in the specific business and social context, because different fairness definitions — demographic parity, equalized odds, individual fairness — can be mutually inconsistent, and the appropriate choice depends on the values and legal requirements at stake. I then measure disparate impact across relevant demographic groups using both automated metrics and qualitative analysis. For mitigation, I apply interventions at the data collection stage, model training stage, and post-processing stage as appropriate, and re-evaluate across all demographic dimensions after each intervention to ensure mitigating bias in one group does not inadvertently harm another.

**C1 — Advanced**
Bias and fairness are deeply contextual problems that cannot be resolved by choosing a fairness metric and optimizing for it — that is both technically and normatively naive. My approach begins with a structured risk assessment identifying who is affected by the system's outputs, what harms could result from biased decisions, and how those harms are distributed. This informs the choice of fairness criteria, which I treat as value judgments that should be made by stakeholders with diverse perspectives rather than unilaterally by the technical team. On the technical side, I use disaggregated evaluation across multiple slices simultaneously — demographic, behavioral, and temporal — and treat bias detection as a continuous monitoring task rather than a one-time evaluation.

**C2 — Mastery**
The most important thing I have learned about AI bias is that it is not primarily a technical problem — it is a social and political problem that manifests in technical systems. Bias in AI models reflects bias in the social systems that generated the training data, the organizational decisions that shaped the data collection process, and the power dynamics that determine who defines the problem and who evaluates the solution. Technical debiasing interventions — resampling, reweighting, adversarial training — are necessary but insufficient if applied without engaging with the upstream social processes that produced the bias. My approach begins with a "bias genealogy" — understanding how the training data came to have the distributional properties it has. This analysis frequently reveals that the most effective intervention is not a technical fix to the model but a change in how data is collected, who participates in labeling, or what problem the system is being asked to solve. I also invest in ongoing monitoring and community feedback mechanisms after deployment, because bias often manifests in ways detectable only through the lived experience of affected users rather than through model evaluation metrics.

---

*CEFR · Common European Framework of Reference for Languages · Q01–Q20 of 60*
