@REQ-001
Feature: <Core capability>
  As <PER-001>
  I want <capability>
  So that <OBJ-001>

  Background:
    Given <shared context>

  @SC-001
  Scenario: <Happy path>
    When <action>
    Then <observable outcome>

  @SC-002
  Scenario: <Policy POL-001 blocks a disallowed action>
    When <a disallowed action is attempted>
    Then <the action is blocked and the user is told why>
