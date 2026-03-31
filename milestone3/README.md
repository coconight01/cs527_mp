## Task 2 Report

Here is a comparison of average metrics computed over all unresolved and resolved cases, respectively:

### Average Metrics Comparison

| Metric                | Resolved | Unresolved |
| --------------------- | -------- | ---------- |
| Node Count            | 20.20    | 28.67      |
| Temporal Edge Count   | 22.80    | 37.60      |
| Loop Count            | 3.20     | 13.13      |
| Average Loop Length   | 3.90     | 4.39       |
| Structural Edge Count | 1.00     | 2.40       |
| Structural Breadth    | 3.00     | 2.93       |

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

| Anti-Pattern       | Resolved | Unresolved |
| ------------------ | -------- | ---------- |
| flip_flop          | 80%      | 40%        |
| scroll_behavior    | 40%      | 40%        |
| repeat_failed_edit | 20%      | 13%        |
| abandonment        | 0%       | 20%        |
| zoom_out           | 0%       | 7%         |

### Analysis

1. **Flip-flop is not necessarily an anti-pattern.**
   Most successful trajectories show signs of a flip-flop. This shows that reverting an edit on a file is not necessarily a bad thing; agents might make mistakes halfway and decide to correct it afterwards. It is not solely a waste of efforts, but more of a self-revision.
2. **Abandonment is a pattern unique to failed attempts.**
   This is very intuitive in that only failed trajectories experience abandonment. This is an accurate indicator of failed attempts.

For other metrics, there's no significant difference between resolved and unresolved trajectories. We hypothesise that scrolling behaviour might help agents focus on the right scope instead of relying on information in context, and repeating a failed edit is part of the road to correcting previous mistakes (such correction may or may not be useful though).

## Task 4 Report

**astropy\_\_astropy-7166 (gpt-5-mini, unresolved).**
This trajectory has several inefficient patterns, including repeat_failed_edit, flip_flop, abandonment, and scroll_behavior. At the beginning, the agent spent a lot of time just looking through misc.py using commands like ls, grep, sed, and view to figure out where the issue was. It then tried a str_replace edit, but that attempt failed. After that, instead of narrowing down the exact problem, it kept re-reading nearby parts of the file, especially around lines 480–540 and 512–540, and then moved on to writing a much larger Python patch that changed the docstring-handling logic in misc.py. The agent also ran several validation steps, including python repro_property.py, multiple pytest commands, and another custom Python script, but none of these led to a clear or stable fix. What makes this trajectory inefficient is that the agent kept going back to the same file and same general area without making real progress. It also jumped from simple inspection to a much bigger patch too quickly, and then seemed to switch away from one idea before fully confirming whether it was correct. This is also reflected in the graph, where the long horizontal section shows the agent repeating similar actions over and over instead of moving directly toward a solution.

**sympy\_\_sympy-24213 (gpt-5-mini, resolved).**
This trajectory was ultimately resolved, but it still shows some inefficient behavior. The agent began by inspecting several files, including /testbed, unitsystem.py, and multiple sections of dimensions.py before making any edits. This suggests that it spent a fair amount of time gathering context, which matches the scroll_behavior pattern. After that, the agent attempted a str_replace edit in unitsystem.py, but the first attempt failed. It then went back to view unitsystem.py two more times looking at almost the same section again before retrying the same replacement. The second edit finally succeeded. After the patch was applied, the agent checked the updated file with sed, created a small reproduction script, and then submitted the solution. Overall, the inefficiency in this trajectory comes from the failed first edit and the repeated re-reading of the same file before applying the correct patch. This is why the case fits repeat_failed_edit, flip_flop, and scroll_behavior. At the same time, this trajectory is different from the unresolved ones because the agent recovered quickly after the failed edit and was able to finish with a correct solution instead of getting stuck in a longer loop.

**matplotlib\_\_matplotlib-26208 (deepseek-v3, unresolved).**
This trajectory mainly shows inefficient searching and abandonment of one possible fix path. The agent started by creating and running reproduce_bug.py. Then it spent several steps looking through _axes.py, stackplot.py, and _secondary_axes.py. It did make one successful edit in _secondary_axes.py, which might be a possible fix path, but then shifted attention to _axes.pyand tried a second patch there, which failed because the target code was not found. After that failed edit, the agent went back to viewing more sections of_axes.pyand then submitted without clearly improving or validating the earlier successful patch. The main inefficiency here is that the agent seemed to have one potentially useful direction in _secondary_axes.py, but it did not stay with that path long enough to confirm whether it actually solved the issue. Instead, it broadened the search to another file and ended up spending more time exploring than making progress. The trajectory fits scroll_behavior and abandonment: there is a lot of file inspection across multiple modules, and the agent appears to leave behind one possible fix before fully following it through.

**scikit-learn\_\_scikit-learn-12973 (deepseek-v3 in the JSON, unresolved).**
The agent spent too much time searching around before committing to a fix. It has both scroll_behavior and zoom_out efficiencies. Most of the steps are in the localization phase, where the agent repeatedly opened least_angle.py, looked at overlapping line ranges, listed directories, and used grep to find the LassoLarsIC class. Instead of narrowing in quickly, it kept revisiting the same file and nearby sections, which makes the process feel more exploratory than focused. Eventually, the agent did make a str_replace edit in least_angle.py. However, after making that patch, it only entered a brief think/submit loop and never really validated whether the change solved the bug. The inefficiency here comes from the repeated inspection of the same file and overlapping ranges and the fact that the agent jumped from all of that searching straight to a patch without a strong validation step. Because of that, this case fits the idea of scroll_behavior and zoom_out.

**django\_\_django-16662 (gpt-5-mini, resolved).**
This trajectory was resolved, but the path to the solution was not very direct. The agent was able to make a successful edit in writer.py after inspecting writer.py and migration.py. However, it spent many later steps searching through related files, test files, and package locations right after that edit. It created and ran a reproduction script, looked through several test files, ran different Python test commands, and repeatedly used ls, grep, and sed to inspect the repository structure. This makes the trajectory feel somewhat back-and-forth, since the core patch was already in place but the agent continued bouncing between validation, localization, and environment checking. The inefficiency here comes from the amount of extra navigation after the main code change, and thus this fits the idea of flip_flop and scroll_behavior.


