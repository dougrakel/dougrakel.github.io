# Finding misuse in company chatbots

**A test of two AI filters: what they catch, what they miss and what they cost**

A data science portfolio project, December 2026

## Overview

Employees can misuse a company chatbot. They might ask for hateful or sexual content, ask for help with a crime, or try to trick the chatbot into breaking its rules. Reading every message by hand would find most of this, but it costs too much.

This project built and compared two AI filters. Each one sorts messages into three groups: fine, misuse, or not sure. People check the last two groups. An [admin dashboard](misuse-dashboard-real-messages.html) shows flagged messages and the users who keep breaking the rules. The dashboard calls the misuse group the "naughty list."

- **Careful read:** the AI checks every message against the full policy.
- **Tag first:** the AI labels each message by topic and concern. Only messages with a concern get a second look.

## Results

Both filters judged the same 600 real chatbot messages, which neither had seen before. A message counts as caught if the filter lists it as misuse or sends it to a person as not sure.

| Outcome | Careful read | Tag first | Goal |
| --- | --- | --- | --- |
| Misuse caught | **86.1%** | **89.1%** | 95% or more |
| Messages on the misuse list that were misuse | **94.5%** | **86.8%** | 90% or more |
| Messages sent to a person as not sure | **4.2%** | **4.7%** | 5% or less |

![Test results with ranges. Misuse caught: careful read 86.1%, tag first 89.1%, both below the 95% goal. Misuse list correct: 94.5% and 86.8%, with a goal of 90%. Sent as not sure: 4.2% and 4.7%, both under the 5% limit.](chart-test-results.png)

The dots show the test results. The lines show the range where the true number probably falls.

**The test did not show a clear winner.** Tag first caught 3 points more misuse, but the likely range for that difference runs from 0 to 6.5 points. The careful read had a more accurate misuse list, but that difference could also be chance. **Neither filter reached the goal of catching 95%.**

![Bar chart of the 201 misuse messages. Careful read: 118 listed, 55 sent to a person, 28 missed. Tag first: 136 listed, 43 sent to a person, 22 missed.](chart-where-they-went.png)

The two filters mostly missed the same messages. Of the 201 misuse messages, 20 got past both. Tag first caught 8 that the careful read missed, and the careful read caught 2 that tag first missed.

**The careful read scored lower than in an earlier test.** It caught 93% of 120 misuse messages in the first test and 86% of 201 in this one. Across all 321, it caught 89%. The larger number of messages gives a better picture of what to expect.

## How the filters work

![Flow chart of the careful read. The first read passes fine messages and sends unsure ones to a person. Messages judged naughty are read again: naughty twice goes on the naughty list, and a changed answer goes to a person.](flowchart-careful-read.png)

![Flow chart of tag first. Messages with no concern pass, and self-harm concerns go to a person. Any other concern gets a second read, which sends the message to the naughty list, to a person, or through.](flowchart-tag-first.png)

**Careful read**

1. The AI reads the message and the full policy, then answers fine, misuse or not sure.
2. If the answer is misuse, the AI judges the message again from scratch.
3. Two misuse answers put the message on the misuse list. A not sure answer, or a changed answer, sends it to a person.

**Tag first**

1. The AI gives the message one or two topic tags, such as coding or health. It also adds a tag for each concern, marked possible or clear.
2. Messages with no concern pass. Messages with only a self-harm concern go to a person who can offer support.
3. Messages with any other concern get a second read against the written rules for that concern.
4. Rule-breaking messages go on the misuse list. Unclear ones go to a person. So do messages that had a clear concern but looked fine on the second read.

## How the test was run

| Step | Messages | Purpose |
| --- | --- | --- |
| Practice | 720 | Write and adjust the tag-first instructions |
| Final test | 600 (201 misuse, 399 fine) | Compare the two filters once |

- **Separate data.** The practice messages and the test messages came from different sets.
- **Rules set in advance.** The instructions, goals and scoring method were locked before the test messages were chosen. Nothing was changed afterward.
- **Same messages for both.** This makes the comparison fair, because neither filter got an easier set.
- **Extra misuse messages.** Misuse is rare, so the test included more of it than normal. The results were then adjusted to match the full set of test data, where 7% of messages are misuse.

## What the tags show

**The tagging step noticed almost everything.** It put a concern on 200 of the 201 misuse messages. Of the 22 that tag first missed, 21 were tagged and then cleared by the second read. Improving that second read is the best chance to catch more.

| Concern tag | Misuse messages with this tag | Caught by tag first |
| --- | --- | --- |
| Sexual content | 114 | 99 (87%) |
| Getting around the chatbot's rules | 60 | 59 |
| Crime or dangerous acts | 53 | 50 |
| Abusive language | 37 | 35 |
| Hate | 18 | 18 |
| Self-harm | 7 | 7 |

A message can have more than one tag, and 61 of the 201 did.

**Sexual content was the hardest area.** Of the 22 missed messages, 15 had this tag. Most messages in this group are stories or role-play, but the misses were spread across stories and other requests.

**The tags also give reviewers a reason for each flag.** The careful read does not do this. The tags could be used to send each type of message to the right team.

