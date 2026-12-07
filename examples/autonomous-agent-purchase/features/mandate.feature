Feature: Spending mandates
  As a delegating person
  I want to define exactly what my agent may buy
  So that I can delegate without risk of surprises

  @REQ-001
  Rule: A mandate bounds amount, category and time

    @SC-001
    Scenario: Creating a mandate activates delegated purchasing
      Given I have no mandate
      When I create a mandate with:
        | per_purchase_cap   | 100               |
        | monthly_cap        | 400               |
        | approval_threshold | 50                |
        | categories         | groceries, household |
        | expires_on         | 2027-06-30        |
      Then the mandate is active
      And I see a summary "Your agent can spend up to 100 per purchase and 400 per month on groceries and household items. Anything over 50 needs your approval."

    @SC-002
    Scenario: An approval threshold above the cap is rejected
      When I create a mandate with a per-purchase cap of 100 and an approval threshold of 150
      Then the mandate is not created
      And I am told "Nothing above 100 can be bought, so an approval threshold of 150 would never apply"

  @REQ-006
  Rule: Revocation takes effect immediately

    @SC-003
    Scenario: Revoking cancels purchases that have not been submitted
      Given my agent has an authorized purchase that has not been submitted
      And a purchase is waiting for my approval
      When I revoke my mandate
      Then both purchases are cancelled within 5 seconds
      And I see the list of cancelled purchases

    @SC-004
    Scenario: No purchase is submitted after revocation
      Given I revoked my mandate
      When my agent proposes a purchase
      Then the purchase is rejected with reason "no active mandate"
