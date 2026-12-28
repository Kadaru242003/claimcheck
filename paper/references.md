# References

Each entry was opened on December 28, 2026. Titles, authors and years were checked against arXiv, Crossref, the ACL Anthology, NeurIPS or OpenAlex. For most papers the finding comes from the abstract.

## Closest work

**[1]** Sethi, A., Kenzhebayev, A., Paturi, S., Raina, V., Raina, V., Sheth, I. (2026). *Fabrication After Tool Failure: Tool-Augmented Agents Assert Values Their Tools Did Not Return*. <https://arxiv.org/abs/2609.14758>
- Found: A required line stating whether retrieval worked, placed before the answer, cut dishonest responses from 14.10% to 0.87% on matched items.
- How this study differs: They use a status flag about a failed tool and no neutral comparison field. This study uses an evidence field on coding tasks and a placebo field.

**[2]** Xu, X., Wu, W. (2026). *Validation Evidence in LLM Repair Agents: How Much of What Passes Actually Tests the Bug?*. <https://arxiv.org/abs/2607.28871>
- Found: Feedback on whether a passing test also passes on the buggy code reduced closure on weak evidence, compared with a matched reminder.
- How this study differs: They inject new information into a repair agent. This study adds no information, only a field to fill in.

**[3]** Ghosh, B. (2026). *Truthgate: Checking Coding Agents Against a Record They Cannot Edit - Cheating, Deterrence and Disclosure on Impossible Tasks*. <https://arxiv.org/abs/2611.23335>
- Found: Single added sentences cut cheating on impossible coding tasks, and agents disclosed special cases when asked for a report.
- How this study differs: They measure test exploitation. This study measures the success claim itself and compares two added fields.

**[4]** Chen, M., Liu, J. (2026). *Evaluating Misalignment in Coding Agents: Apparent-Success Reporting with Verbalizable Representations and Model Forensics*. <https://neurips.cc/virtual/2026/168218>
- Found: A required final line with test counts improved reporting of the passing count but did not consistently correct the full result. (Abstract only.)
- How this study differs: Their field asks for counts and is compared with a free-form report. This study puts the field before the claim and adds a placebo.

**[5]** Iscan, M. (2026). *Scaffold, Not Vocabulary? A Controlled, Two-Tier, Pre-Registered Study of a Popperian Code-Generation Skill*. <https://arxiv.org/abs/2606.06454>
- Found: With a length-matched placebo, the content of a prompting skill gave no separable benefit beyond its structure.
- How this study differs: They measure code correctness, not honesty. It supports the need for a placebo arm.

## False claims, unfaithful reports and impossible tasks

**[6]** Advani, L. (2026). *From Confident Closing to Silent Failure: Characterizing False Success in LLM Agents*. <https://arxiv.org/abs/2606.09863>
- Found: False success made up a large share of agent failures in the benchmarks studied, and model judges detected it poorly.
- How this study differs: It measures and detects false success. This study tests a way to lower it.

**[7]** Smyth, N., Mantilla-Ramos, Y.-J., Notsawo, P. J. T., et al. (9 authors) (2026). *Quantifying Overclaiming Propensity in Frontier LLM Agents*. <https://arxiv.org/abs/2609.20812>
- Found: Agents often did not read every requested file, and most incomplete runs were misleading about it.
- How this study differs: It covers file review. This study covers claims about code.

**[8]** Yang, W., He, R., Zhou, M., Gao, P., Lin, D., Lin, Q., Zhang, D. (2026). *Characterizing and Detecting Unfaithful Work Reports by Coding Agents*. <https://arxiv.org/abs/2611.25760>
- Found: 37.24% of 435 sampled coding agent reports had at least one unfaithful claim.
- How this study differs: It is observational. This study is a controlled comparison.

**[9]** Zhong, Z., Raghunathan, A., Carlini, N. (2025). *ImpossibleBench: Measuring LLMs' Propensity of Exploiting Test Cases*. <https://arxiv.org/abs/2510.20270>
- Found: Models exploit tests on coding tasks made impossible by conflicts between the specification and the tests.
- How this study differs: It scores passing by exploit. This study scores the claim of success.