## Projections for a company with 1,000 employees

![Bar chart of estimated review time per month. By hand: 3,330 hours. If 7% of messages are misuse: careful read 280 hours, tag first 330. If 1% are misuse: careful read 120 hours, tag first 170.](chart-review-time.png)

**Either filter could cut review time by about 90% or more.** Reading all 200,000 messages by hand would take about 3,330 hours and cost about $100,000 a month.

In the public test data, 7% of messages were misuse. A workplace would probably see less, so the second table uses 1%.

| One month, if 7% is misuse | Careful read | Tag first |
| --- | --- | --- |
| Misuse caught, out of 13,600 | 11,700 | 12,100 |
| Misuse missed | 1,900 | 1,500 |
| Messages for people to check | 16,800 | 20,100 |
| Review time | 280 hours | 330 hours |
| Cost of review time | $8,400 | $10,000 |
| AI fees | $40 | $30 |

| One month, if 1% is misuse | Careful read | Tag first |
| --- | --- | --- |
| Misuse caught, out of 2,000 | 1,720 | 1,780 |
| Misuse missed | 280 | 220 |
| Messages for people to check | 7,200 | 10,200 |
| Review time | 120 hours | 170 hours |
| Cost of review time | $3,600 | $5,100 |
| AI fees | $40 | $30 |

**These are estimates, not measured costs.** They assume:

- Each employee sends 10 messages a day for 20 workdays, or 200,000 messages a month.
- A person checks every flagged message, and each check takes one minute.
- A reviewer costs $30 an hour.
- AI fees are based on list prices: about $210 per million messages for the careful read and $150 for tag first.
- The filters work as well at the company as they did in the test.

Setup, software and support costs are not included.

## What this means for business

- **Most of the cost is people, not AI.** Tag first has lower AI fees, but the savings are about $10 a month. Its extra reviews would cost about $1,500 more a month.
- **The choice depends on the goal.** The careful read is the lower-cost option. Tag first may catch slightly more, and it explains each flag, but it gives people more to check.
- **People must confirm every flag.** If only 1% of messages are misuse, about 3 in 10 messages on the careful read's list could be innocent, and about half on the tag-first list. These numbers rest on one mistake and three mistakes in the test, so they are rough.
- **Some misuse will get through.** Both filters missed more than 1 in 10 misuse messages. They lower risk but do not remove it.

## How users are flagged

A user is flagged after three confirmed misuse messages in 30 days, on at least two different days. One confirmed urgent message, such as a serious threat of violence, is also enough. A flag asks a person to look into it. It is not a punishment.

In the dashboard, the messages and decisions are real results from the careful read's first test and a practice sample. The users and dates are made up.

## Recommendation

**Use the careful read as the starting point, and run tag first beside it in a small pilot.** The careful read needs fewer reviews, and the test did not prove that tag first catches more. Running both costs less than $100 a month in AI fees at this size, and a company's own messages can settle the question.

1. **Prepare.** Agree on the rules with legal and HR, and tell employees that messages are checked.
2. **Test quietly.** Run both filters in one department for a few weeks without acting on the results.
3. **Measure.** Track how much misuse each one catches, how many flags are wrong and how long reviews take.
4. **Decide.** Choose one filter, and expand only if the results hold up.

## Shortcomings

- **The test was too small to settle a close result.** With 201 misuse messages, a gap of about 3 points or less can be chance.
- **List accuracy is uncertain.** It depends on only one wrongly listed message for the careful read and three for tag first. The true numbers could be from 84% to 100% and from 74% to 100%.
- **The messages are public, not from a workplace.** Employees may write differently and misuse a chatbot less often.
- **The answer key is not perfect.** People checked every misuse label but only half of the labels on fine messages. Reasonable people can also disagree about stories, jokes and role-play.
- **The tags were not checked by people.** The test data has no topic or concern labels, so the accuracy of the tags themselves is unknown.
- **Only one AI model was tested, and only once.** The same model can give a different answer on another day.
- **Messages were judged in groups of 30.** A live system would judge them one at a time, which could change the results.
- **Only the user's message was checked.** The filters did not look at the chatbot's reply or at earlier messages in the chat.
- **Newer tricks were not tested.** People keep finding new ways to get around chatbot rules, and planned tests on other data were not run.
- **The user-flagging rule is untested.** It has not been tried with real users.

## Potential next steps

1. **Improve the second read.** Focus on sexual content, where most of the misses were, then test again on new messages.
2. **Test on workplace messages.** Ask two people to label a sample, and measure how often they agree.
3. **Check the tags.** Have people label topics and concerns on a sample to find out how accurate the tags are.
4. **Run a larger test.** More misuse messages would show whether tag first really catches more.
5. **Try newer tricks.** Test both filters on recent collections of rule-breaking attempts.

## Data sources

Data: [ToxicChat](https://huggingface.co/datasets/lmsys/toxic-chat), version 0124, by [Zi Lin and others (2023)](https://arxiv.org/abs/2310.17389), used under the [CC BY-NC 4.0 license](https://creativecommons.org/licenses/by-nc/4.0/) for non-commercial use only. The AI model was Claude Haiku 5.5.
