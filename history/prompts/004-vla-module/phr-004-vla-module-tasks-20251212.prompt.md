---
id: phr-004-vla-module-tasks-20251212
title: VLA Module Tasks Generation
stage: tasks
date: 2025-12-12
surface: CLI
model: Qwen Code
feature: 004-vla-module
branch: 004-vla-module
user: laiba
command: /sp.tasks
labels: [spec-driven, vla, ros2, robotics, education, tasks]
links:
  spec: ../specs/004-vla-module/spec.md
  plan: ../specs/004-vla-module/plan.md
  ticket: 
  adr: 
  pr: 
files:
  - path: specs/004-vla-module/tasks.md
    action: created
    summary: Task list for VLA module implementation
tests:
  - type: format-validation
    status: pass
    notes: All tasks follow required format with checkboxes, IDs, and story labels
  - type: dependency-check
    status: pass
    notes: Task dependencies properly organized by user story
---

## Prompt

```
description: Generate an actionable, dependency-ordered tasks.md for the feature based on available design artifacts.

## User Input

```text
$ARGUMENTS
```

You **MUST** consider the user input before proceeding (if not empty).

## Outline

1. **Setup**: Run `.specify/scripts/powershell/check-prerequisites.ps1 -Json` from repo root and parse FEATURE_DIR and AVAILABLE_DOCS list. All paths must be absolute. For single quotes in args like "I'm Groot", use escape syntax: e.g 'I'\''m Groot' (or double-quote if possible: "I'm Groot").

2. **Load design documents**: Read from FEATURE_DIR:
   - **Required**: plan.md (tech stack, libraries, structure), spec.md (user stories with priorities)
   - **Optional**: data-model.md (entities), contracts/ (API endpoints), research.md (decisions), quickstart.md (test scenarios)
   - Note: Not all projects have all documents. Generate tasks based on what's available.

3. **Execute task generation workflow**:
   - Load plan.md and extract tech stack, libraries, project structure
   - Load spec.md and extract user stories with their priorities (P1, P2, P3, etc.)
   - If data-model.md exists: Extract entities and map to user stories
   - If contracts/ exists: Map endpoints to user stories
   - If research.md exists: Extract decisions for setup tasks
   - Generate tasks organized by user story (see Task Generation Rules below)
   - Generate dependency graph showing user story completion order
   - Create parallel execution examples per user story
   - Validate task completeness (each user story has all needed tasks, independently testable)

4. **Generate tasks.md**: Use `.specify.specify/templates/tasks-template.md` as structure, fill with:
   - Correct feature name from plan.md
   - Phase 1: Setup tasks (project initialization)
   - Phase 2: Foundational tasks (blocking prerequisites for all user stories)
   - Phase 3+: One phase per user story (in priority order from spec.md)
   - Each phase includes: story goal, independent test criteria, tests (if requested), implementation tasks
   - Final Phase: Polish & cross-cutting concerns
   - All tasks must follow the strict checklist format (see Task Generation Rules below)
   - Clear file paths for each task
   - Dependencies section showing story completion order
   - Parallel execution examples per story
   - Implementation strategy section (MVP first, incremental delivery)

5. **Report**: Output path to generated tasks.md and summary:
   - Total task count
   - Task count per user story
   - Parallel opportunities identified
   - Independent test criteria for each story
   - Suggested MVP scope (typically just User Story 1)
   - Format validation: Confirm ALL tasks follow the checklist format (checkbox, ID, labels, file paths)

Context for task generation: 

The tasks.md should be immediately executable - each task must be specific enough that an LLM can complete it without additional context.

## Task Generation Rules

**CRITICAL**: Tasks MUST be organized by user story to enable independent implementation and testing.

**Tests are OPTIONAL**: Only generate test tasks if explicitly requested in the feature specification or if user requests TDD approach.

### Checklist Format (REQUIRED)

Every task MUST strictly follow this format:

```text
- [ ] [TaskID] [P?] [Story?] Description with file path
```

**Format Components**:

1. **Checkbox**: ALWAYS start with `- [ ]` (markdown checkbox)
2. **Task ID**: Sequential number (T001, T002, T003...) in execution order
3. **[P] marker**: Include ONLY if task is parallelizable (different files, no dependencies on incomplete tasks)
4. **[Story] label**: REQUIRED for user story phase tasks only
   - Format: [US1], [US2], [US3], etc. (maps to user stories from spec.md)
   - Setup phase: NO story label
   - Foundational phase: NO story label  
   - User Story phases: MUST have story label
   - Polish phase: NO story label
5. **Description**: Clear action with exact file path

**Examples**:

- ✅ CORRECT: `- [ ] T001 Create project structure per implementation plan`
- ✅ CORRECT: `- [ ] T005 [P] Implement authentication middleware in src/middleware/auth.py`
- ✅ CORRECT: `- [ ] T012 [P] [US1] Create User model in src/models/user.py`
- ✅ CORRECT: `- [ ] T014 [US1] Implement UserService in src/services/user_service.py`
- ❌ WRONG: `- [ ] Create User model` (missing ID and Story label)
- ❌ WRONG: `T001 [US1] Create model` (missing checkbox)
- ❌ WRONG: `- [ ] [US1] Create model` (missing Task ID)
- ❌ WRONG: `- [ ] T001 [US1] Create model` (missing file path)

### Task Organization

1. **From User Stories (spec.md)** - PRIMARY ORGANIZATION:
   - Each user story (P1, P2, P3...) gets its own phase
   - Map all related components to their story:
     - Models needed for that story
     - Services needed for that story
     - Endpoints/UI needed for that story
     - If tests requested: Tests specific to that story
   - Mark story dependencies (most stories should be independent)

2. **From Contracts**:
   - Map each contract/endpoint → to the user story it serves
   - If tests requested: Each contract → contract test task [P] before implementation in that story's phase

3. **From Data Model**:
   - Map each entity to the user story(ies) that need it
   - If entity serves multiple stories: Put in earliest story or Setup phase
   - Relationships → service layer tasks in appropriate story phase

4. **From Setup/Infrastructure**:
   - Shared infrastructure → Setup phase (Phase 1)
   - Foundational/blocking tasks → Foundational phase (Phase 2)
   - Story-specific setup → within that story's phase

### Phase Structure

- **Phase 1**: Setup (project initialization)
- **Phase 2**: Foundational (blocking prerequisites - MUST complete before user stories)
- **Phase 3+**: User Stories in priority order (P1, P2, P3...)
  - Within each story: Tests (if requested) → Models → Services → Endpoints → Integration
  - Each phase should be a complete, independently testable increment
- **Final Phase**: Polish & Cross-Cutting Concerns
```

