Feature: Agent purchasing within a mandate
  Background:
    Given an active mandate with a per-purchase cap of 100, a monthly cap of 400 and an approval threshold of 50
    And allowed categories "groceries, household"

  @SC-005 @REQ-002 @REQ-007
  Scenario: A purchase within the mandate is submitted with a proof
    When the agent proposes a groceries purchase with a total of 32.40
    Then the purchase is authorized
    And the order is submitted with a signed mandate proof
    And the merchant can verify the proof

  @SC-006 @REQ-002 @POL-001
  Scenario Outline: Caps are enforced on the total landed cost
    Given monthly spending so far is <month_spend>
    When the agent proposes a purchase with item price <price> and shipping <shipping>
    Then the decision is "<decision>"

    Examples:
      | month_spend | price | shipping | decision         |
      | 0           | 45.00 | 4.99     | authorize        |
      | 0           | 46.00 | 4.99     | require_approval |
      | 0           | 96.00 | 4.99     | deny             |
      | 380         | 15.00 | 5.01     | deny             |

  @SC-007 @REQ-002 @POL-004
  Scenario: Restricted categories are denied even if the mandate allows them
    Given the mandate also allows "gift_cards"
    When the agent proposes a gift card purchase with a total of 25
    Then the purchase is rejected by policy POL-004

  @SC-008 @REQ-008
  Scenario: A price increase above 2% requires re-confirmation
    Given the agent has an authorized purchase with a total of 40.00
    When the merchant's final total is 41.20
    Then the purchase is not submitted
    And I am asked to confirm the new total of 41.20

  @SC-009 @REQ-004
  Scenario: Retrying a submission never charges twice
    Given the agent submitted a purchase with idempotency key "k-7f3a"
    And the merchant response was lost
    When the agent retries with idempotency key "k-7f3a"
    Then exactly one order exists
    And I am charged once

  @SC-010 @REQ-008 @POL-005 @DEC-002
  Scenario: A subscription renewal within 2% renews silently
    Given a pre-approved subscription at 20.00
    When it renews at 20.30
    Then the renewal is submitted without asking me

  @SC-011 @REQ-008 @POL-005 @DEC-002
  Scenario: A subscription renewal above 2% waits for confirmation
    Given a pre-approved subscription at 20.00
    When it renews at 21.00
    Then the renewal is not submitted
    And I am asked to confirm the new price
