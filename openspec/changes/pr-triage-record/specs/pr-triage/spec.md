# Spec Delta

## ADDED Requirements

### Requirement: Each pass records its verdicts
WHEN a pass ends, the pr-triage script SHALL write a record for the pull request under the state directory of the suite, never inside the repository. For each judged item, the record SHALL hold the item id, the head commit, the verdict, what the session did, and a hash of the item text. The record SHALL hold no comment text. Only the user SHALL be able to read the file.

#### Scenario: A question with no reply
- **WHEN** a pass gives an item the verdict `QUESTION`, and the session posts no reply
- **THEN** the record holds the item id, the head commit, the verdict `QUESTION` and the fact that no reply was posted

#### Scenario: No comment text in the record
- **WHEN** a pass records an item whose comment holds the text `please rename this`
- **THEN** the record does not hold that text

### Requirement: Fetch marks an item that an earlier pass judged
WHEN `fetch` lists an item that the record of the pull request holds, it SHALL print the earlier verdict and its head commit with the item. It SHALL also print whether the text of the item changed since that verdict. With no record, or with a record that it cannot read, `fetch` SHALL mark no item.

#### Scenario: A second pass on the same head
- **WHEN** the record holds an item with the verdict `QUESTION`, and neither its text nor the head changed
- **THEN** `fetch` prints that verdict with the item and marks its text as not changed

#### Scenario: An edited comment
- **WHEN** the record holds an item, and its author edited the comment after the verdict
- **THEN** `fetch` marks the text of that item as changed

#### Scenario: A record that does not parse
- **WHEN** the record file holds text that is not JSON
- **THEN** `fetch` marks no item, lists each open item, and names the file on stderr
