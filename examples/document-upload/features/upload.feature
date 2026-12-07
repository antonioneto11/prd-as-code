Feature: Upload a supporting document
  As an applicant (PER-001)
  I want to upload the documents my case asks for, even on a poor connection
  So that I finish on the first attempt (OBJ-001)

  Background:
    Given I am signed in as an applicant
    And my open case asks me for "Proof of address"

  Rule: Only supported file types and sizes are accepted (REQ-001)

    @REQ-001
    @SC-001
    Scenario Outline: A supported file type is accepted
      When I choose the <size> file "<file>" of type <type>
      Then the file is accepted for upload
      And its status becomes "uploaded" when the transfer completes

      Examples:
        | file               | type             | size   |
        | statement.pdf      | application/pdf  | 2 MB   |
        | id-front.jpg       | image/jpeg       | 4 MB   |
        | id-back.png        | image/png        | 1 MB   |
        | utility-bill.heic  | image/heic       | 3 MB   |
        | scan-at-limit.pdf  | application/pdf  | 25 MB  |

    @REQ-001 @REQ-009
    @SC-002
    Scenario Outline: An unsupported or invalid file is refused before any bytes are sent
      When I choose the file "<file>" of <size>
      Then no upload session is created
      And I see the message "<message>" next to the file
      And the message is announced to assistive technology

      Examples:
        | file             | size     | message                                                        |
        | setup.exe        | 300 KB   | This file type isn't accepted. Use PDF, JPG, PNG or HEIC.      |
        | letter.docm      | 80 KB    | This file type isn't accepted. Use PDF, JPG, PNG or HEIC.      |
        | documents.zip    | 6 MB     | This file type isn't accepted. Use PDF, JPG, PNG or HEIC.      |
        | big-scan.pdf     | 25.1 MB  | This file is larger than 25 MB. Try a lower-resolution scan.   |
        | empty.pdf        | 0 bytes  | This file is empty. Choose another file.                       |

    @REQ-001
    @SC-003
    Scenario: More than 10 files in one request are refused
      When I choose 11 supported files at once
      Then I am told I can upload up to 10 files at a time
      And none of the 11 files is uploaded

    @REQ-001 @REQ-003
    @SC-004
    Scenario: A file whose content does not match its declared type is rejected by the server
      Given a client that skips the browser checks
      When it uploads an executable renamed to "passport.pdf"
      Then the server detects that the content is not a PDF
      And the document status becomes "rejected" with reason "content_type_mismatch"
      And the file is never scanned or shown to a reviewer

  Rule: Interrupted uploads resume where they stopped (REQ-002)

    @REQ-002
    @SC-005
    Scenario: An upload resumes after the connection drops
      Given I am uploading a 20 MB file and the server has confirmed 3 of 4 chunks
      When my connection drops and comes back 10 minutes later
      Then the upload continues from chunk 4
      And chunks 1 to 3 are not sent again
      And the document status becomes "uploaded"

    @REQ-002
    @SC-006
    Scenario: An upload resumes on another device
      Given I started uploading "statement.pdf" on my phone 2 hours ago and 40% was received
      When I open my case on my laptop and choose the same file
      Then I see the upload at 40%
      And it continues from the last confirmed chunk

    @REQ-002
    @SC-007
    Scenario: An upload session older than 24 hours cannot be resumed
      Given I started an upload 25 hours ago and did not finish it
      When I return to my case
      Then I am told the upload expired and offered to start again
      And the partial chunks have been discarded

    @REQ-007
    @SC-008
    Scenario: An expired upload URL is refused
      Given the client holds a signed chunk URL issued 16 minutes ago
      When it sends a chunk to that URL
      Then the server refuses the chunk as unauthorised
      And the client requests a fresh URL for the same session and retries
