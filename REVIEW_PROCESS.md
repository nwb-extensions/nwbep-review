# NWBEP review process on GitHub

This page describes how NWB Enhancement Proposals (NWBEPs) are submitted and reviewed in this repository.
The policy behind it (who reviews, the evaluation criteria and how decisions are made) is in the [NWB Proposal Review Process Policy](https://docs.google.com/document/d/1GbqDdsDsfJMkVGyzQUZwQKX6EOiA2IBEkgd2LtMK_Ik/edit#heading=h.a91wmumjusp8) and the [NWBEP Evaluation Working Group Policy](https://docs.google.com/document/d/1XflTt24Sutf4EbIxGk2h0o5i5U3WBDXR5nr_Mju-LkM/edit?tab=t.0#heading=h.q0asoiy807bz).

Everything about an NWBEP lives in one place:

| What | Where |
|------|-------|
| Proposal text and figures | `NWBEPXXX/proposal.md`, `NWBEPXXX/figures/`, added by the **proposal PR** |
| Discussion, decisions, reminders | The **tracking issue** opened with the [submission form](https://github.com/nwb-extensions/nwbep-review/issues/new?template=submit_a_nwbep.yaml) |
| Inline review comments | Line comments on the proposal PR |
| Individual reviews | `NWBEPXXX/reviews/NWBEPXXX-review-<handle>.md`, submitted with the [review form](https://github.com/nwb-extensions/nwbep-review/issues/new?template=nwbep_review.yaml) |
| Review metadata (reviewers, deadline, stage) | `NWBEPXXX/nwbep.yml` |
| Status of every item | The GitHub Project "NWBEPXXX: Title", plus the `NWBEPXXX` label |

## Stages

`stage` in `NWBEPXXX/nwbep.yml` records where the NWBEP is:

1. **submitted**: the proposal PR and tracking issue are open, and the TAB has run the scaffold workflow.
2. **in-review**: reviewers are invited and have accepted; weekly reminders are on.
3. **revision**: the authors are addressing the reviews.
4. **decision**: the reviewers and the TAB are preparing the final recommendation.
5. **accepted** or **rejected**: the decision is posted on the tracking issue and the proposal PR is merged as the record.

## Authors

1. Copy [`templates/proposal.md`](templates/proposal.md) to `NWBEPXXX/proposal.md`, using the next free number from the [README](README.md#current-neps).
   - Write **one sentence per line**. GitHub review comments attach to lines, so short lines make comments precise and diffs readable.
   - Put figures in `NWBEPXXX/figures/` and link them as `![caption](figures/name.png)`.
   - Already drafted in Google Docs? Share it as "Anyone with the link can view" and convert it, with its figures:

     ```bash
     python3 tools/nwbep.py gdoc-to-md <google-doc-url> NWBEPXXX   # requires pandoc
     ```

     Then check the result, especially tables and equations.
2. Open a pull request with the proposal, titled `NWBEPXXX: Title`.
   Keep "Allow edits by maintainers" checked so the TAB can fix small things.
3. Fill out the [submission form](https://github.com/nwb-extensions/nwbep-review/issues/new?template=submit_a_nwbep.yaml) with a link to the PR.
   This issue is the **tracking issue** for your NWBEP.
4. During the review, answer the line comments on the PR and push changes to the same branch.
   When you have addressed a reviewer's comments, use **Re-request review** next to their name on the PR.
5. Record each version in the proposal's Changelog section.

## Reviewers

1. Accept the invitation by email and send the TAB your GitHub username.
   The TAB adds you to the `nwbep-reviewers` team so that you can be requested as a reviewer and assigned.
2. Read the proposal in its PR (the **Files changed** tab, or the rendered file).
   Leave comments and questions on specific lines: click the `+` next to a line, or select several lines.
   Use **Start a review** to batch your comments, and **Add a suggestion** to propose wording.
3. Submit your individual review with the [review form](https://github.com/nwb-extensions/nwbep-review/issues/new?template=nwbep_review.yaml): check each evaluation criterion the NWBEP meets and write 1-2 paragraphs of comments.
   A bot then opens a PR adding your review as `NWBEPXXX/reviews/NWBEPXXX-review-<handle>.md`.
   To change your review, edit the issue: the PR is updated.
4. When the authors re-request your review, check that the changes address your comments and resolve the conversations.

If you haven't submitted your review a week before the deadline, a bot reminds you on the tracking issue.
**No GitHub account?** Email your review (the questions in the review form) to the TAB; the shepherd commits it for you.

## Shepherds

Each NWBEP has a TAB member as shepherd, who coordinates its review.

1. **Start the review.** When the proposal PR and tracking issue are open, run the [Scaffold NWBEP](https://github.com/nwb-extensions/nwbep-review/actions/workflows/scaffold-nwbep.yml) workflow (**Run workflow**, then enter the tracking issue number).
   It creates the `NWBEPXXX` label and adds it to the issue and the PR, creates the GitHub Project "NWBEPXXX: Title" from the template Project with the issue and PR as items, and opens a PR adding `NWBEPXXX/nwbep.yml`.
   Add a row to the [README](README.md#current-neps) table.
2. **Invite reviewers** with [`templates/invitation-email.md`](templates/invitation-email.md).
   Ask an org admin to add each reviewer who accepts to the `nwbep-reviewers` team.
3. **Set up the review** in `NWBEPXXX/nwbep.yml` (in the scaffold PR or a later PR): list the reviewers' GitHub handles under `reviewers`, set `review_due`, and set `stage: in-review`.
   Request the reviewers on the proposal PR and add them as draft items to the Project if you want to track invitations there.
4. **Follow the review** on the Project board.
   Every Monday the [Remind reviewers](https://github.com/nwb-extensions/nwbep-review/actions/workflows/remind-reviewers.yml) workflow pings, on the tracking issue, the reviewers with no review issue once the deadline is 7 days away or past.
   Run it by hand to see who it would ping: it defaults to a dry run.
5. **Merge the review PRs** opened by the bot. Each one closes its review issue.
6. **Move the stages** (`revision`, `decision`) in `nwbep.yml` as the review progresses.
7. **Record the decision** as a comment on the tracking issue, set `stage: accepted` or `rejected`, merge the proposal PR, update the README table, and close the tracking issue.

## One-time setup (org admins)

The workflows need the following in the `nwb-extensions` organization and in this repository:

- **`nwbep-reviewers` team** with Triage access to this repository, so that reviewers can be requested on PRs and assigned to issues.
- **Template Project**: an organization Project with the fields the NWBEP Projects should have.
  For example a Status field with options Invited, Reviewing, Submitted, Author revising, Resolved, plus a Due date field.
  Set its number as the repository variable `NWBEP_TEMPLATE_PROJECT` (Settings → Secrets and variables → Actions → Variables).
- **`NWBEP_PROJECT_TOKEN` secret**: the built-in `GITHUB_TOKEN` cannot manage organization Projects.
  Use a classic personal access token with the `project` and `repo` scopes from a TAB account, or a GitHub App token with the same permissions.
- **Labels**: `review` (applied by the review form) and `New Proposal` (applied by the submission form).
  The `NWBEPXXX` labels are created by the scaffold workflow.

## Tools

[`tools/nwbep.py`](tools/nwbep.py) holds the logic behind the workflows and the Google Doc converter.
Run `python3 tools/nwbep.py --help` for its subcommands and `python3 tools/test_nwbep.py` to test it.
[`tools/Makefile.docflow-common`](tools/Makefile.docflow-common) keeps versioned snapshots of a Google Doc (used for NWBEP004).
