Feature: Carry the cart across sign-in and time
  As a shopper who switches between guest and signed-in browsing (PER-001, PER-002)
  I want my cart to survive sign-in and stay available while I decide
  So that I never have to rebuild it (OBJ-002)

  Background:
    Given the catalog contains the following SKUs:
      | sku       | unit price | purchase limit | available |
      | TEE-BLK-M | 18.00      | 10             | 120       |
      | MUG-12OZ  | 9.50       | 10             | 40        |
      | SNK-LTD-9 | 140.00     | 2              | 15        |

  @REQ-006
  Rule: A guest cart is merged into the account cart exactly once

    @SC-014
    Scenario: A guest cart becomes the account cart when the account has none
      Given I am a guest with 2 of "TEE-BLK-M" in my cart
      And my account has no active cart
      When I sign in
      Then my account cart has 2 of "TEE-BLK-M"
      And the guest cart is closed as "merged"

    @SC-015 @REQ-002
    Scenario: Quantities for the same SKU are summed and capped at the limit
      Given I am a guest with 1 of "SNK-LTD-9" and 1 of "MUG-12OZ" in my cart
      And my account cart has 2 of "SNK-LTD-9"
      When I sign in
      Then my account cart has 2 of "SNK-LTD-9" and 1 of "MUG-12OZ"
      And I am told "SNK-LTD-9 was limited to 2 per order"

    @SC-016 @REQ-009
    Scenario: Signing in again with an already-merged guest cart changes nothing
      Given I am a guest with 3 of "MUG-12OZ" in my cart
      And I have signed in and my guest cart was merged
      When the same guest cart is presented again from a second tab
      Then my account cart still has 3 of "MUG-12OZ"
      And no "carts_merged" event is emitted

  @REQ-007
  Rule: Inactive carts expire

    @SC-017
    Scenario Outline: Carts expire after a period without changes
      Given I have a <cart type> cart last changed <days> days ago
      When the expiry job runs
      Then the cart is <state>

      Examples:
        | cart type | days | state   |
        | guest     | 29   | active  |
        | guest     | 30   | expired |
        | account   | 89   | active  |
        | account   | 90   | expired |

    @SC-018
    Scenario: Viewing a cart does not extend its life, changing it does
      Given I have a guest cart last changed 29 days ago
      When I view my cart
      Then the cart still expires 1 day from now
      When I add 1 of "MUG-12OZ" to my cart
      Then the cart expires 30 days from now

    @SC-019
    Scenario: Adding after expiry starts a new cart
      Given my guest cart has expired
      When I add 1 of "TEE-BLK-M" to my cart
      Then I have a new active cart with 1 line
      And the expired cart is not reopened
