## Task 2 Report

Here is a comparison of average metrics computed over all unresolved and resolved cases, respectively: 

### Average Metrics Comparison

| Metric                | Resolved | Unresolved |
|-----------------------|----------|------------|
| Node Count            | 20.20    | 28.67      |
| Temporal Edge Count   | 22.80    | 37.60      |
| Loop Count            | 3.20     | 13.13      |
| Average Loop Length   | 3.90     | 4.39       |
| Structural Edge Count | 1.00     | 2.40       |
| Structural Breadth    | 1.11     | 1.19       |

(We used **average out degree** for "Structural Breadth")

### Analysis

1. **Solved trajectories have significantly fewer loops.**
Resolved cases average **3.20 loops**, while unresolved trajectories average **13.13 loops**.
This indicates that failing agents get stuck in repetitive cycles: they tend to repeatedly edit and re-run tests without making meaningful progress, for example, and this does not contribute to successful resolution of the case. 

2. **Solved trajectories are shorter.**
Resolved cases average **20.20 nodes** and **22.80 temporal edges**, compared to **28.67 nodes** and **37.60 temporal edges** for unresolved cases. 
Successful agents reach a solution with fewer steps, suggesting they identify the correct fix more directly rather than exploring many dead ends. A pattern for unsuccessful fixes would be long and futile steps or, in extreme cases, a forced stop after budgets run out.

3. **Solved trajectories have fewer structural edges.**
Resolved cases average **1.0 structural edges** vs. **2.4** for unresolved. 
This reflects that successful trajectories tend to be simpler in structure. During successful attempts, the agent usually navigates fewer hierarchical relationships because it has been able to locate the relevant code quickly.

On other metrics the successful and unsuccessful trajectories assigned to our group are more or less the same. The difference is not significant. 


## Task 3 Report

### Anti-Pattern Frequency (All Models Combined)

| Anti-Pattern         | Resolved | Unresolved | 
|----------------------|----------|------------|
| flip_flop            | 80%      | 40%        |
| scroll_behavior      | 40%      | 40%        | 
| repeat_failed_edit   | 20%      | 13%        |
| abandonment          | 0%       | 20%        |
| zoom_out             | 0%       | 7%         | 

### Analysis 

1. **Flip-flop is not necessarily an anti-pattern.**
Most successful trajectories show signs of a flip-flop. This shows that reverting an edit on a file is not necessarily a bad thing; agents might make mistakes halfway and decide to correct it afterwards. It is not solely a waste of efforts, but more of a self-revision. 

2. **Abandonment is a pattern unique to failed attempts.**
This is very intuitive in that only failed trajectories experience abandonment. This is an accurate indicator for failed attempts. 

For other metrics, there's no significant difference between resolved and unresolved trajectories. We hypothesise that scrolling behaviour might help agents focus on the right scope instead of relying on information in context, and repeating a failed edit is part of the road to correcting previous mistakes (such correction may or may not be useful though). 
## Task 4 Report