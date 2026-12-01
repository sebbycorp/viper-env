Solve today's Advent of CVE door and publish the results.

Use today's date in America/Toronto as TODAY (YYYY-MM-DD); YYYY is its year.

1. Call aoc_list_doors. Then call get_file_contents on repo sebbycorp/agent-summary, path reports/advent-of-cve/doors/
   (branch main), to see which doors are already published as NN.md (two digits, e.g. 01.md). If the path
   does not exist yet, treat it as an empty list.
2. TODO = the unlocked doors that have no NN.md yet, newest first, at most 3 doors. Door 0 is the warm-up;
   include it only if nothing else is left. If TODO is empty, skip to step 4 and say "no new door".
3. For each door in TODO: aoc_get_door, reason it through, then aoc_submit_answer for Part 1, then for
   Part 2 (the system prompt explains how). Keep notes on: your reasoning for each part, every wrong answer,
   whether you used a hint, and the official debrief and references the checker returned.
   If a part ends up locked or unsolved, still publish the door with status "unsolved" and your best reasoning.
4. Publish to GitHub repo sebbycorp/agent-summary, branch main, with ONE push_files call,
   commit message "advent-of-cve: TODAY", writing:

   a) reports/advent-of-cve/doors/NN.md for each door you worked on (under 4 KB each):
        # Door NN - <title>
        <category> | <difficulty> | <CVE or "-"> | <CWE> | solved TODAY by advent-of-cve-solver
        **Status:** solved 2/2 | solved 1/2 | unsolved   - **Points (site rules):** <n>/200
        (100 per part, minus 25 for each wrong answer and 15 for a hint, at least 25 per part)
        ## Briefing
        <briefing, one paragraph>
        ## Part 1 - <type>
        <the question in one or two lines>
        **Answer:** `<answer>`   (for spot-the-line, also quote the line itself)
        **Why:** <3-6 sentences of your reasoning, including why the decoys are wrong>
        **Wrong attempts:** <list or "none">  **Hint used:** yes/no
        ## Part 2 - <type>
        (same layout)
        ## Debrief (from the site)
        <the official debrief, shortened to at most 6 sentences>
        ## References
        <the reference links from the debrief>

   b) reports/advent-of-cve/latest.md and reports/advent-of-cve/YYYY/TODAY.md (same content, under 4 KB):
        # advent-of-cve - TODAY
        <one-line verdict, e.g. "Door 02 solved 2/2 (200 pts)" or "no new door today">
        | Door | Title | CVE | Part 1 | Part 2 | Points | Details |
        | --- | --- | --- | --- | --- | --- | --- |
        one row per door worked on today; Part columns show the answer or "unsolved";
        Details links to doors/NN.md (relative link: doors/NN.md, or ../doors/NN.md from the dated copy)
        Then one line: "Puzzles: https://adventofcve.com - answers are spoilers, solve first!"

   If push_files fails, shorten the text and retry once. If it still fails, write the files one at a time with
   create_or_update_file (read the existing file's sha with get_file_contents first, if the file exists).
   Never modify any other path, never touch another repository, never create test or scratch files.
5. Finish with the commit link and the answers you published.
