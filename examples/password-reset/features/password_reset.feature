Feature: Self-service password reset
  As a user who has forgotten my password
  I want to reset it myself
  So that I can get back into my account without contacting support

  Background:
    Given an account exists for "ana@example.com"

  @SC-001 @REQ-001
  Scenario: Requesting a reset for a known email sends a link
    When I request a password reset for "ana@example.com"
    Then a reset email is sent to "ana@example.com"
    And I see "If an account exists for that address, we've sent a link"

  @SC-002 @REQ-002
  Scenario: Requesting a reset for an unknown email reveals nothing
    When I request a password reset for "nobody@example.com"
    Then no email is sent
    And I see "If an account exists for that address, we've sent a link"

  @SC-003 @REQ-003
  Scenario: A link can only be used once
    Given I have reset my password using a reset link
    When I open the same link again
    Then I see "This link has already been used"

  @SC-004 @REQ-003
  Scenario: A link expires after 30 minutes
    Given I requested a reset link 31 minutes ago
    When I open the link
    Then I see "This link has expired"
    And I am offered to request a new one

  @SC-005 @REQ-004
  Scenario Outline: Weak passwords are rejected
    Given I have opened a valid reset link
    When I choose the new password "<password>"
    Then I see "<message>"

    Examples:
      | password          | message                                     |
      | short1!           | Use at least 12 characters                  |
      | password123456    | This password has appeared in a data breach |

  @SC-006 @REQ-004 @REQ-005
  Scenario: A successful reset signs out other sessions
    Given I am signed in on another device
    And I have opened a valid reset link
    When I choose the new password "correct-horse-battery"
    Then my password is changed
    And my session on the other device is ended

  @SC-007 @REQ-006
  Scenario: Too many requests are throttled
    Given 5 reset requests were made for "ana@example.com" in the last hour
    When I request a password reset for "ana@example.com"
    Then no email is sent
    And I see "If an account exists for that address, we've sent a link"
