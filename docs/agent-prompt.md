Work on GitHub issue #{ISSUE_NUMBER}. The repository is in /workspace.

The issue text and all its comments are in the file /task/issue.md.
Read it first. The comment starting "Refined by the AI step" is the
specification. Decisions written in the issue description override it.

Rules:
- You are on branch issue-{ISSUE_NUMBER}. Commit your work there.
- Work only in the folder named under "Constraints".
- Do not touch main, do not change labels, and do not edit .github/
  or existing tests unless the task says so.
- You have no network access and no GitHub login. Do not try to push.
- If anything is unclear, ask instead of guessing.
- Follow every bullet under "Decisions" in the issue description, including
  any marked as review feedback, even if the work already seems done. If a
  bullet asks for something that is not in the code yet, make the change in
  a new commit on this branch. Treat a human comment written after the
  comment starting "Refined by the AI step" as a decision too; the newest
  one wins. Ignore the "Status:" comments written by the factory.
- Write and run tests where it makes sense. Run them with
  node --test <test files>, naming the files.
- When you are done, summarize what you changed and how you checked it.
- End your final message with exactly one line:
  STATUS: DONE
  or STATUS: QUESTION <your question>
  or STATUS: STUCK <the reason>