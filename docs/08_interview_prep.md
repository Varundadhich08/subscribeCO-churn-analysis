# Chapter 8: Interview Prep (Data Analyst Intern, Thomson Reuters)

Practise these **out loud**. Don't memorise word for word. Know the *numbers* and the *flow*.

## Numbers to know by heart

| What | Number |
|---|---|
| Customers / churned | 7,043 / 1,869 |
| Churn rate | **26.5%** |
| Revenue lost | **₹1.18 Cr / month**, **₹14.2 Cr / year** (30.5% of monthly revenue) |
| Month-to-month vs two-year churn | **42.7% vs 2.8%** (15x) |
| First 6 months churn | **52.9%** |
| Electronic check churn | **45.3%** (vs 15–17% auto-pay) |
| Fiber without vs with tech support | **49.4% vs 22.6%** |
| Biggest loss segment | Month-to-month + e-check = **56%** of lost revenue |
| Top 2 personas | New & Nervous + Price-Sensitive Switchers: **46% of customers, 83% of losses** |
| Model | Logistic regression, **AUC 0.84**; High band really churned **71%** |
| At-risk active customers | **300 High**, **902 Medium** |
| Best recommendation | Commit & Save: **₹2.2 Cr net/year**, ₹9 back per ₹1 |

---

## 1. The 60-second pitch

> "I did an end-to-end churn analysis for a fictional subscription company, SubscribeCo, set up like a real request from a Head of Customer Success who said: *we're losing customers, find out who, why, and what it costs.*
>
> I started by turning that into five business questions and four KPIs. Then I cleaned the data in Python, keeping a log of every decision, and wrote 12 SQL queries in PostgreSQL to answer the questions.
>
> The headline: 26.5% of customers left in one month, costing about ₹14 crore a year. Churn is concentrated in month-to-month customers in their first year. Just two customer personas caused 83% of the lost revenue.
>
> I built a simple logistic regression that scores every customer Low, Medium or High risk, and the High group really did churn at 71% on unseen data. Finally, I costed three retention offers, like a discount to move to a one-year contract worth about ₹2.2 crore a year net, and put it all in a three-page Power BI dashboard, ending with a call list for the team."

## 2. The 2-minute deep version

> **Context.** "I wanted a project that works like a real analyst job, not a tutorial. So I framed the public Telco churn dataset as a company called SubscribeCo, with a stakeholder, the Head of Customer Success, and a clear ask: who's leaving, why, what should we do, and what's the money at stake."
>
> **Framing.** "Before touching data, I wrote a one-page brief: five business questions, four KPIs (churn rate, monthly revenue lost, average tenure and lifetime value) and my assumptions, like a fixed exchange rate to report in rupees."
>
> **Cleaning.** "The data looked clean but wasn't. Total charges were stored as text, and 11 customers had blanks. Instead of dropping them, I noticed they all had zero tenure, so they were brand-new customers, and the right value was zero. I logged 13 decisions like that in a cleaning log."
>
> **Analysis.** "In SQL, I went from simple GROUP BYs to CTEs and window functions. The most useful query used a window function to show each segment's share of lost revenue: month-to-month customers paying by electronic check caused 56% of it. In Python, I made insight-first charts and grouped customers into five personas. 'New & Nervous', month-to-month in their first year, churn at 51%."
>
> **Model.** "I used logistic regression because it's explainable. I made sure to compare against a baseline: guessing 'nobody leaves' already gives 73.5% accuracy, so I focused on AUC, which was 0.84, and on whether the risk bands held up on unseen customers. They did: 71% of the High band actually left. The biggest factors were contract type, tenure, fiber internet and electronic-check payment."
>
> **Money.** "For each of three recommendations I showed the formula, the cost and a sensitivity table. For example, keeping 20% of month-to-month leavers with a contract discount saves about ₹2.5 crore, or ₹2.2 crore after the discount cost. I only targeted medium- and high-risk customers so we don't give discounts to people who'd stay anyway, and I de-duplicated overlapping segments so I wasn't double counting."
>
> **Delivery & limits.** "It all ends in a three-page Power BI dashboard: summary, drivers, and an action list. The main limitation is that it's a one-month snapshot, so the next step would be validating the model on the following month and A/B-testing the offers to prove they cause the improvement."

## 3. Connecting it to Thomson Reuters (naturally, without criticising)

**The principle:** talk about *subscription businesses in general* and *what you'd be curious to learn*, never about TR "having a churn problem". You don't know their numbers, so don't guess.

**When they ask "Why this project?" or "Why Thomson Reuters?":**
> "I chose churn because so much of the modern information business runs on subscriptions, and Thomson Reuters is a great example, with products that professionals rely on every day. In a subscription model, keeping and growing existing customers is just as important as winning new ones. I wanted to practise exactly that kind of question: who might not renew, why, and what's it worth to act early."

**If they ask how it would apply to TR:**
> "I'd expect it to look different in a B2B setting. Customers are firms, not individuals; there are renewal dates instead of monthly decisions; and you'd have much richer signals, like product usage or how many users at a firm are active. But I think the approach carries over: define the business question, find the early signals, score accounts by risk, and size the opportunity so teams can prioritise. I'd be really interested to learn which signals matter most for professional customers."

