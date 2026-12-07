Feature: Build a cart
  As a guest shopper or returning account holder (PER-001, PER-002)
  I want to add, change and remove items in my cart
  So that the cart holds exactly what I intend to buy (OBJ-001)

  Background:
    Given the catalog contains the following SKUs:
      | sku       | unit price | purchase limit | available |
      | TEE-BLK-M | 18.00      | 10             | 120       |
      | MUG-12OZ  | 9.50       | 10             | 40        |
      | SNK-LTD-9 | 140.00     | 2              | 15        |

  @SC-001 @REQ-001
  Scenario: Add an in-stock item to an empty cart
    Given I have no cart
    When I add 2 of "TEE-BLK-M" to my cart
    Then my cart has 1 line
    And the line for "TEE-BLK-M" has quantity 2 and line total 36.00
    And the cart total is 36.00

  @SC-002 @REQ-001 @REQ-002
  Scenario: Adding a SKU that is already in the cart increases its line
    Given my cart has 3 of "MUG-12OZ"
    When I add 2 of "MUG-12OZ" to my cart
    Then my cart has 1 line
    And the line for "MUG-12OZ" has quantity 5

  @SC-003 @REQ-002
  Scenario Outline: Quantity changes are checked against the purchase limit
    Given my cart has 1 of "<sku>"
    When I set the quantity of "<sku>" to <requested>
    Then the request is <outcome>
    And the line for "<sku>" has quantity <resulting>

    Examples:
      | sku       | requested | outcome                                  | resulting |
      | TEE-BLK-M | 10        | accepted                                 | 10        |
      | TEE-BLK-M | 11        | rejected with "Limit 10 per order"       | 1         |
      | SNK-LTD-9 | 2         | accepted                                 | 2         |
      | SNK-LTD-9 | 3         | rejected with "Limit 2 per order"        | 1         |

  @SC-004 @REQ-002 @REQ-003
  Scenario: Setting a quantity to zero removes the line
    Given my cart has 2 of "TEE-BLK-M" and 1 of "MUG-12OZ"
    When I set the quantity of "MUG-12OZ" to 0
    Then my cart has 1 line
    And the cart total is 36.00

  @SC-005 @REQ-003
  Scenario: Removing the last line leaves an empty, active cart
    Given my cart has 1 of "MUG-12OZ"
    When I remove "MUG-12OZ" from my cart
    Then my cart has 0 lines
    And the cart total is 0.00
    And my cart is still active

  @SC-006 @REQ-001
  Scenario: A cart cannot hold more than 50 distinct lines
    Given my cart has 50 lines of different SKUs
    When I add 1 of "TEE-BLK-M" to my cart
    Then the request is rejected with "Your cart is full (50 items). Remove an item to add another."
    And my cart still has 50 lines

  @SC-007 @REQ-002
  Scenario: A lowered purchase limit is applied to carts already above it
    Given my cart has 4 of "MUG-12OZ"
    And merchandising lowers the purchase limit of "MUG-12OZ" to 3
    When I view my cart
    Then the line for "MUG-12OZ" has quantity 3
    And the line for "MUG-12OZ" is flagged "limit_reduced"
