@REQ-003
Feature: Approval of escalated purchases
  Background:
    Given an active mandate with an approval threshold of 50
    And the agent proposed a purchase with a total of 72.00

  @SC-012
  Scenario: Approving lets the purchase continue
    When I approve the request
    Then the purchase is authorized and submitted

  @SC-013
  Scenario: Declining rejects the purchase
    When I decline the request
    Then the purchase is rejected
    And the agent does not propose the same item again today

  @SC-014
  Scenario: An unanswered request expires after 24 hours
    When 24 hours pass without a decision
    Then the request expires
    And the purchase is cancelled
    And I am notified that it was cancelled
