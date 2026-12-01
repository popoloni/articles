# Your Coding Agent Has Instructions. Does It Follow Them?

*SWE Knowledge Atlas v13.7.1 is live, with new research and a two-hop route from repository guidance to engineering decisions.*

By **Enrico Papalini** · 1 December 2026

An instruction file can tell a coding agent where the architecture lives, which tests to run and what it may change. The engineering question is what happens after that file enters the agent’s context.

Does the guidance still describe the repository? Is it consistent with the other instructions? Does the agent follow it when it applies? And does following it improve the result?

These questions provide a practical way into the new [SWE Knowledge Atlas, version 13.7.1](https://popoloni.github.io/), which is now live.

The Atlas is a free, browsable map of research, practitioner articles, engineering practices and book chapters about AI and software engineering. I built it to help readers follow a question across those different kinds of material, inspect the connections and return to the original sources. You can enter through a topic, a paper, a practice or a chapter.

![The SWE Knowledge Atlas v13.7.1 home page, showing its catalogues and entry points into research, practices and books.](images/01_atlas_overview.png)

*The updated Atlas brings research, practitioner writing, practices and current book editions into one navigable collection. Screenshot of the unmodified v13.7.1 interface.*

## What changes in v13.7.1

The [December update](https://popoloni.github.io/UPDATE_v13_7_1_20261201.html) adds **26 research records discovered through Software Engineering @ PoliMi**, **four articles from The Pragmatic Engineer**, and revisions to **eight existing research records**. The new material is connected to the existing Osmani and Fowler website collections, topics, practices and chapters.

The Pragmatic Engineer additions cover software correctness and supply-chain security, inference engineering, selected practitioner essays, and Ramp’s AI transformation. Research papers, practitioner accounts and editorial interpretations retain their own attribution and access limits. The research collection draws on the [SE@PoliMi bulletin](https://www.sepolimi.com/p/se-and-ai-monthly-bulletin-december); that provenance does not imply that every paper was written at PoliMi or has the same publication status.

I have also corrected the book map. **Loop Engineering for AI Agents, published by Packt, is now the sole current loop-engineering volume**, with its six chapters. The superseded self-published edition has been removed from the active knowledge base. Existing bookmarks lead to explicit replacement routes, while historical manuscript citations retain their original meaning.

**Engineering Software with Agentic AI**, already present in the Atlas, has been verified against the published edition. Its twelve chapters, eight missions and three appendices remain connected. The eighteen Packt and ESA chapters now participate in the same source-to-practice classification as the other collections.

That brings the Atlas to **84 connected practice guides and 775 reviewed source–practice associations**. A practice page can lead back to relevant research and practitioner writing; a source page explains which practices it informs, illustrates, evaluates or qualifies. Those relationship labels matter when deciding how much weight to give a connection.

## A timely question: does an agent follow the instructions we give it?

Agent memory and persistent instructions are receiving close attention in current engineering work. In its 6 November article, [The components of agent memory](https://www.anthropic.com/research/components-of-agent-memory), Anthropic discusses memory retained as context between sessions and points out that loading a note does not guarantee that the agent acts on it. It also distinguishes this kind of memory from changing model weights.

The December Atlas adds a cluster of November research around the same practical concern. I have organised the walkthrough around the new topic **Agent instructions and conformance**. Here, conformance means whether an agent’s work follows the instructions that apply to it.

Four records make the question more precise. They are arXiv preprints, using the versions recorded in the Atlas, with different study designs, so I read them as complementary investigations rather than repeated measurements of one effect.

### Accuracy: does the map describe the code?

[W251, Does the Agent’s Map Match the Territory?](https://arxiv.org/abs/2611.29916v1), examines architectural statements in agent context files. It distinguishes claims about paths from rules about dependencies. Some rules described an architecture that the existing code already violated when the rule was written. That distinction changes the engineering task: a description of the current system and a constraint for future changes need different checks. The study’s small number of confirmed new violations also limits comparisons between agent-assisted and other commits.

### Consistency: which instruction should the agent follow?

[W253, Toward an Evidence-Based Template for Agent Instruction Files](https://arxiv.org/abs/2611.02383v2), studies instruction formats, overlapping guidance and maintenance. Its template work raises a useful question about preserving the intent specific to a repository. Broader category coverage is a structural result; the study does not measure downstream agent performance.

### Adherence: what did the agent actually do?

[W254, Do They Do as They Are Told?](https://arxiv.org/abs/2611.13709v1), turns observable instructions into executable checks and applies them to agent-attributed changes. It finds substantial variation between instructions. Its manual audit also identifies problems in generated measurement scripts, which makes the reliability of the checker part of the evidence. Applicability, attribution and the absence of an instruction-free comparison constrain what the results can establish.

### Usefulness: did the new rule improve later work?

[W252, Admitted Is Not Effective](https://arxiv.org/abs/2611.29727v1), investigates a process that proposes lessons as rule edits and admits them through a separate provenance gate. The gate rejected unsupported proposals, while the evaluated downstream outcomes showed no measurable improvement. This is a bounded result from one model and two repositories. It gives a concrete reason to evaluate a rule after admission, using an outcome relevant to the work it is meant to improve.

My synthesis is four separate checks: **accuracy, consistency, adherence and usefulness**. Keeping them separate helps turn a general discussion about “better context” into decisions a team can test.

## Follow the topic two connections further

Open the [instructions topic in the graph](https://popoloni.github.io/swe_knowledge_graph.html?collection=W%2CO%2CP%2CF%2CN%2CR%2CPAT&context=topics&grouping=collection&node=K%3AAgent+instructions+and+conformance), centred on **Agent instructions and conformance**. A hop is one connection between two records. The first hop reaches sources addressing the topic. The second reaches other topics connected to those sources.

To reproduce the view below, open **Relationships**, choose **None**, then enable **Themes & topics**. In the selected topic’s inspector, choose **2-hop**, followed by **Auto-layout** and **Fit**. The link opens the topic; these controls set the depth and the relationships displayed.

![A genuine two-hop Atlas view centred on Agent instructions and conformance, with ten directly connected sources and twelve topic nodes including the selected topic.](images/02_topic_two_hop_canvas.png)

*The two-hop view contains ten source records and twelve topic nodes, including the starting topic, joined by 39 displayed relationships. The view shows topic-classification links; other relationship families and theme hubs are hidden to keep this exploration readable.*

Three routes in this view show why the second hop is useful:

| Route through a source | Related topic | Question it opens |
| --- | --- | --- |
| Instructions → W251 | Architecture and modularity | Is the instruction describing existing structure or setting a constraint for future changes? |
| Instructions → W254 | Independent verification and oracles | How do we know the check used to assess compliance is correct? |
| Instructions → W252 | Agent context and persistent memory | What evidence supports retaining a lesson for future work? |

These are navigation paths. In the stored graph, the sources address the topics; the walkthrough traverses those links in either direction. A visible connection explains where to investigate next, while the source card supplies the study’s claim, limitation and original link.

That is the benefit I want from the Atlas. A question about instruction files can lead to architectural drift, memory maintenance or the design of independent checks. The second connection exposes a useful relationship that a list organised by publication date can easily hide.

## Move from a paper to a practice

The graph overview shows the neighbourhood. Opening a source reveals the more specific connection.

For example, [W252’s Atlas record](https://popoloni.github.io/catalogues/polimi.html#W252) connects to **Compounding Engineering**, a practice concerned with turning experience into reusable guidance. The relationship is labelled as an evaluation of a component: the study examines a particular governed lesson-to-rule process. It does not evaluate every step or setting covered by the complete practice guide.

![The W252 source record showing its study summary, evidence limitations and reviewed links to engineering practices.](images/03_practice_connections_card.png)

*From a source to a practice: the record retains the study’s scope and explains the meaning of its practice associations. An evaluation of one component should be read at that scope.*

The same topic also opens reading routes into the books. W251 connects to NDSEv2 Chapter 9, **System Understanding, Context and Persistent Memory**. W254 connects to ESA Chapter 8, **Verify the contract independently**. These are editorial reading recommendations: they connect the new research to an established explanation without claiming that the printed chapters contain newly added citations.

You can begin at the other end, too. Open the [practice map](https://popoloni.github.io/catalogues/practice-map.html), choose a practice and inspect the associated sources. Read the relationship explanation before treating a link as support for a decision. A reported application, a caution and an evaluation of a specific component answer different questions.

## Try it on one instruction in your own repository

Imagine a repository instruction that says, “Preserve the public API when refactoring.” Start by identifying the API and the consumers it must continue to support. Then decide which check would expose an incompatible change and confirm that the check can fail on a deliberately incompatible example. After the agent produces a candidate, inspect the result against those expectations.

If a retrospective proposes an additional rule, keep the failure that motivated it and the reason it is expected to help. On later work, ask whether the rule is still applicable and whether it improves a relevant outcome. This example is my practical synthesis of the reading paths, not an experiment reported by the four papers.

The Atlas gives you a place to investigate each step: what the instruction assumes, how its effect could be observed, what evidence qualifies the claim and which practice might help. Choose one question, follow two connections and read the details of the sources you reach.

**[Explore SWE Knowledge Atlas v13.7.1](https://popoloni.github.io/)**, or open the [instructions topic in the graph](https://popoloni.github.io/swe_knowledge_graph.html?collection=W%2CO%2CP%2CF%2CN%2CR%2CPAT&context=topics&grouping=collection&node=K%3AAgent+instructions+and+conformance) and try the two-hop exploration described above.

## Continue with NDSEv2 and ESA

The Atlas supports exploration across sources. The books give you a sustained learning path through the engineering decisions those sources raise.

### Non-Deterministic Software Engineering, Second Edition

*Engineering Trustworthy Change in the Age of AI and Coding Agents*

[![Official cover of Non-Deterministic Software Engineering, Second Edition, by Enrico Papalini.](images/ndse2_cover.jpg)](https://www.amazon.com/dp/B0HN9J7VZG)

Read NDSEv2 for the engineering reasoning behind trustworthy change: how to assess evidence, preserve system understanding, verify a candidate independently and decide what can be accepted. For the topic explored here, start with Chapter 9 on context and persistent memory, then Chapter 7 on independent verification.

**[Get NDSEv2 on Amazon](https://www.amazon.com/dp/B0HN9J7VZG)**

[Explore the companion repository](https://github.com/popoloni/non_deterministic_sw_eng)

### Engineering Software with Agentic AI

*Reliable Change with Coding Agents*

[![Official cover of Engineering Software with Agentic AI: Reliable Change with Coding Agents, by Enrico Papalini.](images/esa_cover.jpg)](https://www.amazon.com/dp/B0HSPH86CG)

Read ESA to practise directing the work: establish the expected behaviour, delegate a bounded change, observe the result and decide what to accept. Twelve chapters and eight linked missions develop these responsibilities through a workshop reservation service and a Treasury router. Chapter 4 covers context and agent boundaries; Chapter 8 develops independent verification.

**[Get ESA on Amazon](https://www.amazon.com/dp/B0HSPH86CG)**

[Explore the companion repository](https://github.com/popoloni/esa_ai)

**Start with a question in the Atlas, develop the reasoning with NDSEv2, and put the decisions into practice with ESA.**
