@REQ-005
Feature: Receipts and audit trail

  @SC-015
  Scenario: A rejected attempt is recorded with its reason
    When the agent proposes a purchase that policy POL-001 denies
    Then the audit trail contains the attempt with the mandate version, the policy decision, the agent's rationale and the outcome "rejected"

  @SC-016
  Scenario: A completed purchase produces a receipt
    When a purchase completes
    Then I receive a receipt with item, merchant, total, the mandate it was made under and a link to the audit entry
