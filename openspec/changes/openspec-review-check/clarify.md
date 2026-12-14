# Clarify

The ask is the `goal` of `.openspec.yaml`, in the requester's words.

## Questions

### Q1: What is pull request 2?

**Answer:** It is the part of an approved plan that changes this plugin. The plan belongs to a repository of the requester that wants a CI gate on the review record of each OpenSpec change. The plan asks this plugin for two things. The first is a command that reads the record of one change, in either phase. The second is a plan merge that writes the table `## Reviewed files`. Claude gave this answer from that plan, which the requester approved before the ask.

### Q2: Does the command exempt `proposal.md` and `design.md` after an implementation review, as the archive gate does?

**Answer:** No. The command covers each file of the change directory in both phases. Claude gave this answer from the plan review of that plan, where the exemption was a blocker: an edit of `design.md` after the review passed the gate rule.

### Q3: What does the command do for a change that names no schema?

**Answer:** It reads the schema of `openspec/config.yaml`, as the archive gate does. Claude gave this answer from `change_schema` of `openspec_review_lib.py`.