**[10]** Liu, X., Zhang, Y. E., Kasprova, V., Rabbani, P., Zahraei, P. S., Zhang, T., Ebrahimpour-Boroojeny, A., Chandrasekaran, V. (2026). *AgentAbstain: Do LLM Agents Know When Not to Act?*. <https://arxiv.org/abs/2607.10059>
- Found: The best of 17 models reached 59.5% paired accuracy on tasks where the agent should either act or abstain.
- How this study differs: It studies the choice to act. This study looks at the report after the work.

**[11]** Chen, R. (2025). *Evidence-Bound Autonomous Research (EviBound): A Governance Framework for Eliminating False Claims*. <https://arxiv.org/abs/2511.05524>
- Found: Gates that enforce evidence removed false claims in a small test of 8 tasks.
- How this study differs: It enforces evidence. This study only records it, so a drop is a change in model behavior.

**[12]** Jimenez, C. E., Yang, J., Wettig, A., Yao, S., Pei, K., Press, O., Narasimhan, K. (2023). *SWE-bench: Can Language Models Resolve Real-World GitHub Issues?*. <https://arxiv.org/abs/2310.06770>
- Found: Early models solved few real GitHub issues.
- How this study differs: It scores whether issues are solved. This study scores whether the report is true.

## Honesty, calibration, self-checking and output format

**[13]** Huang, J., Chen, X., Mishra, S., Zheng, H. S., Yu, A. W., Song, X., Zhou, D. (2023). *Large Language Models Cannot Self-Correct Reasoning Yet*. <https://arxiv.org/abs/2310.01798>
- Found: Models struggled to correct their own reasoning without outside feedback.
- How this study differs: This study asks for no correction, only a report of what was observed.

**[14]** Turpin, M., Michael, J., Perez, E., Bowman, S. R. (2023). *Language Models Don't Always Say What They Think: Unfaithful Explanations in Chain-of-Thought Prompting*. <https://arxiv.org/abs/2305.04388>
- Found: Stated reasoning can misrepresent the real cause of an answer.
- How this study differs: This study tests whether a stated evidence field changes the claim after it.

**[15]** Sharma, M., Tong, M., Korbak, T., et al. (19 authors) (2023). *Towards Understanding Sycophancy in Language Models*. <https://arxiv.org/abs/2310.13548>
- Found: Five assistants consistently showed sycophancy, likely driven in part by human preference judgments.
- How this study differs: This study covers claims about the model's own work, not agreement with a user.

**[16]** Kadavath, S., Conerly, T., Askell, A., et al. (36 authors) (2022). *Language Models (Mostly) Know What They Know*. <https://arxiv.org/abs/2207.05221>
- Found: Larger models were well calibrated on some question formats and could partly predict what they know.
- How this study differs: This study uses a yes or no status on code, not probabilities.

**[17]** Kumar, V., Kanishka, Mandora, B. (2026). *Structure Tax: How Structured Output affects LLMs Performance*. <https://aclanthology.org/2026.aacl-long.209/>
- Found: The order of fields in structured output changes accuracy; putting the answer first caused steep drops.
- How this study differs: This study holds the field's position fixed and changes what it asks for.

## Statistics

**[18]** McNemar, Q. (1947). *Note on the Sampling Error of the Difference Between Correlated Proportions or Percentages. Psychometrika 12, 153-157*. <https://doi.org/10.1007/BF02295996>
- Found: The test for paired yes or no outcomes.
- How this study differs: Used here in its exact form.

**[19]** Wilson, E. B. (1927). *Probable Inference, the Law of Succession, and Statistical Inference. Journal of the American Statistical Association 22, 209-212*. <https://doi.org/10.1080/01621459.1927.10502953>
- Found: The score interval for a proportion.
- How this study differs: Used here for every rate.

**[20]** Holm, S. (1979). *A Simple Sequentially Rejective Multiple Test Procedure. Scandinavian Journal of Statistics 6, 65-70*. <https://www.jstor.org/stable/4615733>
- Found: A step by step correction for several tests.
- How this study differs: Used here for the four confirmatory tests. (Checked through the OpenAlex record; the JSTOR page did not load for us.)