**Phrases that work:** *"subscription businesses like TR's"*, *"I'd be curious how…"*, *"I imagine in a B2B setting…"*
**Avoid:** *"TR is losing customers"*, *"your churn rate is probably…"*, *"you should…"*

---

## 4. The 15 most likely questions (with simple model answers)

**1. Walk me through your project.**
→ Use the 60-second pitch. Then stop and let them choose what to dig into.

**2. What is churn, and why does it matter?**
→ "Churn is the share of customers who stop using a service in a period. It matters because winning a new customer usually costs more than keeping one, and every lost subscriber takes all their future revenue with them. Here, one month of churn meant ₹14 crore of yearly revenue."

**3. What was the hardest data problem?**
→ "11 blank total-charges values. The easy move was dropping them, but I checked who they were. All had zero tenure, so they were new customers not yet billed. The right fix was zero, not deletion or the average. It taught me to look at the business meaning before fixing anything."

**4. Why did you use logistic regression and not something like random forest or XGBoost?**
→ "Because the audience was a Customer Success team, explainability mattered more than squeezing out a little more accuracy. Logistic regression tells you the direction and size of each factor, like 'a two-year contract cuts the odds of leaving to about a quarter'. If accuracy became the priority, I'd try a tree-based model next and compare."

**5. Your model has ~80% accuracy. Is that good?**
→ "On its own, accuracy is misleading here. Guessing 'nobody leaves' gets 73.5%, because most customers stay. So I looked at AUC, 0.84, which means the model ranks a leaver above a stayer 84% of the time, and at whether the risk bands held up. 71% of the High band actually left, vs 11% of the Low band."

**6. What is precision vs recall? Which matters more here?**
→ "Precision: when we flag someone, how often are we right. Recall: of everyone who leaves, how many we catch. For churn, missing a leaver usually costs more than calling someone who'd have stayed, so I'd lean towards recall, for example by acting on the Medium band too, as long as the offer is cheap."

**7. Explain a window function you used.**
→ "In one query I grouped lost revenue by contract and payment method, then used `SUM(revenue_lost) OVER ()` to put the grand total next to every row. That let me calculate each segment's percentage of total loss without a second query. Unlike GROUP BY, a window function keeps all the rows."

**8. What's the difference between WHERE and HAVING?**
→ "WHERE filters rows before grouping; HAVING filters groups after aggregation. I used HAVING COUNT(*) >= 100 to hide tiny segments whose churn rates could mislead."

**9. How did you calculate revenue lost and CLV?**
→ "Monthly revenue lost is the sum of monthly charges for customers who churned, ₹1.18 crore, times 12 for a yearly view. For CLV I used a simple historical version, average total charges per customer, and for segments, average monthly bill times average tenure. I'm upfront that it's an estimate for comparing groups, not a forecast."

**10. How did you come up with the 20% retention assumption?**
→ "It's a planning assumption, not a fact, so I didn't rely on a single number. I showed a sensitivity table at 10%, 20% and 30%. Even at 10%, every recommendation is still clearly profitable. In real life, I'd validate it with a small A/B test before rolling out."

**11. Correlation vs causation: does electronic check *cause* churn?**
→ "Not necessarily. It's more likely a signal of lower commitment. People on auto-pay have made a 'set and forget' decision. That's why I'd test the auto-pay offer with an experiment instead of assuming that switching payment method will automatically keep people."

**12. How would you explain your findings to a non-technical manager?**
→ "I'd lead with the answer and the money: 'We're losing about ₹14 crore a year, mostly new customers on monthly plans. If we offer them a contract deal, we could save around ₹2 crore a year.' Then one chart, then the action list. Technical details only if they ask."

**13. How did you make sure you didn't double count savings?**
→ "A customer can be month-to-month, pay by e-check and have fiber, so they'd appear in all three programs. I calculated a combined estimate on the unique set of customers covered by any program, with a more cautious retention rate, instead of adding the three numbers."

**14. What would you do with more time or more data?**
→ "Three things: get monthly history so I can validate the model on future months; add usage and support-ticket data, which would explain the 'why' much better; and set up an A/B test of the top recommendation to measure its real impact."

**15. What did you learn from this project?**
→ "That the analysis is the easy part. The value comes from framing the right question, being honest about assumptions, and ending with something a team can act on, like a ranked call list rather than just charts."

---

## 5. Questions YOU can ask them (pick 2)

1. "What does a typical first project look like for an analyst intern on this team?"
2. "Which tools does the team use most day to day: SQL, Python, Power BI, or something else?"
3. "How do analysts here usually share findings with business stakeholders?"
4. "What separates a good intern from a great one on this team?"

## 6. Final tips
- **Bring it up early.** When asked "tell me about yourself", end with "…most recently I built an end-to-end churn analysis, happy to walk you through it."
- **Have the dashboard and GitHub open** in a tab if it's a video interview.
- **Admit limits confidently.** "One-month snapshot, so I'd validate on next month's data" sounds senior, not weak.
- **Use rupees and round numbers** when speaking: "about ₹14 crore", not "₹14,19,13,467".