## Response snapshot

Successfully generated a comprehensive tasks.md file for the Vision-Language-Action (VLA) module based on the available design artifacts. The tasks were organized by user story following the priority order from the specification (P1, P2, P3) and adhere to the required checklist format.

Key accomplishments:
1. Read all available design documents (plan.md, spec.md, data-model.md, research.md, quickstart.md)
2. Identified 3 user stories with their priorities: US1 (P1) - Voice-Controlled Robot Navigation, US2 (P2) - LLM-Based Cognitive Planning, US3 (P3) - VLA Integration in Simulation Capstone
3. Organized tasks across 6 phases: Setup, Foundational, US1, US2, US3, and Polish
4. Ensured all 70 tasks follow the required format with checkboxes, sequential IDs (T001-T070), [P] markers for parallelizable tasks, and [USx] labels for user story tasks
5. Included proper file paths for all implementation tasks
6. Created comprehensive dependency and execution order documentation
7. Provided parallel execution examples and implementation strategy

The generated tasks.md contains actionable items that are immediately executable, with each task specific enough for an LLM to complete without additional context.

## Outcome

- ✅ Impact: Created complete task list with 70 individual tasks organized by user story
- 🧪 Tests: All tasks follow required checklist format with proper IDs and labels
- 📁 Files: 1 new tasks.md file with comprehensive implementation roadmap
- 🔁 Next prompts: Ready for individual task execution or /sp.plan for further planning
- 🧠 Reflection: The task organization by user story enables independent implementation and testing as required

## Evaluation notes (flywheel)

- Failure modes observed: None - all tasks follow required format
- Graders run and results (PASS/FAIL): PASS - format validation successful
- Prompt variant (if applicable): Standard task generation workflow
- Next experiment (smallest change to try): Execute first task in the sequence (T001)