## AI Prompting and Development Workflow
AI Tool Used: Claude

### 1. My Development Approach
I used Claude as a coding assistant throughout the development process to understand the requirements, plan the implementation, troubleshoot errors, and validate functionality. I handled the local project setup, dependency installation, application execution, and testing.

### 2. Key Prompts and AI Assistance
* **Requirement Analysis:** I shared the assessment PDF and HR email with Claude to identify the assignment requirements, constraints, and suitable technology stack.
* **Implementation Planning:** I used Claude to generate an initial implementation, including application code, automated tests, and documentation.
* **Project Setup:** I decided to set up the project manually instead of using a pre-generated ZIP file. I requested the required packages, installation steps, and code, then configured the project locally.
* **Dependency Management:** I reviewed the npm installation output, identified warnings, and consulted Claude to resolve them.
* **Debugging:** I shared browser screenshots and console errors with Claude to investigate unexpected behaviour and verify the application.

### 3. AI Mistake and My Correction
Claude initially recommended Next.js version `15.5.9`, which triggered security warnings during installation.
While reviewing the npm output, I noticed these warnings and discussed them with Claude. I updated Next.js to version `15.5.31` and continued testing the application.

### 4. Testing and Validation
I personally performed both automated and manual testing to verify that the application met the assignment requirements.

* **Automated Testing:** Executed all four automated tests successfully.
* **Manual Testing:** Performed seven browser-based tests covering task assignment, task completion, skill mismatch, manual reassignment, employee availability changes, and past-date validation.

### 5. Additional Debugging
During browser testing, I encountered a hydration warning. After investigating the console output with Claude's assistance, I identified that a browser extension was modifying the page and causing the warning.

### 6. My Contribution
My responsibilities throughout the development process included:

* Understanding the assessment requirements.
* Setting up and configuring the project locally.
* Installing and managing dependencies.
* Reviewing installation warnings and applying corrections.
* Running and testing the application.
* Identifying issues and investigating their causes.
* Validating application functionality against the assignment requirements.

Claude assisted with code generation, technical guidance, and troubleshooting, while I actively handled the setup, execution, debugging, and validation of the application.