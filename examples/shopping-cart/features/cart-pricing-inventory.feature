Feature: Keep the cart accurate before checkout
  As a shopper reviewing my cart (PER-001, PER-002)
  I want prices and availability to be current every time I look
  So that nothing changes between my cart and the payment page (OBJ-001)

  Background:
    Given the catalog contains the following SKUs:
      | sku       | unit price | purchase limit | available |
      | TEE-BLK-M | 18.00      | 10             | 120       |
      | MUG-12OZ  | 9.50       | 10             | 40        |
      | LAMP-OAK  | 64.00      | 10             | 3         |

  Rule: Totals are always recalculated by the server

    @SC-008 @REQ-004
    Scenario: Totals include promotions active at the time of the change
      Given a promotion "2 mugs for 15.00" is active
      And my cart has 2 of "TEE-BLK-M"
      When I add 2 of "MUG-12OZ" to my cart
      Then the subtotal is 55.00
      And the discount is 4.00
      And the cart total is 51.00

    @SC-009 @REQ-004
    Scenario: A price change since the item was added is flagged on the line
      Given I added 1 of "LAMP-OAK" to my cart at 64.00
      And the price of "LAMP-OAK" has since changed to 72.00
      When I view my cart
      Then the line for "LAMP-OAK" shows unit price 72.00
      And the line is flagged "price_increased" with the previous price 64.00
      And the cart total is 72.00

  Rule: Stock is checked on every add and every view

    @SC-010 @REQ-001 @REQ-005
    Scenario: Adding more than the available stock is rejected
      Given my cart has no "LAMP-OAK"
      When I add 4 of "LAMP-OAK" to my cart
      Then the request is rejected with "Only 3 available"
      And my cart has no "LAMP-OAK"

    @SC-011 @REQ-005
    Scenario: A line is reduced when stock falls below its quantity
      Given my cart has 3 of "LAMP-OAK"
      And the available stock of "LAMP-OAK" falls to 1
      When I view my cart
      Then the line for "LAMP-OAK" has quantity 1
      And the line is flagged "quantity_reduced"

    @SC-012 @REQ-005
    Scenario: An out-of-stock line is kept but excluded from the total
      Given my cart has 2 of "TEE-BLK-M" and 1 of "LAMP-OAK"
      And "LAMP-OAK" sells out
      When I view my cart
      Then the line for "LAMP-OAK" is flagged "out_of_stock"
      And the line for "LAMP-OAK" is excluded from the cart total
      And the cart total is 36.00

  Rule: Checkout starts only from an acknowledged cart

    @SC-013 @REQ-004 @REQ-005
    Scenario: Checkout is blocked until flagged changes are acknowledged
      Given my cart has a line flagged "price_increased"
      When I try to start checkout
      Then checkout does not start
      And I am shown the flagged line to review
      When I acknowledge the change
      And I try to start checkout
      Then checkout starts with the cart total I was shown
